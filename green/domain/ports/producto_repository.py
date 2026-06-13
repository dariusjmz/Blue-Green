from abc import ABC, abstractmethod
from typing import List
from app.domain.models.producto import Producto

class ProductoRepository(ABC):

    @abstractmethod
    def create(self, producto: Producto) -> Producto:
        pass

    @abstractmethod
    def get_all(self) -> List[Producto]:
        pass

    @abstractmethod
    def get_producto_by_id(self, producto_id: int) -> Producto:
        pass

    @abstractmethod
    def update_stock(self, producto_id: int, stock: int) -> None:
        pass