from pydantic import BaseModel, Field

class UsuarioRequest(BaseModel):
    nombre: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    telefono: str = Field(..., pattern=r"^\d{10}$")
    contraseña: str = Field(..., min_length=1)
    admin: bool

class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    email: str
    telefono: str
    contraseña: str

class UsuarioIdRequest(BaseModel):
    id: int = Field(gt=0)

class LoginRequest(BaseModel):
    email: str = Field(..., min_length=1)
    contraseña: str = Field(..., min_length=1)

class RegisterRequest(BaseModel):
    nombre: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    telefono: str = Field(..., pattern=r"^\d{10}$")
    contraseña: str = Field(..., min_length=1)