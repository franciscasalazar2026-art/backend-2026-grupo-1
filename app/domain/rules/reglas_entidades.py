def validar_cliente_activo(activo: bool) -> None:
    if not activo:
        raise ValueError("El cliente no existe o está inactivo.")


def validar_servicio_activo(activo: bool) -> None:
    if not activo:
        raise ValueError("El servicio no existe o está inactivo.")


def validar_profesional_activo(activo: bool) -> None:
    if not activo:
        raise ValueError("El profesional no existe o está inactivo.")
