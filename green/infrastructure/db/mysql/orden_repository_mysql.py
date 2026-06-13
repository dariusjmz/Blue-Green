from sqlalchemy import Table, Column, Integer, String, Date, Numeric, ForeignKey
from sqlalchemy.exc import IntegrityError
from app.domain.models.orden import Orden
from app.domain.ports.orden_repository import OrdenRepository
from app.domain.exceptions.exceptions import OrdenDuplicado
from app.infrastructure.db.mysql.database import engine, metadata

ordenes_table = Table(
    "ordenes",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("folio", String(255), unique=True),
    Column("cliente_id", Integer, ForeignKey("usuarios.id")),
    Column("direccion_envio", String(255)),
    Column("fecha_orden", Date),
    Column("total", Numeric(10, 2))
)

metadata.create_all(engine)

class MySQLOrdenRepository(OrdenRepository):

    def create(self, orden: Orden) -> Orden:
        with engine.connect() as conn:
            try:    
                result = conn.execute(
                    ordenes_table.insert().values(
                        folio=orden.folio,
                        cliente_id=orden.cliente_id,
                        direccion_envio=orden.direccion_envio,
                        fecha_orden=orden.fecha_orden,
                        total=orden.total
                    )
                )
                conn.commit()
                if result.rowcount == 0:
                    return None
                return Orden(id=result.inserted_primary_key[0], folio=orden.folio, cliente_id=orden.cliente_id, direccion_envio=orden.direccion_envio, fecha_orden=orden.fecha_orden, total=orden.total)
            except IntegrityError:
                raise OrdenDuplicado("El folio de la orden ya existe")

    def get_orden_by_folio(self, folio: str) -> Orden | None:
        with engine.connect() as conn:
            result = conn.execute(ordenes_table.select().where(ordenes_table.c.folio == folio))
            row = result.fetchone()
            if row is None:
                return None
            return Orden(id=row.id, folio=row.folio, cliente_id=row.cliente_id, direccion_envio=row.direccion_envio, fecha_orden=row.fecha_orden, total=row.total)

    def get_ordenes_by_cliente(self, cliente_id: int) -> list[Orden]:
        with engine.connect() as conn:
            result = conn.execute(ordenes_table.select().where(ordenes_table.c.cliente_id == cliente_id))
            return [
                Orden(id=row.id, folio=row.folio, cliente_id=row.cliente_id, direccion_envio=row.direccion_envio, fecha_orden=row.fecha_orden, total=row.total)
                for row in result
            ]

    def get_all(self):
        with engine.connect() as conn:
            result = conn.execute(ordenes_table.select())
            return [Orden(id=row.id, folio=row.folio, cliente_id=row.cliente_id, direccion_envio=row.direccion_envio, fecha_orden=row.fecha_orden, total=row.total) for row in result]