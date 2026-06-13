from dataclasses import dataclass

@dataclass
class Usuario:
    id: int | None
    nombre: str
    email: str
    telefono: str
    contraseña: str
    admin: bool