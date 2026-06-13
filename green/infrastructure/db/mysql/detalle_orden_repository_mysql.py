from sqlalchemy import Table, Column, Integer, Numeric, ForeignKey
from app.domain.models.detalle_orden import DetalleOrden
from app.domain.ports.detalle_orden_repository import DetalleOrdenRepository
from app.infrastructure.db.mysql.database import engine, metadata

detalles_orden_table = Table(
    "detalles_orden",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("orden_id", Integer, ForeignKey("ordenes.id")),
    Column("producto_id", Integer, ForeignKey("productos.id")),
    Column("cantidad", Integer),
    Column("subtotal", Numeric(10, 2))
)

metadata.create_all(engine)

class MySQLDetalleOrdenRepository(DetalleOrdenRepository):

    def create(self, detalle: DetalleOrden) -> DetalleOrden:
        with engine.connect() as conn:
            result = conn.execute(
                detalles_orden_table.insert().values(
                    orden_id=detalle.orden_id,
                    producto_id=detalle.producto_id,
                    cantidad=detalle.cantidad,
                    subtotal=detalle.subtotal
                )
            )
            conn.commit()
            return DetalleOrden(
                id=result.inserted_primary_key[0],
                orden_id=detalle.orden_id,
                producto_id=detalle.producto_id,
                cantidad=detalle.cantidad,
                subtotal=float(detalle.subtotal)
            )

    def get_by_orden_id(self, orden_id: int):
        with engine.connect() as conn:
            result = conn.execute(
                detalles_orden_table.select().where(detalles_orden_table.c.orden_id == orden_id)
            )
            return [
                DetalleOrden(
                    id=row.id,
                    orden_id=row.orden_id,
                    producto_id=row.producto_id,
                    cantidad=row.cantidad,
                    subtotal=float(row.subtotal) if row.subtotal is not None else 0.0
                )
                for row in result
            ]