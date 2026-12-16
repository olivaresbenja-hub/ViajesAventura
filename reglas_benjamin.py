from datetime import date, datetime

ESTADOS_CANCELADOS = {"cancelada", "agencia"}


def validar_cupos(solicitadas: int, libres: int):
    """Devuelve True si aceptas. Si rechazas, lanza ValueError con los cupos libres."""
    # bool es subclase de int: True no debe contar como "1 plaza".
    if not isinstance(solicitadas, int) or isinstance(solicitadas, bool):
        raise TypeError("La cantidad de plazas debe ser un número entero")
    if not isinstance(libres, int) or isinstance(libres, bool):
        raise TypeError("Los cupos libres deben ser un número entero")

    if solicitadas < 1:
        raise ValueError("Debes solicitar al menos 1 plaza")
    if libres < 0:
        raise ValueError("Los cupos libres no pueden ser negativos")

    # La solicitud se acepta completa o se rechaza completa (sin reservas parciales).
    if solicitadas > libres:
        if libres == 0:
            raise ValueError("No quedan plazas disponibles (0 cupos libres)")
        if libres == 1:
            raise ValueError("Solo queda 1 plaza disponible")
        raise ValueError(f"Solo quedan {libres} plazas disponibles")

    return True


def validar_cancelacion(estado: str, hoy, salida):
    """Recibe fechas datetime.date. Devuelve True o lanza ValueError con el motivo."""
    # datetime es subclase de date, pero mezclarlos rompe la comparación.
    for nombre, valor in (("hoy", hoy), ("salida", salida)):
        if not isinstance(valor, date) or isinstance(valor, datetime):
            raise TypeError(f"'{nombre}' debe ser un datetime.date")

    estado_normalizado = str(estado).strip().lower()

    # Un segundo clic encuentra la reserva ya cancelada: no se devuelven cupos de nuevo.
    # "agencia" = cancelada por la agencia (regla 1B); también cuenta como ya cancelada.
    if estado_normalizado in ESTADOS_CANCELADOS:
        raise ValueError("Esta reserva ya estaba cancelada")
    if estado_normalizado != "confirmada":
        raise ValueError("Solo se pueden cancelar reservas confirmadas")

    # Se puede cancelar hasta el día anterior a la salida; el mismo día ya no.
    if hoy >= salida:
        raise ValueError(
            "El plazo de cancelación terminó el día anterior a la salida "
            f"({salida.strftime('%d/%m/%Y')})"
        )

    return True


def validar_cancelacion_agencia(estado: str, hoy: date, salida: date, motivo: str | None) -> bool:
    """Igual que la del cliente, pero la agencia puede cancelar hasta el mismo día de salida
    (por ejemplo, si se cierra la ruta) y siempre debe dejar un motivo."""
    for nombre, valor in (("hoy", hoy), ("salida", salida)):
        if not isinstance(valor, date) or isinstance(valor, datetime):
            raise TypeError(f"'{nombre}' debe ser un datetime.date")

    estado_normalizado = str(estado).strip().lower()
    if estado_normalizado in ESTADOS_CANCELADOS:
        raise ValueError("Esta reserva ya estaba cancelada")
    if estado_normalizado != "confirmada":
        raise ValueError("Solo se pueden cancelar reservas confirmadas")

    # Lo único que cambia respecto del cliente: ">" en vez de ">=".
    if hoy > salida:
        raise ValueError(
            "El plazo de cancelación de la agencia terminó el día de salida "
            f"({salida.strftime('%d/%m/%Y')})"
        )

    if motivo is None or not str(motivo).strip():
        raise ValueError("Indica el motivo de la cancelación")

    return True


# Se comparan en minúsculas. Incluye ejemplos de 12 o más caracteres,
# porque las más cortas ya las rechaza el largo mínimo.
CONTRASENAS_COMUNES = {
    "123456789012",
    "1234567890123",
    "contrasena123",
    "contraseña123",
    "password1234",
    "qwertyuiop12",
    "abcdefghijkl",
    "aaaaaaaaaaaa",
    "viajesaventura",
}


def validar_contrasena(clave: str) -> bool:
    """Devuelve True si la contraseña sirve. Nunca incluye la clave en el mensaje de error."""
    if not isinstance(clave, str):
        raise TypeError("La contraseña debe ser texto")

    if not clave.strip():
        raise ValueError("La contraseña no puede tener solo espacios")
    if not 12 <= len(clave) <= 128:
        raise ValueError("Usa de 12 a 128 caracteres para la contraseña")

    # Solo se normaliza para comparar; el hash se calcula con el texto original.
    if clave.lower() in CONTRASENAS_COMUNES:
        raise ValueError("Esa contraseña es demasiado común; elige otra")

    return True
