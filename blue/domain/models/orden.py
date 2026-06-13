from dataclasses import dataclass
from datetime import date

@dataclass
class Orden:
    id: int | None
    folio: str
    cliente_id: int
    direccion_envio: str
    fecha_orden: date
    total: float