from pydantic import BaseModel
from datetime import date
from pydantic import Field

class DetalleOrdenResponse(BaseModel):
    producto_id: int
    cantidad: int
    subtotal: float

class DetalleOrdenRequest(BaseModel):
    producto_id: int = Field(gt=0)
    cantidad: int = Field(gt=0)

class OrdenRequest(BaseModel):
    folio: str = Field(..., min_length=1)
    direccion_envio: str = Field(..., min_length=1)
    detalles: list[DetalleOrdenRequest] = Field(..., min_items=1)

class OrdenResponse(BaseModel):
    id: int
    folio: str
    cliente_id: int
    direccion_envio: str
    fecha_orden: date
    total: float
    detalles: list[DetalleOrdenResponse] = []

class OrdenFolioRequest(BaseModel):
    folio: str = Field(..., min_length=1)

class OrdenClienteRequest(BaseModel):
    cliente_id: int = Field(gt=0)
    
    
