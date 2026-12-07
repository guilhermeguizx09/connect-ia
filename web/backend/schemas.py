
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# AUTENTICAÇÃO

class UsuarioCriacao(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)


class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=1, max_length=128)


class UsuarioResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr
    ativo: bool


class TokenResposta(BaseModel):
    access_token: str
    token_type: str = "bearer"


# CONVERSAS

class MensagemCriacao(BaseModel):
    conteudo: str = Field(min_length=1, max_length=10000)


class ConversaCriacao(BaseModel):
    titulo: str = Field(
        default="Nova conversa",
        min_length=1,
        max_length=200
    )


# ATLETAS

class AtletaCriacao(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    idade: int | None = Field(default=None, ge=1, le=120)
    modalidade: str | None = Field(default=None, max_length=100)


class AtletaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    idade: int | None
    modalidade: str | None


# TREINOS

class TreinoCriacao(BaseModel):
    nome: str = Field(min_length=2, max_length=150)
    modalidade: str | None = Field(default=None, max_length=100)
    data: str | None = Field(default=None, max_length=30)
    observacao: str | None = Field(default=None, max_length=5000)


class TreinoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    modalidade: str | None
    data: str | None
    observacao: str | None


# JOGOS

class JogoCriacao(BaseModel):
    adversario: str = Field(min_length=2, max_length=150)
    modalidade: str | None = Field(default=None, max_length=100)
    data: str | None = Field(default=None, max_length=30)
    local: str | None = Field(default=None, max_length=200)
    resultado: str | None = Field(default=None, max_length=100)
    observacao: str | None = Field(default=None, max_length=5000)


class JogoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    adversario: str
    modalidade: str | None
    data: str | None
    local: str | None
    resultado: str | None
    observacao: str | None
