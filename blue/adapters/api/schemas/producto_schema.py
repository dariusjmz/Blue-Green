from pydantic import BaseModel, Field
from typing import Optional

class ProductoRequest(BaseModel):
    nombre: str = Field(..., min_length=1)
    precio: float = Field(gt=0)
    stock: int = Field(gte=0)

class ProductoResponse(BaseModel):
    id: int
    nombre: str
    precio: float
    stock: int
    imagen: Optional[str] = None

class ProductoIdRequest(BaseModel):
    id: int = Field(gt=0)
