from fastapi import Depends
from app.infrastructure.db.mysql.usuario_repository_mysql import MySQLUsuarioRepository
from app.infrastructure.db.mysql.producto_repository_mysql import MySQLProductoRepository
from app.infrastructure.db.mysql.orden_repository_mysql import MySQLOrdenRepository
from app.infrastructure.db.mysql.detalle_orden_repository_mysql import MySQLDetalleOrdenRepository
from app.application.services.orden_service import OrdenService
from app.application.services.detalle_orden_service import DetalleOrdenService
from app.infrastructure.auth.jwt_service import JWTService
from app.infrastructure.faq.faq_memory_repository import FAQMemoryRepository

def get_faq_service():
    producto_repo = get_producto_repository()
    orden_repo = get_orden_repository()
    detalle_orden_repo = get_detalle_orden_repository()
    return FAQMemoryRepository(producto_repository=producto_repo, orden_repository=orden_repo, detalle_orden_repository=detalle_orden_repo)

def get_jwt_service():
    return JWTService()

def get_usuario_repository():
    return MySQLUsuarioRepository()

def get_producto_repository():
    return MySQLProductoRepository()

def get_orden_repository():
    return MySQLOrdenRepository()

def get_detalle_orden_repository():
    return MySQLDetalleOrdenRepository()


def get_detalle_orden_service(detalle_repo=Depends(get_detalle_orden_repository)):
    return DetalleOrdenService(detalle_repo)

def get_orden_service(
    orden_repo=Depends(get_orden_repository),
    producto_repo=Depends(get_producto_repository),
    usuario_repo=Depends(get_usuario_repository),
    detalle_service=Depends(get_detalle_orden_service)
):

    return OrdenService(orden_repo, producto_repo, usuario_repo, detalle_service)