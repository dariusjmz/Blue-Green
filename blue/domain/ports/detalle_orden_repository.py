from abc import ABC, abstractmethod
from typing import List
from app.domain.models.detalle_orden import DetalleOrden

class DetalleOrdenRepository(ABC):

    @abstractmethod
    def create(self, detalle: DetalleOrden) -> DetalleOrden:
        pass

    @abstractmethod
    def get_by_orden_id(self, orden_id: int) -> List[DetalleOrden]:
        pass
