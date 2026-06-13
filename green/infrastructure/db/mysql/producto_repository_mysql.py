from sqlalchemy import Table, Column, Integer, String, Numeric, text
from app.domain.models.producto import Producto
from app.domain.ports.producto_repository import ProductoRepository
from app.infrastructure.db.mysql.database import engine, metadata

productos_table = Table(
    "productos",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nombre", String(255)),
    Column("precio", Numeric(10, 2)),
    Column("stock", Integer),
    Column("imagen", String(255), nullable=True),
)

metadata.create_all(engine)

try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE productos ADD COLUMN imagen VARCHAR(255) DEFAULT NULL"))
        conn.commit()
except Exception:
    pass

class MySQLProductoRepository(ProductoRepository):

    def create(self, producto: Producto) -> Producto:
        with engine.connect() as conn:
            result = conn.execute(
                productos_table.insert().values(
                    nombre=producto.nombre,
                    precio=producto.precio,
                    stock=producto.stock,
                    imagen=producto.imagen
                )
            )
            conn.commit()
            return Producto(id=result.inserted_primary_key[0], nombre=producto.nombre, precio=producto.precio, stock=producto.stock, imagen=producto.imagen)

    def get_producto_by_id(self, producto_id: int) -> Producto | None:
        with engine.connect() as conn:
            result = conn.execute(productos_table.select().where(productos_table.c.id == producto_id))
            row = result.fetchone()
            if row is None:
                return None
            return Producto(id=row.id, nombre=row.nombre, precio=row.precio, stock=row.stock, imagen=row.imagen)

    def get_all(self):
        with engine.connect() as conn:
            result = conn.execute(productos_table.select())
            return [Producto(id=row.id, nombre=row.nombre, precio=row.precio, stock=row.stock, imagen=row.imagen) for row in result]

    def update_stock(self, producto_id: int, stock: int) -> None:
        with engine.connect() as conn:
            result = conn.execute(productos_table.update().where(productos_table.c.id == producto_id).values(stock=stock))
            conn.commit()