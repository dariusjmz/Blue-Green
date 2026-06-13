from jose import jwt, JWTError
from datetime import datetime, timedelta
from app.domain.ports.auth_port import AuthPort

SECRET_KEY = "123456789"
ALGORITHM = "HS256"
EXPIRE_MINUTES = 60


class JWTService(AuthPort):

    def create_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=EXPIRE_MINUTES)
        to_encode.update({"exp": expire})

        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    def verify_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError:
            raise Exception("Invalid token")