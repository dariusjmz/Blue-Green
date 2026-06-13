from app.domain.models.producto import Producto
from app.domain.ports.producto_repository import ProductoRepository
from app.domain.exceptions.exceptions import ProductoNoEncontrado

class ProductoService:

    def __init__(self, repository: ProductoRepository):
        self.repository = repository

    def create_producto(self, nombre: str, precio: float, stock: int, imagen: str = None) -> Producto:
        producto = Producto(id=None, nombre=nombre, precio=precio, stock=stock, imagen=imagen)
        return self.repository.create(producto)

    def list_productos(self):
        return self.repository.get_all()

    def get_producto_by_id(self, producto_id: int) -> Producto:
        producto = self.repository.get_producto_by_id(producto_id)
        if not producto:
            raise ProductoNoEncontrado(f"Producto con ID {producto_id} no encontrado.")
        return producto