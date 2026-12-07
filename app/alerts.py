"""Clasificación de lecturas según el rango de la cadena de frío."""
from app import config

OK = "OK"
ALERTA = "ALERTA"
CRITICO = "CRITICO"


def clasificar(temperatura: float, tmin: float = None, tmax: float = None,
               margen: float = None) -> str:
    """Devuelve OK, ALERTA o CRITICO.

    - OK: dentro de [tmin, tmax]
    - ALERTA: fuera del rango pero a menos de `margen` grados
    - CRITICO: fuera del rango por `margen` grados o más
    """
    tmin = config.TEMP_MIN if tmin is None else tmin
    tmax = config.TEMP_MAX if tmax is None else tmax
    margen = config.MARGEN_CRITICO if margen is None else margen

    if tmin <= temperatura <= tmax:
        return OK
    desvio = (tmin - temperatura) if temperatura < tmin else (temperatura - tmax)
    return CRITICO if desvio >= margen else ALERTA
