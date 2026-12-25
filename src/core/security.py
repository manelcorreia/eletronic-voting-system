from datetime import timedelta, datetime, timezone

import jwt
from pwdlib import PasswordHash

from src.core.exceptions import TokenInvalidoError
from src.core.config import ALGORITHM, SECRET_KEY

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)

def criar_token(utilizador_id: int, tipo: str, validade: timedelta) -> str:
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(utilizador_id),
        "type": tipo,
        "iat": agora,
        "exp": agora + validade
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def ler_token(token: str, tipo: str) -> int:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise TokenInvalidoError("token inválido ou expirado")
    if payload.get("type") != tipo:
        raise TokenInvalidoError("tipo de token errado")
    return int(payload["sub"])