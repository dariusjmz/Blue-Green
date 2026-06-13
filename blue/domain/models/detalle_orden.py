from dataclasses import dataclass

@dataclass
class DetalleOrden:
    id: int | None
    orden_id: int | None
    producto_id: int | None
    cantidad: int
    subtotal: float