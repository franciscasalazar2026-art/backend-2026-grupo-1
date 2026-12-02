from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegistroUsuarioRequest(BaseModel):
    nombre: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nombre completo del usuario",
        examples=["Sofía Martínez"],
    )
    email: EmailStr = Field(
        ...,
        description="Correo electrónico único para iniciar sesión",
        examples=["sofia.martinez@example.com"],
    )
    password: str = Field(
        ...,
        min_length=12,
        max_length=128,
        description="Contraseña segura de al menos 12 caracteres",
        examples=["ClaveSegura2026!"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nombre": "Sofía Martínez",
                "email": "sofia.martinez@example.com",
                "password": "ClaveSegura2026!",
            }
        }
    )


class LoginRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        description="Correo electrónico registrado",
        examples=["sofia.martinez@example.com"],
    )
    password: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="Contraseña de la cuenta",
        examples=["ClaveSegura2026!"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "sofia.martinez@example.com",
                "password": "ClaveSegura2026!",
            }
        }
    )


class RefreshRequest(BaseModel):
    refresh_token: str = Field(
        ...,
        min_length=10,
        description="Token de actualización (refresh token) vigente",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            }
        }
    )


class LogoutRequest(BaseModel):
    refresh_token: str = Field(
        ...,
        min_length=10,
        description="Token de actualización a revocar para cerrar sesión",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            }
        }
    )


class ForgotPasswordRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        description="Correo electrónico de la cuenta a recuperar",
        examples=["sofia.martinez@example.com"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "sofia.martinez@example.com",
            }
        }
    )


class ResetPasswordRequest(BaseModel):
    token: str = Field(
        ...,
        min_length=10,
        description="Token de recuperación recibido",
        examples=["tok_recuperacion_ejemplo_123456"],
    )
    nueva_password: str = Field(
        ...,
        min_length=12,
        max_length=128,
        description="Nueva contraseña de al menos 12 caracteres",
        examples=["NuevaClaveSegura2026!"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "token": "tok_recuperacion_ejemplo_123456",
                "nueva_password": "NuevaClaveSegura2026!",
            }
        }
    )


class UsuarioResponse(BaseModel):
    id: int = Field(..., description="Identificador único del usuario", examples=[1])
    nombre: str = Field(
        ..., description="Nombre completo del usuario", examples=["Sofía Martínez"]
    )
    email: str = Field(
        ...,
        description="Correo electrónico del usuario",
        examples=["sofia.martinez@example.com"],
    )
    rol: str = Field(
        ..., description="Rol asignado (ej. cliente, admin)", examples=["cliente"]
    )
    activo: bool = Field(
        ..., description="Indica si la cuenta está activa", examples=[True]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "nombre": "Sofía Martínez",
                "email": "sofia.martinez@example.com",
                "rol": "cliente",
                "activo": True,
            }
        },
    )


class TokenResponse(BaseModel):
    access_token: str = Field(
        ...,
        description="Token JWT de acceso para autenticar solicitudes",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )
    refresh_token: str = Field(
        ...,
        description="Token JWT para renovar el access_token",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )
    token_type: str = Field(
        "bearer",
        description="Tipo de esquema de autenticación",
        examples=["bearer"],
    )


class LoginResponse(TokenResponse):
    usuario: UsuarioResponse = Field(
        ..., description="Datos del usuario autenticado"
    )


class MensajeResponse(BaseModel):
    mensaje: str = Field(
        ...,
        description="Mensaje informativo del resultado de la operación",
        examples=["Operación realizada correctamente."],
    )


class RecuperacionResponse(MensajeResponse):
    """El token opcional se usa solo en el modo de desarrollo explícito."""

    debug_token: str | None = Field(
        None,
        description="Token de recuperación visible solo en modo desarrollo explícito",
        examples=[None],
    )
