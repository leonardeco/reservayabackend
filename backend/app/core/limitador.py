from collections import defaultdict, deque
from datetime import datetime, timedelta

VENTANA_INTENTOS = timedelta(minutes=10)
MAX_FALLOS_POR_USUARIO = 5
MAX_FALLOS_POR_IP = 20


class LimitadorDeIntentos:
    """Cuenta fallos por clave dentro de una ventana de tiempo, en memoria del proceso."""

    def __init__(self, ventana: timedelta = VENTANA_INTENTOS) -> None:
        self._ventana = ventana
        self._fallos: dict[str, deque[datetime]] = defaultdict(deque)

    def bloqueado(self, clave: str, maximo: int, ahora: datetime) -> bool:
        return self._vigentes(clave, ahora) >= maximo

    def registrar_fallo(self, clave: str, ahora: datetime) -> None:
        self._vigentes(clave, ahora)
        self._fallos[clave].append(ahora)

    def limpiar(self, clave: str) -> None:
        self._fallos.pop(clave, None)

    def _vigentes(self, clave: str, ahora: datetime) -> int:
        fallos = self._fallos.get(clave)
        if fallos is None:
            return 0
        while fallos and fallos[0] <= ahora - self._ventana:
            fallos.popleft()
        if not fallos:
            del self._fallos[clave]
            return 0
        return len(fallos)
