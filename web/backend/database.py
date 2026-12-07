from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Banco exclusivo da versão web
BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{(BASE_DIR / 'connect_ia_web.db').as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)


class Base(DeclarativeBase):
    pass


def obter_banco():
    banco = SessionLocal()

    try:
        yield banco
    finally:
        banco.close()


def criar_tabelas():
    # Importa os modelos para registrá-los no SQLAlchemy.
    from . import models

    Base.metadata.create_all(bind=engine)
