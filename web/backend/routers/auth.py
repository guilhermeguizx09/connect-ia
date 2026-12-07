
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import obter_banco
from ..models import Usuario
from ..schemas import UsuarioCriacao, UsuarioLogin, UsuarioResposta, TokenResposta
from ..security import (
    criar_hash_senha,
    verificar_senha,
    criar_token_acesso,
    verificar_token
)


router = APIRouter(prefix="/auth", tags=["Autenticação"])

bearer = HTTPBearer(auto_error=False)


# Identifica o usuário autenticado
def obter_usuario_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(bearer),
    banco: Session = Depends(obter_banco)
):
    if credenciais is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação necessária."
        )

    usuario_id = verificar_token(credenciais.credentials)

    if usuario_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado."
        )

    usuario = banco.scalar(
        select(Usuario).where(Usuario.id == usuario_id)
    )

    if usuario is None or not usuario.ativo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado ou inativo."
        )

    return usuario


# Cadastro
@router.post(
    "/registrar",
    response_model=UsuarioResposta,
    status_code=status.HTTP_201_CREATED
)
def registrar_usuario(
    dados: UsuarioCriacao,
    banco: Session = Depends(obter_banco)
):
    email = str(dados.email).strip().lower()

    usuario_existente = banco.scalar(
        select(Usuario).where(Usuario.email == email)
    )

    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este e-mail já está cadastrado."
        )

    novo_usuario = Usuario(
        nome=dados.nome.strip(),
        email=email,
        senha_hash=criar_hash_senha(dados.senha)
    )

    banco.add(novo_usuario)

    try:
        banco.commit()
        banco.refresh(novo_usuario)
    except Exception:
        banco.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Não foi possível concluir o cadastro."
        )

    return novo_usuario


# Login
@router.post(
    "/login",
    response_model=TokenResposta
)
def login(
    dados: UsuarioLogin,
    banco: Session = Depends(obter_banco)
):
    email = str(dados.email).strip().lower()

    usuario = banco.scalar(
        select(Usuario).where(Usuario.email == email)
    )

    if (
        usuario is None
        or not usuario.ativo
        or not verificar_senha(dados.senha, usuario.senha_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos."
        )

    token = criar_token_acesso(usuario.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Dados do usuário autenticado
@router.get(
    "/me",
    response_model=UsuarioResposta
)
def meu_perfil(
    usuario: Usuario = Depends(obter_usuario_atual)
):
    return usuario
