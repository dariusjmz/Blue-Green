from abc import ABC, abstractmethod
from typing import List
from app.domain.models.orden import Orden

class OrdenRepository(ABC):

    @abstractmethod
    def create(self, orden: Orden) -> Orden:
        pass

    @abstractmethod
    def get_all(self) -> List[Orden]:
        pass

    @abstractmethod
    def get_orden_by_folio(self, folio: str) -> Orden | None:
        pass

    @abstractmethod
    def get_ordenes_by_cliente(self, cliente_id: int) -> List[Orden]:
        pass