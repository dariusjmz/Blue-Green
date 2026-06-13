from app.domain.models.detalle_orden import DetalleOrden
from app.domain.ports.detalle_orden_repository import DetalleOrdenRepository

class DetalleOrdenService:

    def __init__(self, repository: DetalleOrdenRepository):
        self.repository = repository

    def create_detalle(self, orden_id: int, producto_id: int, cantidad: int, subtotal: float) -> DetalleOrden:
        detalle = DetalleOrden(id=None, orden_id=orden_id, producto_id=producto_id, cantidad=cantidad, subtotal=subtotal)
        return self.repository.create(detalle)

    def list_detalles(self, orden_id: int) -> list[DetalleOrden]:
        return self.repository.get_by_orden_id(orden_id)