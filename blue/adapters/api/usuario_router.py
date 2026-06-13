from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.application.services.usuario_service import UsuarioService
from app.domain.exceptions.exceptions import UsuarioDuplicado, UsuarioNoEncontrado
from app.adapters.api.schemas.usuario_schema import UsuarioRequest, UsuarioResponse, LoginRequest, RegisterRequest
from app.adapters.dependencies.container import get_usuario_repository, get_jwt_service
from app.adapters.dependencies.auth_dependency import get_current_user
from typing import Annotated

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

@router.post("/login", summary="Login de usuario", include_in_schema=False)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], user_repo = Depends(get_usuario_repository), jwt_service = Depends(get_jwt_service)):
    try:
        service = UsuarioService(user_repo)
        user = service.login(form_data.username, form_data.password)
        token = jwt_service.create_token({"id": user.id, "email": user.email, "admin": user.admin})
        return {"access_token": token}
    except UsuarioNoEncontrado as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.post("/register", summary="Registro público de nuevo usuario")
def register(request: RegisterRequest, user_repo = Depends(get_usuario_repository)):
    try:
        service = UsuarioService(user_repo)
        user = service.create_usuario(request.nombre, request.email, request.telefono, request.contraseña, False)
        return {"message": "Usuario registrado exitosamente", "id": user.id}
    except UsuarioDuplicado as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/add", summary="Agrega un nuevo usuario")
def create_usuario(my_user: Annotated[dict, Depends(get_current_user)], request: UsuarioRequest, user_repo = Depends(get_usuario_repository)):
    if not my_user["admin"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para crear usuarios")
    try:    
        service = UsuarioService(user_repo)
        return service.create_usuario(request.nombre, request.email, request.telefono, request.contraseña, request.admin)
    except UsuarioDuplicado as e:
         raise HTTPException(status_code=400, detail=str(e))

@router.get("/all", summary="Listar todos los usuarios")
def get_usuarios(my_user: Annotated[dict, Depends(get_current_user)], user_repo = Depends(get_usuario_repository)):
    if not my_user["admin"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para listar usuarios")
    service = UsuarioService(user_repo)
    return service.list_usuarios()
