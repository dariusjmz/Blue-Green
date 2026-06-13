from sqlalchemy import Table, Column, Integer, String, Boolean
from sqlalchemy.exc import IntegrityError
from app.domain.models.usuario import Usuario
from app.domain.ports.usuario_repository import UsuarioRepository
from app.domain.exceptions.exceptions import UsuarioDuplicado
from passlib.hash import argon2
from app.infrastructure.db.mysql.database import engine, metadata

usuarios_table = Table(
    "usuarios",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nombre", String(255)),
    Column("email", String(255), unique=True),
    Column("telefono", String(255)),
    Column("contraseña", String(255)),
    Column("admin", Boolean, default=False)
)

metadata.create_all(engine)

class MySQLUsuarioRepository(UsuarioRepository):

    def create(self, usuario: Usuario) -> Usuario:
        with engine.connect() as conn:    
            try:   
                hashed_password = argon2.hash(usuario.contraseña[:72])
                result = conn.execute(
                    usuarios_table.insert().values(
                        nombre=usuario.nombre,
                        email=usuario.email,
                        telefono=usuario.telefono,
                        contraseña=hashed_password,
                        admin=usuario.admin
                    )
                )
                conn.commit()
                if result.rowcount == 0:
                    return None
                return Usuario(id=result.inserted_primary_key[0], nombre=usuario.nombre, email=usuario.email, telefono=usuario.telefono, contraseña=hashed_password, admin=usuario.admin)
            except IntegrityError:
                raise UsuarioDuplicado("El correo a registrar ya existe")


    def get_all(self):
        with engine.connect() as conn:
            result = conn.execute(usuarios_table.select())
            return [Usuario(id=row.id, nombre=row.nombre, email=row.email, telefono=row.telefono, contraseña=row.contraseña, admin=row.admin) for row in result]

    def get_usuario_by_id(self, usuario_id: int) -> Usuario | None:
        with engine.connect() as conn:
            result = conn.execute(usuarios_table.select().where(usuarios_table.c.id == usuario_id))
            row = result.fetchone()
            if row is None:
                return None
            return Usuario(id=row.id, nombre=row.nombre, email=row.email, telefono=row.telefono, contraseña=row.contraseña, admin=row.admin)

    def login(self, email: str, contraseña: str) -> Usuario | None:
        with engine.connect() as conn:
            result = conn.execute(usuarios_table.select().where(usuarios_table.c.email == email))
            row = result.fetchone()
            if row is None:
                return None
            if argon2.verify(contraseña, row.contraseña) == False:
                return None
            return Usuario(id=row.id, nombre=row.nombre, email=row.email, telefono=row.telefono, contraseña=row.contraseña, admin=row.admin)