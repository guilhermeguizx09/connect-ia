
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import obter_banco
from ..models import Atleta, Treino, Jogo, Usuario
from ..schemas import (
    AtletaCriacao,
    AtletaResposta,
    TreinoCriacao,
    TreinoResposta,
    JogoCriacao,
    JogoResposta,
)
from .auth import obter_usuario_atual


router = APIRouter(
    tags=["Gerenciamento"]
)


# =====================================================
# ATLETAS
# =====================================================

@router.post(
    "/atletas",
    response_model=AtletaResposta,
    status_code=status.HTTP_201_CREATED
)
def cadastrar_atleta(
    dados: AtletaCriacao,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    atleta = Atleta(
        nome=dados.nome,
        idade=dados.idade,
        modalidade=dados.modalidade,
        usuario_id=usuario.id
    )

    banco.add(atleta)
    banco.commit()
    banco.refresh(atleta)

    return atleta


@router.get(
    "/atletas",
    response_model=list[AtletaResposta]
)
def listar_atletas(
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    consulta = select(Atleta).where(
        Atleta.usuario_id == usuario.id
    ).order_by(Atleta.nome)

    return banco.scalars(consulta).all()


@router.put(
    "/atletas/{atleta_id}",
    response_model=AtletaResposta
)
def editar_atleta(
    atleta_id: int,
    dados: AtletaCriacao,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    atleta = banco.scalar(
        select(Atleta).where(
            Atleta.id == atleta_id,
            Atleta.usuario_id == usuario.id
        )
    )

    if atleta is None:
        raise HTTPException(
            status_code=404,
            detail="Atleta não encontrado."
        )

    atleta.nome = dados.nome
    atleta.idade = dados.idade
    atleta.modalidade = dados.modalidade

    banco.commit()
    banco.refresh(atleta)

    return atleta


@router.delete(
    "/atletas/{atleta_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_atleta(
    atleta_id: int,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    atleta = banco.scalar(
        select(Atleta).where(
            Atleta.id == atleta_id,
            Atleta.usuario_id == usuario.id
        )
    )

    if atleta is None:
        raise HTTPException(
            status_code=404,
            detail="Atleta não encontrado."
        )

    banco.delete(atleta)
    banco.commit()


# =====================================================
# TREINOS
# =====================================================

@router.post(
    "/treinos",
    response_model=TreinoResposta,
    status_code=status.HTTP_201_CREATED
)
def cadastrar_treino(
    dados: TreinoCriacao,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    treino = Treino(
        nome=dados.nome,
        modalidade=dados.modalidade,
        data=dados.data,
        observacao=dados.observacao,
        usuario_id=usuario.id
    )

    banco.add(treino)
    banco.commit()
    banco.refresh(treino)

    return treino


@router.get(
    "/treinos",
    response_model=list[TreinoResposta]
)
def listar_treinos(
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    consulta = select(Treino).where(
        Treino.usuario_id == usuario.id
    ).order_by(Treino.data.desc())

    return banco.scalars(consulta).all()


@router.put(
    "/treinos/{treino_id}",
    response_model=TreinoResposta
)
def editar_treino(
    treino_id: int,
    dados: TreinoCriacao,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    treino = banco.scalar(
        select(Treino).where(
            Treino.id == treino_id,
            Treino.usuario_id == usuario.id
        )
    )

    if treino is None:
        raise HTTPException(
            status_code=404,
            detail="Treino não encontrado."
        )

    treino.nome = dados.nome
    treino.modalidade = dados.modalidade
    treino.data = dados.data
    treino.observacao = dados.observacao

    banco.commit()
    banco.refresh(treino)

    return treino


@router.delete(
    "/treinos/{treino_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_treino(
    treino_id: int,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    treino = banco.scalar(
        select(Treino).where(
            Treino.id == treino_id,
            Treino.usuario_id == usuario.id
        )
    )

    if treino is None:
        raise HTTPException(
            status_code=404,
            detail="Treino não encontrado."
        )

    banco.delete(treino)
    banco.commit()


# =====================================================
# JOGOS
# =====================================================

@router.post(
    "/jogos",
    response_model=JogoResposta,
    status_code=status.HTTP_201_CREATED
)
def cadastrar_jogo(
    dados: JogoCriacao,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    jogo = Jogo(
        adversario=dados.adversario,
        modalidade=dados.modalidade,
        data=dados.data,
        local=dados.local,
        resultado=dados.resultado,
        observacao=dados.observacao,
        usuario_id=usuario.id
    )

    banco.add(jogo)
    banco.commit()
    banco.refresh(jogo)

    return jogo


@router.get(
    "/jogos",
    response_model=list[JogoResposta]
)
def listar_jogos(
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    consulta = select(Jogo).where(
        Jogo.usuario_id == usuario.id
    ).order_by(Jogo.data.desc())

    return banco.scalars(consulta).all()


@router.put(
    "/jogos/{jogo_id}",
    response_model=JogoResposta
)
def editar_jogo(
    jogo_id: int,
    dados: JogoCriacao,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    jogo = banco.scalar(
        select(Jogo).where(
            Jogo.id == jogo_id,
            Jogo.usuario_id == usuario.id
        )
    )

    if jogo is None:
        raise HTTPException(
            status_code=404,
            detail="Jogo não encontrado."
        )

    jogo.adversario = dados.adversario
    jogo.modalidade = dados.modalidade
    jogo.data = dados.data
    jogo.local = dados.local
    jogo.resultado = dados.resultado
    jogo.observacao = dados.observacao

    banco.commit()
    banco.refresh(jogo)

    return jogo


@router.delete(
    "/jogos/{jogo_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_jogo(
    jogo_id: int,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    jogo = banco.scalar(
        select(Jogo).where(
            Jogo.id == jogo_id,
            Jogo.usuario_id == usuario.id
        )
    )

    if jogo is None:
        raise HTTPException(
            status_code=404,
            detail="Jogo não encontrado."
        )

    banco.delete(jogo)
    banco.commit()
