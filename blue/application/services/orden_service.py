from app.domain.models.orden import Orden
from app.domain.ports.orden_repository import OrdenRepository
from app.domain.ports.producto_repository import ProductoRepository
from app.domain.ports.usuario_repository import UsuarioRepository
from app.application.services.detalle_orden_service import DetalleOrdenService
from app.domain.exceptions.exceptions import StockInsuficiente, OrdenNoEncontrada, ProductoNoEncontrado, UsuarioNoEncontrado
from datetime import date
from app.domain.exceptions.exceptions import OrdenDuplicado

class OrdenService:

    def __init__(self, orden_repository: OrdenRepository, producto_repository: ProductoRepository, usuario_repository: UsuarioRepository, detalle_orden_service: DetalleOrdenService):
        self.orden_repository = orden_repository
        self.producto_repository = producto_repository
        self.usuario_repository = usuario_repository
        self.detalle_orden_service = detalle_orden_service

    def create_orden(self, folio: str, cliente_id: int, direccion_envio: str, detalles: list[tuple]) -> dict:
        cliente = self.usuario_repository.get_usuario_by_id(cliente_id)
        if cliente is None:
            raise UsuarioNoEncontrado(f"Cliente con ID {cliente_id} no encontrado")

        fecha_orden = date.today()
        total = 0
        detalles_calculados = []
        for detalle in detalles:
            producto = self.producto_repository.get_producto_by_id(detalle[0])
            if producto is None:
                raise ProductoNoEncontrado(f"Producto con ID {detalle[0]} no encontrado")

            if producto.stock < detalle[1]:
                raise StockInsuficiente(f"Stock insuficiente para el producto {detalle[0]}")
            subtotal = producto.precio * detalle[1]
            total += subtotal
            detalles_calculados.append((detalle[0], detalle[1], subtotal, producto.stock - detalle[1]))
        try:    
            orden = Orden(id=None, folio=folio, cliente_id=cliente_id, direccion_envio=direccion_envio, fecha_orden=fecha_orden, total=total)
            orden_creada = self.orden_repository.create(orden)
            detalles_creados = []
            for producto_id, cantidad, subtotal, nuevo_stock in detalles_calculados:
                detalle_creado = self.detalle_orden_service.create_detalle(orden_creada.id, producto_id, cantidad, subtotal)
                detalles_creados.append(detalle_creado)
                self.producto_repository.update_stock(producto_id, nuevo_stock)
            
            return {
                "id": orden_creada.id,
                "folio": orden_creada.folio,
                "cliente_id": orden_creada.cliente_id,
                "direccion_envio": orden_creada.direccion_envio,
                "fecha_orden": orden_creada.fecha_orden,
                "total": float(orden_creada.total),
                "detalles": [
                    {
                        "producto_id": d.producto_id,
                        "cantidad": d.cantidad,
                        "subtotal": float(d.subtotal)
                    } for d in detalles_creados
                ]
            }
        except OrdenDuplicado:
            raise OrdenDuplicado(f"El folio {folio} ya está registrado")

    def list_ordenes(self):
        return self.orden_repository.get_all()

    def get_orden_by_folio(self, folio: str) -> Orden | None:
        orden = self.orden_repository.get_orden_by_folio(folio)
        if orden is None:
            raise OrdenNoEncontrada(f"Orden no encontrada con folio {folio}")
        detalles = self.detalle_orden_service.list_detalles(orden.id)
        orden_completa = {
            "id": orden.id,
            "folio": orden.folio,
            "cliente_id": orden.cliente_id,
            "direccion_envio": orden.direccion_envio,
            "fecha_orden": orden.fecha_orden,
            "total": float(orden.total),
            "detalles": [{"producto_id": d.producto_id, "cantidad": d.cantidad, "subtotal": float(d.subtotal)} for d in detalles]
        }
        return orden_completa

    def get_ordenes_by_cliente(self, cliente_id: int) -> list[Orden]:
        cliente = self.usuario_repository.get_usuario_by_id(cliente_id)
        if cliente is None:
            raise UsuarioNoEncontrado(f"Cliente con ID {cliente_id} no encontrado")
        return self.orden_repository.get_ordenes_by_cliente(cliente_id)