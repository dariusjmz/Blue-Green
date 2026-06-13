from fastapi import APIRouter, Depends, HTTPException, Form, UploadFile, File
from app.application.services.producto_service import ProductoService
from app.adapters.api.schemas.producto_schema import ProductoResponse, ProductoIdRequest
from app.domain.exceptions.exceptions import ProductoNoEncontrado
from app.adapters.dependencies.container import get_producto_repository
from app.adapters.dependencies.auth_dependency import get_current_user
from typing import Annotated, Optional
import uuid
import os

router = APIRouter(prefix="/productos", tags=["Productos"])

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/add", response_model=ProductoResponse, summary="Agrega un nuevo producto")
async def create_producto(
    my_user: Annotated[dict, Depends(get_current_user)],
    nombre: str = Form(...),
    precio: float = Form(...),
    stock: int = Form(...),
    imagen: Optional[UploadFile] = File(None),
    product_repo = Depends(get_producto_repository)
):
    if not my_user["admin"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para agregar productos")
    
    imagen_filename = None
    if imagen and imagen.filename:
        ext = os.path.splitext(imagen.filename)[1]
        imagen_filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(UPLOAD_DIR, imagen_filename)
        content = await imagen.read()
        with open(filepath, "wb") as f:
            f.write(content)

    service = ProductoService(product_repo)
    return service.create_producto(nombre, precio, stock, imagen_filename)

@router.get("/all", response_model=list[ProductoResponse], summary="Listar todos los productos")
def get_productos(product_repo = Depends(get_producto_repository)):
    service = ProductoService(product_repo)
    return service.list_productos()

@router.get("/id/{producto_id}", response_model=ProductoResponse, summary="Obtener un producto por ID")
def get_producto(producto_id: int, product_repo=Depends(get_producto_repository)):
    try:
        service = ProductoService(product_repo)
        return service.get_producto_by_id(producto_id)
    except ProductoNoEncontrado as e:
        raise HTTPException(status_code=404, detail=str(e))