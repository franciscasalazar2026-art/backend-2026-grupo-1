from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.services.cita_servicio import (
    CitaNoEncontrada,
    CitaServicio,
)
from app.domain.models import EstadoCita, UsuarioAutenticado
from app.presentation.dependencies import (
    obtener_servicio_cita,
    require_role,
)
from app.presentation.mappers.cita_response_mapper import (
    CitaResponseMapper,
)
from app.presentation.schemas.dtos.cita_dto import (
    Cita,
    CitaCreate,
    CitaUpdate,
)
from app.presentation.schemas.dtos.respuesta_paginada import RespuestaPaginada

router = APIRouter(prefix="/citas", tags=["Citas"])

# Roles autorizados para administrar la agenda.
ROLES_AGENDA = ("admin", "recepcionista")


@router.get(
    "",
    response_model=RespuestaPaginada[Cita],
    summary="Listar citas paginadas",
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
    },
    description="Obtiene un listado paginado de citas. Requiere rol admin o recepcionista.",
)
def listar_citas(
    estado: EstadoCita | None = Query(
        None, description="Filtrar por estado de la cita"
    ),
    ordenar_por: str = Query(
        "fecha_hora", description="Campo de ordenamiento: fecha_hora, id o estado"
    ),
    direccion: str = Query(
        "asc", pattern="^(asc|desc)$", description="Dirección: asc o desc"
    ),
    pagina: int = Query(1, ge=1, description="Número de página (inicia en 1)"),
    limite: int = Query(
        10, ge=1, le=100, description="Cantidad de elementos por página"
    ),
    servicio: CitaServicio = Depends(obtener_servicio_cita),
    _: UsuarioAutenticado = Depends(require_role(*ROLES_AGENDA)),
):
    if ordenar_por not in {"fecha_hora", "id", "estado"}:
        raise HTTPException(
            status_code=422,
            detail="Campo de ordenamiento no válido.",
        )

    resultado = servicio.listar(
        estado=estado,
        ordenar_por=ordenar_por,
        direccion=direccion,
        pagina=pagina,
        limite=limite,
    )

    resultado["items"] = [
        CitaResponseMapper.a_respuesta(item) for item in resultado["items"]
    ]

    return resultado


@router.post(
    "",
    response_model=Cita,
    status_code=status.HTTP_201_CREATED,
    summary="Agendar una nueva cita",
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        409: {"description": "Conflicto de agenda o de persistencia"},
    },
    description="Crea una reserva con uno o más servicios. Requiere rol admin o recepcionista.",
)
def crear_cita(
    datos: CitaCreate,
    servicio: CitaServicio = Depends(obtener_servicio_cita),
    _: UsuarioAutenticado = Depends(require_role(*ROLES_AGENDA)),
):
    try:
        resultado = servicio.crear(datos.model_dump())
        return CitaResponseMapper.a_respuesta(resultado)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error


@router.get(
    "/{cita_id}",
    response_model=Cita,
    summary="Obtener detalle de una cita",
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Cita no encontrada"},
    },
    description="Consulta los datos completos de una cita. Requiere rol admin o recepcionista.",
)
def obtener_cita(
    cita_id: int,
    servicio: CitaServicio = Depends(obtener_servicio_cita),
    _: UsuarioAutenticado = Depends(require_role(*ROLES_AGENDA)),
):
    try:
        resultado = servicio.obtener(cita_id)
        return CitaResponseMapper.a_respuesta(resultado)

    except CitaNoEncontrada as error:
        raise HTTPException(
            status_code=404,
            detail="Cita no encontrada.",
        ) from error


@router.put(
    "/{cita_id}",
    response_model=Cita,
    summary="Actualizar una cita",
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Cita no encontrada"},
        409: {"description": "Conflicto de agenda o de persistencia"},
    },
    description="Modifica una cita verificando disponibilidad. Requiere rol admin o recepcionista.",
)
def actualizar_cita(
    cita_id: int,
    datos: CitaUpdate,
    servicio: CitaServicio = Depends(obtener_servicio_cita),
    _: UsuarioAutenticado = Depends(require_role(*ROLES_AGENDA)),
):
    try:
        resultado = servicio.actualizar(
            cita_id,
            datos.model_dump(exclude_unset=True),
        )

        return CitaResponseMapper.a_respuesta(resultado)

    except CitaNoEncontrada as error:
        raise HTTPException(
            status_code=404,
            detail="Cita no encontrada.",
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error


@router.delete(
    "/{cita_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar una cita",
    responses={
        401: {"description": "Credenciales ausentes o inválidas"},
        403: {"description": "Rol sin permiso"},
        404: {"description": "Cita no encontrada"},
        409: {"description": "Conflicto al eliminar la cita"},
    },
    description="Elimina una cita y su reserva asociada. Requiere rol admin o recepcionista.",
)
def eliminar_cita(
    cita_id: int,
    servicio: CitaServicio = Depends(obtener_servicio_cita),
    _: UsuarioAutenticado = Depends(require_role(*ROLES_AGENDA)),
):
    try:
        servicio.eliminar(cita_id)

    except CitaNoEncontrada as error:
        raise HTTPException(
            status_code=404,
            detail="Cita no encontrada.",
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error
