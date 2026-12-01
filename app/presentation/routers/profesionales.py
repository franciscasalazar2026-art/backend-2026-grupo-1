from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.services.profesional_servicio import (
    ProfesionalInactivo,
    ProfesionalNoEncontrado,
    ServicioNoEncontrado,
    ServicioProfesional,
)
from app.domain.models import UsuarioAutenticado
from app.presentation.dependencies import (
    obtener_servicio_profesional,
    require_role,
)
from app.presentation.schemas.dtos.profesional_dto import (
    Profesional,
    ProfesionalCreate,
    ProfesionalUpdate,
)
from app.presentation.schemas.dtos.respuesta_paginada import (
    RespuestaPaginada,
)

router = APIRouter(
    prefix="/profesionales",
    tags=["Profesionales"],
)


@router.get(
    "",
    response_model=RespuestaPaginada[Profesional],
    summary="Listar profesionales paginados",
    description="Obtiene profesionales con búsqueda y filtro de activos.",
)
def listar_profesionales(
    buscar: str | None = Query(
        None, description="Texto a buscar en nombre o especialidad"
    ),
    solo_activos: bool = Query(
        True, description="Mostrar únicamente profesionales activos"
    ),
    pagina: int = Query(1, ge=1),
    limite: int = Query(10, ge=1, le=100),
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
):
    return servicio.listar(
        buscar=buscar,
        solo_activos=solo_activos,
        pagina=pagina,
        limite=limite,
    )


@router.post(
    "",
    response_model=Profesional,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        409: {"description": "Correo electrónico ya registrado"},
    },
    summary="Registrar un nuevo profesional",
)
def crear_profesional(
    datos: ProfesionalCreate,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
    _: UsuarioAutenticado = Depends(require_role("admin")),
):
    try:
        return servicio.crear(datos.model_dump())
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error


@router.get(
    "/{profesional_id}",
    response_model=Profesional,
    summary="Obtener detalle de un profesional",
    responses={404: {"description": "Profesional no encontrado"}},
)
def obtener_profesional(
    profesional_id: int,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
):
    try:
        return servicio.obtener(profesional_id)
    except ProfesionalNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado.",
        ) from error


@router.put(
    "/{profesional_id}",
    response_model=Profesional,
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Profesional no encontrado"},
        409: {"description": "Conflicto de datos"},
    },
    summary="Actualizar un profesional",
)
def actualizar_profesional(
    profesional_id: int,
    datos: ProfesionalUpdate,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
    _: UsuarioAutenticado = Depends(require_role("admin")),
):
    try:
        return servicio.actualizar(
            profesional_id,
            datos.model_dump(exclude_unset=True),
        )
    except ProfesionalNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado.",
        ) from error
    except ValueError as error:
        codigo = 409 if "No se pudo actualizar" in str(error) else 422
        raise HTTPException(
            status_code=codigo,
            detail=str(error),
        ) from error


@router.delete(
    "/{profesional_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Profesional no encontrado"},
    },
    summary="Desactivar un profesional",
)
def eliminar_profesional(
    profesional_id: int,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
    _: UsuarioAutenticado = Depends(require_role("admin")),
):
    try:
        servicio.desactivar(profesional_id)
    except ProfesionalNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado.",
        ) from error


@router.patch(
    "/{profesional_id}/restaurar",
    response_model=Profesional,
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Profesional no encontrado"},
    },
    summary="Restaurar un profesional",
)
def restaurar_profesional(
    profesional_id: int,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
    _: UsuarioAutenticado = Depends(require_role("admin")),
):
    try:
        return servicio.restaurar(profesional_id)
    except ProfesionalNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado.",
        ) from error


@router.get(
    "/{profesional_id}/servicios",
    summary="Listar servicios asignados a un profesional",
)
def listar_servicios_profesional(
    profesional_id: int,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
):
    try:
        return servicio.listar_servicios(profesional_id)
    except ProfesionalNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado.",
        ) from error


@router.post(
    "/{profesional_id}/servicios",
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Profesional o servicio no encontrado"},
        409: {"description": "Servicio ya asignado"},
    },
    summary="Asignar un servicio a un profesional",
)
def asignar_servicio(
    profesional_id: int,
    datos: dict,
    servicio: ServicioProfesional = Depends(obtener_servicio_profesional),
    _: UsuarioAutenticado = Depends(require_role("admin")),
):
    try:
        servicio_id = datos.get("servicio_id")
        return servicio.asignar_servicio(profesional_id, servicio_id)

    except ProfesionalNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado.",
        ) from error
    except ProfesionalInactivo as error:
        raise HTTPException(
            status_code=404,
            detail="Profesional no encontrado o inactivo.",
        ) from error
    except ServicioNoEncontrado as error:
        raise HTTPException(
            status_code=404,
            detail="Servicio no encontrado o inactivo.",
        ) from error
    except ValueError as error:
        mensaje = str(error)
        codigo = 409 if "ya está asignado" in mensaje else 422
        raise HTTPException(
            status_code=codigo,
            detail=mensaje,
        ) from error
