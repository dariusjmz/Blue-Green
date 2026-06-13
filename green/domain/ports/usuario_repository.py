from abc import ABC, abstractmethod
from typing import List
from app.domain.models.usuario import Usuario

class UsuarioRepository(ABC):

    @abstractmethod
    def create(self, usuario: Usuario) -> Usuario:
        pass

    @abstractmethod
    def get_all(self) -> List[Usuario]:
        pass

    @abstractmethod
    def get_usuario_by_id(self, usuario_id: int) -> Usuario | None:
        pass

    @abstractmethod
    def login(self, email: str, contraseña: str) -> Usuario | None:
        pass