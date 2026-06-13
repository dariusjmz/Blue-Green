from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from app.adapters.dependencies.container import get_jwt_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/usuarios/login")

def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    jwt_service = Depends(get_jwt_service)
) -> dict:
    try:
        return jwt_service.verify_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Token inválido")