
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash
from jwt.exceptions import InvalidTokenError


# Localiza o .env na raiz do projeto Connect-IA
RAIZ_PROJETO = Path(__file__).resolve().parents[2]
ARQUIVO_ENV = RAIZ_PROJETO / ".env"

load_dotenv(ARQUIVO_ENV)

# Configuração dos tokens
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
TEMPO_EXPIRACAO_MINUTOS = 30

if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY não encontrada no arquivo .env."
    )


# Sistema de proteção de senhas com Argon2
password_hash = PasswordHash.recommended()


def criar_hash_senha(senha: str) -> str:
    """Transforma uma senha em um hash seguro."""
    return password_hash.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    """Verifica se a senha corresponde ao hash armazenado."""
    try:
        return password_hash.verify(senha, senha_hash)
    except Exception:
        return False


def criar_token_acesso(usuario_id: int) -> str:
    """Cria um token JWT para autenticar o usuário."""

    agora = datetime.now(timezone.utc)

    payload = {
        "sub": str(usuario_id),
        "iat": agora,
        "exp": agora + timedelta(
            minutes=TEMPO_EXPIRACAO_MINUTOS
        )
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def verificar_token(token: str):
    """Valida o token e retorna o ID do usuário."""

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        usuario_id = payload.get("sub")

        if not usuario_id:
            return None

        return int(usuario_id)

    except (InvalidTokenError, ValueError, TypeError):
        return None
