from app.domain.models.usuario import Usuario
from app.domain.ports.usuario_repository import UsuarioRepository
from app.domain.exceptions.exceptions import UsuarioDuplicado, UsuarioNoEncontrado

class UsuarioService:

    def __init__(self, repository: UsuarioRepository):
        self.repository = repository

    def create_usuario(self, nombre: str, email: str, telefono: str, contraseña: str, admin: bool) -> Usuario:
        try:    
            usuario = Usuario(id=None, nombre=nombre, email=email, telefono=telefono, contraseña=contraseña, admin=admin)
            return self.repository.create(usuario)
        except UsuarioDuplicado:
            raise UsuarioDuplicado(f"El correo {email} ya está registrado")

    def list_usuarios(self):
        return self.repository.get_all()

    def login(self, email: str, contraseña: str):
        user = self.repository.login(email, contraseña)
        if user is None:
            raise UsuarioNoEncontrado("Credenciales invalidas")
        return user