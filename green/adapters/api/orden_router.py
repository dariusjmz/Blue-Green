from fastapi import APIRouter, Depends, HTTPException
from app.application.services.orden_service import OrdenService
from fastapi.security import OAuth2PasswordRequestForm
from app.adapters.api.schemas.orden_schema import OrdenRequest, OrdenResponse, OrdenFolioRequest, OrdenClienteRequest
from app.adapters.dependencies.container import get_orden_service
from app.domain.exceptions.exceptions import OrdenNoEncontrada, StockInsuficiente, ProductoNoEncontrado, UsuarioNoEncontrado, OrdenDuplicado
from app.adapters.dependencies.auth_dependency import get_current_user
from typing import Annotated

router = APIRouter(prefix="/ordenes", tags=["Ordenes"])

@router.post("/add", response_model=OrdenResponse, summary="Agrega una nueva orden")
def create_orden(my_user: Annotated[dict, Depends(get_current_user)], orden: OrdenRequest, service: OrdenService = Depends(get_orden_service)):
    detalles_tuples = [(d.producto_id, d.cantidad) for d in orden.detalles]
    try:
        return service.create_orden(orden.folio, my_user["id"], orden.direccion_envio, detalles_tuples)
    except (OrdenNoEncontrada, StockInsuficiente, ProductoNoEncontrado, UsuarioNoEncontrado, OrdenDuplicado) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/all", response_model=list[OrdenResponse], summary="Listar todas las ordenes")
def get_ordenes(my_user: Annotated[dict, Depends(get_current_user)], service: OrdenService = Depends(get_orden_service)):
    if not my_user["admin"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para listar ordenes")
    return service.list_ordenes()

@router.get("/folio/{folio}", response_model=OrdenResponse, summary="Obtener una orden por Folio")
def get_orden_by_folio(my_user: Annotated[dict, Depends(get_current_user)], folio: str, service: OrdenService = Depends(get_orden_service)):
    if not my_user["admin"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para listar ordenes")
    try:
        return service.get_orden_by_folio(folio)
    except OrdenNoEncontrada as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/cliente/{cliente_id}", response_model=list[OrdenResponse], summary="Ordenes De Cliente")
def get_ordenes_by_perfil(my_user: Annotated[dict, Depends(get_current_user)], cliente_id: int, service: OrdenService = Depends(get_orden_service)):
    if not my_user["admin"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para listar ordenes")
    try:
        return service.get_ordenes_by_cliente(cliente_id)
    except UsuarioNoEncontrado as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/mis-ordenes/", response_model=list[OrdenResponse], summary="Ordenes De Cliente")
def get_mis_ordenes(my_user: Annotated[dict, Depends(get_current_user)], service: OrdenService = Depends(get_orden_service)):
    return service.get_ordenes_by_cliente(my_user["id"])
