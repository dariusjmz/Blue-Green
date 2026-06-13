from dataclasses import dataclass

@dataclass
class Producto:
    id: int | None
    nombre: str
    precio: float
    stock: int
    imagen: str | None = None