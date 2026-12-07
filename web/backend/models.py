
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def agora():
    return datetime.now(timezone.utc)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    nome: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )

    senha_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, nullable=False
    )

    conversas: Mapped[list["Conversa"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan"
    )

    atletas: Mapped[list["Atleta"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan"
    )

    treinos: Mapped[list["Treino"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan"
    )

    jogos: Mapped[list["Jogo"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan"
    )


class Conversa(Base):
    __tablename__ = "conversas"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    titulo: Mapped[str] = mapped_column(
        String(200), default="Nova conversa", nullable=False
    )

    criada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, nullable=False
    )

    usuario: Mapped["Usuario"] = relationship(
        back_populates="conversas"
    )

    mensagens: Mapped[list["Mensagem"]] = relationship(
        back_populates="conversa",
        cascade="all, delete-orphan",
        order_by="Mensagem.criada_em"
    )


class Mensagem(Base):
    __tablename__ = "mensagens"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    conversa_id: Mapped[int] = mapped_column(
        ForeignKey("conversas.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    papel: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    conteudo: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    criada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, nullable=False
    )

    conversa: Mapped["Conversa"] = relationship(
        back_populates="mensagens"
    )


# =====================================
# GESTÃO DE ATLETAS
# =====================================

class Atleta(Base):
    __tablename__ = "atletas"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    nome: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    idade: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    modalidade: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    usuario: Mapped["Usuario"] = relationship(
        back_populates="atletas"
    )


# =====================================
# GESTÃO DE TREINOS
# =====================================

class Treino(Base):
    __tablename__ = "treinos"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    nome: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    modalidade: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    data: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    observacao: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    usuario: Mapped["Usuario"] = relationship(
        back_populates="treinos"
    )


# =====================================
# GESTÃO DE JOGOS
# =====================================

class Jogo(Base):
    __tablename__ = "jogos"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    adversario: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    modalidade: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    data: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    local: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )

    resultado: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    observacao: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    usuario: Mapped["Usuario"] = relationship(
        back_populates="jogos"
    )
