import hashlib
import hmac
import os
import uuid
from datetime import UTC, datetime, timedelta

from app.domain.rules.politica_contrasena import validar_politica_contrasena
from app.infrastructure.models.usuario import UsuarioORM
from app.infrastructure.recovery_mail import deliver_recovery_token
from app.infrastructure.repositories.usuario_repository import UsuarioRepository
from app.infrastructure.security import (
    create_access_token,
    create_recovery_token,
    decode_and_validate_token,
    generate_opaque_refresh_token,
    hash_password,
    hash_token,
    verify_password,
)

MAX_INTENTOS_LOGIN = 5
MINUTOS_BLOQUEO_LOGIN = 15

LIMITE_RECUPERACION_CORREO = 5
LIMITE_RECUPERACION_IP = 20
VENTANA_RECUPERACION_MINUTOS = 15


class AuthError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AuthServicio:
    def __init__(
        self,
        repo: UsuarioRepository,
        limite_repo=None,
    ):
        self.repo = repo
        self.limite_repo = limite_repo

    # --------------------------------------------------
    # REGISTRO DE USUARIOS
    # --------------------------------------------------

    def registrar_usuario(
        self,
        nombre: str,
        email: str,
        password: str,
    ) -> UsuarioORM:
        try:
            validar_politica_contrasena(password)
        except ValueError as exc:
            raise AuthError(str(exc), status_code=422) from exc

        if self.repo.obtener_por_email(email):
            raise AuthError(
                "El correo electrónico ya está registrado.",
                status_code=409,
            )

        password_hashed = hash_password(password)

        return self.repo.crear_usuario(
            nombre=nombre,
            email=email,
            password_hash=password_hashed,
            rol="cliente",
        )

    # --------------------------------------------------
    # INICIO DE SESIÓN
    # --------------------------------------------------

    def iniciar_sesion(self, email: str, password: str) -> dict:
        usuario = self.repo.obtener_por_email(email)
        ahora = datetime.now(UTC)

        if usuario and usuario.bloqueado_hasta:
            bloqueo = usuario.bloqueado_hasta

            if bloqueo.tzinfo is None:
                bloqueo = bloqueo.replace(tzinfo=UTC)

            if bloqueo > ahora:
                raise AuthError(
                    "Cuenta bloqueada temporalmente por múltiples "
                    "intentos fallidos. Intenta más tarde.",
                    status_code=429,
                )

        if (
            not usuario
            or not usuario.activo
            or not verify_password(password, usuario.password_hash)
        ):
            if usuario:
                usuario.intentos_fallidos += 1

                if usuario.intentos_fallidos >= MAX_INTENTOS_LOGIN:
                    usuario.bloqueado_hasta = ahora + timedelta(
                        minutes=MINUTOS_BLOQUEO_LOGIN
                    )

                self.repo.actualizar_usuario(usuario)

            raise AuthError(
                "Credenciales inválidas.",
                status_code=401,
            )

        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        self.repo.actualizar_usuario(usuario)

        access_token = create_access_token(
            subject=usuario.id,
            role=usuario.rol,
            token_version=usuario.token_version,
        )

        raw_refresh, refresh_hash, refresh_exp = generate_opaque_refresh_token()

        familia_id = str(uuid.uuid4())

        self.repo.guardar_refresh_token(
            usuario_id=usuario.id,
            token_hash=refresh_hash,
            familia_id=familia_id,
            expira_en=refresh_exp,
        )

        return {
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "token_type": "bearer",
            "usuario": usuario,
        }

    # --------------------------------------------------
    # RENOVACIÓN ATÓMICA DE REFRESH TOKENS
    # --------------------------------------------------

    def renovar_tokens(self, raw_refresh_token: str) -> dict:
        token_hashed = hash_token(raw_refresh_token)

        nuevo_raw, nuevo_hash, nueva_exp = generate_opaque_refresh_token()

        (
            resultado,
            usuario_id,
            rol,
            version,
        ) = self.repo.rotar_refresh_token(
            token_hash_actual=token_hashed,
            nuevo_token_hash=nuevo_hash,
            nueva_expiracion=nueva_exp,
        )

        if resultado == "invalido":
            raise AuthError(
                "Refresh token inválido.",
                status_code=401,
            )

        if resultado == "reutilizado":
            raise AuthError(
                "Reutilización de token detectada. Sesión revocada por seguridad.",
                status_code=401,
            )

        if resultado == "expirado":
            raise AuthError(
                "Refresh token expirado.",
                status_code=401,
            )

        if resultado == "usuario_invalido":
            raise AuthError(
                "Usuario inactivo o inexistente.",
                status_code=401,
            )

        if resultado != "rotado":
            raise AuthError(
                "No fue posible renovar la sesión.",
                status_code=401,
            )

        nuevo_access = create_access_token(
            subject=usuario_id,
            role=rol,
            token_version=version,
        )

        return {
            "access_token": nuevo_access,
            "refresh_token": nuevo_raw,
            "token_type": "bearer",
        }

    # --------------------------------------------------
    # CIERRE DE SESIÓN
    # --------------------------------------------------

    def cerrar_sesion(self, raw_refresh_token: str) -> None:
        token_hashed = hash_token(raw_refresh_token)

        registro = self.repo.obtener_refresh_token(token_hashed)

        if registro and not registro.revocado:
            self.repo.revocar_refresh_token(registro)

    # --------------------------------------------------
    # SEGURIDAD: HASH HMAC PARA RECUPERACIÓN
    # --------------------------------------------------

    def _generar_hash_hmac(
        self,
        tipo: str,
        identificador: str,
    ) -> str:
        secreto = os.getenv("RECOVERY_RATE_LIMIT_SECRET")

        if not secreto or len(secreto.encode()) < 32:
            raise RuntimeError(
                "RECOVERY_RATE_LIMIT_SECRET debe contener al menos 32 bytes."
            )

        mensaje = f"{tipo}:{identificador}".encode()

        return hmac.new(
            secreto.encode(),
            mensaje,
            hashlib.sha256,
        ).hexdigest()

    # --------------------------------------------------
    # LÍMITE DE SOLICITUDES DE RECUPERACIÓN
    # --------------------------------------------------

    def _verificar_limite_recuperacion(
        self,
        email: str,
        ip: str,
    ) -> bool:
        if self.limite_repo is None:
            raise RuntimeError(
                "El repositorio de límites de recuperación no está configurado."
            )

        email_normalizado = email.strip().lower()
        ip_normalizada = ip.strip() or "desconocida"

        hash_correo = self._generar_hash_hmac(
            "correo",
            email_normalizado,
        )

        hash_ip = self._generar_hash_hmac(
            "ip",
            ip_normalizada,
        )

        correo_permitido = self.limite_repo.registrar_intento(
            tipo="correo",
            identificador_hash=hash_correo,
            limite=LIMITE_RECUPERACION_CORREO,
            ventana_minutos=VENTANA_RECUPERACION_MINUTOS,
        )

        ip_permitida = self.limite_repo.registrar_intento(
            tipo="ip",
            identificador_hash=hash_ip,
            limite=LIMITE_RECUPERACION_IP,
            ventana_minutos=VENTANA_RECUPERACION_MINUTOS,
        )

        return correo_permitido and ip_permitida

    # --------------------------------------------------
    # SOLICITAR RECUPERACIÓN DE CONTRASEÑA
    # --------------------------------------------------

    def solicitar_recuperacion(
        self,
        email: str,
        ip: str,
    ) -> dict:
        respuesta_generica = {
            "mensaje": (
                "Si el correo existe en nuestro sistema, recibirás "
                "instrucciones para restablecer tu contraseña."
            )
        }

        permitido = self._verificar_limite_recuperacion(
            email,
            ip,
        )

        if not permitido:
            return respuesta_generica

        usuario = self.repo.obtener_por_email(email)

        if not usuario or not usuario.activo:
            return respuesta_generica

        token, jti, _ = create_recovery_token(
            subject=usuario.id,
            token_version=usuario.token_version,
        )

        deliver_recovery_token(
            usuario.email,
            token,
            jti,
        )
        if (
            os.getenv("APP_ENV", "production").lower() == "development"
            and os.getenv("RECOVERY_TOKEN_RETURN_IN_RESPONSE", "false").lower()
            == "true"
        ):
            return {
                **respuesta_generica,
                "debug_token": token,
            }

        return respuesta_generica

    # --------------------------------------------------
    # RESTABLECER CONTRASEÑA
    # --------------------------------------------------

    def restablecer_contrasena(
        self,
        recovery_token: str,
        nueva_password: str,
    ) -> None:
        try:
            validar_politica_contrasena(nueva_password)
        except ValueError as exc:
            raise AuthError(
                str(exc),
                status_code=422,
            ) from exc

        try:
            payload = decode_and_validate_token(
                recovery_token,
                expected_type="recovery",
            )
        except ValueError as exc:
            raise AuthError(
                str(exc),
                status_code=401,
            ) from exc

        try:
            jti = str(uuid.UUID(payload["jti"]))
            usuario_id = int(payload["sub"])
            version = payload["ver"]

        except (
            KeyError,
            TypeError,
            ValueError,
            AttributeError,
        ) as exc:
            raise AuthError(
                "Token de recuperación malformado.",
                status_code=401,
            ) from exc

        if usuario_id <= 0 or type(version) is not int or version <= 0:
            raise AuthError(
                "Token de recuperación malformado.",
                status_code=401,
            )

        resultado = self.repo.consumir_recuperacion(
            usuario_id=usuario_id,
            version=version,
            jti=jti,
            password_hash=hash_password(nueva_password),
        )

        if resultado == "consumido":
            raise AuthError(
                "Este enlace de recuperación ya fue utilizado.",
                status_code=400,
            )

        if resultado == "usuario_invalido":
            raise AuthError(
                "Usuario no válido.",
                status_code=404,
            )

        if resultado == "desactualizado":
            raise AuthError(
                "Este enlace de recuperación ya no es válido.",
                status_code=401,
            )

        if resultado != "actualizado":
            raise AuthError(
                "No fue posible restablecer la contraseña.",
                status_code=400,
            )
