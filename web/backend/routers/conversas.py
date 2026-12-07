
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import obter_banco
from ..models import Usuario, Conversa, Mensagem
from ..services.ia import ServicoIA
from ..services.pesquisa import ServicoPesquisa
from .auth import obter_usuario_atual


router = APIRouter(
    prefix="/conversas",
    tags=["Conversas"]
)


# Inicializa os serviços
servico_ia = ServicoIA()
servico_pesquisa = ServicoPesquisa()


# Modelos de resposta
class MensagemResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    papel: str
    conteudo: str
    criada_em: datetime


class ConversaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    criada_em: datetime


class ConversaDetalhada(ConversaResposta):
    mensagens: list[MensagemResposta]


class MensagemNova(BaseModel):
    conteudo: str = Field(min_length=1, max_length=10000)


class ConversaNova(BaseModel):
    titulo: str = Field(
        default="Nova conversa",
        min_length=1,
        max_length=200
    )


class PerguntaNova(BaseModel):
    conteudo: str = Field(min_length=1, max_length=10000)


class RespostaIA(BaseModel):
    pergunta: str
    resposta: str
    pesquisa_realizada: bool


# Criar conversa
@router.post(
    "",
    response_model=ConversaResposta,
    status_code=status.HTTP_201_CREATED
)
def criar_conversa(
    dados: ConversaNova,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    titulo = dados.titulo.strip()

    if not titulo:
        raise HTTPException(
            status_code=400,
            detail="O título não pode ficar vazio."
        )

    conversa = Conversa(
        usuario_id=usuario.id,
        titulo=titulo
    )

    banco.add(conversa)
    banco.commit()
    banco.refresh(conversa)

    return conversa


# Listar somente as conversas do usuário autenticado
@router.get(
    "",
    response_model=list[ConversaResposta]
)
def listar_conversas(
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    conversas = banco.scalars(
        select(Conversa)
        .where(Conversa.usuario_id == usuario.id)
        .order_by(Conversa.criada_em.desc())
    ).all()

    return conversas


# Recuperar uma conversa e seu histórico
@router.get(
    "/{conversa_id}",
    response_model=ConversaDetalhada
)
def obter_conversa(
    conversa_id: int,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    conversa = banco.scalar(
        select(Conversa)
        .where(
            Conversa.id == conversa_id,
            Conversa.usuario_id == usuario.id
        )
    )

    if conversa is None:
        raise HTTPException(
            status_code=404,
            detail="Conversa não encontrada."
        )

    return conversa


# Salvar mensagem manualmente
@router.post(
    "/{conversa_id}/mensagens",
    response_model=MensagemResposta,
    status_code=status.HTTP_201_CREATED
)
def adicionar_mensagem(
    conversa_id: int,
    dados: MensagemNova,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    conversa = banco.scalar(
        select(Conversa)
        .where(
            Conversa.id == conversa_id,
            Conversa.usuario_id == usuario.id
        )
    )

    if conversa is None:
        raise HTTPException(
            status_code=404,
            detail="Conversa não encontrada."
        )

    conteudo = dados.conteudo.strip()

    if not conteudo:
        raise HTTPException(
            status_code=400,
            detail="A mensagem não pode ficar vazia."
        )

    mensagem = Mensagem(
        conversa_id=conversa.id,
        papel="user",
        conteudo=conteudo
    )

    banco.add(mensagem)
    banco.commit()
    banco.refresh(mensagem)

    return mensagem


# Perguntar à inteligência artificial
@router.post(
    "/{conversa_id}/perguntar",
    response_model=RespostaIA
)
def perguntar_ia(
    conversa_id: int,
    dados: PerguntaNova,
    banco: Session = Depends(obter_banco),
    usuario: Usuario = Depends(obter_usuario_atual)
):
    # Confere se a conversa pertence ao usuário.
    conversa = banco.scalar(
        select(Conversa)
        .where(
            Conversa.id == conversa_id,
            Conversa.usuario_id == usuario.id
        )
    )

    if conversa is None:
        raise HTTPException(
            status_code=404,
            detail="Conversa não encontrada."
        )

    pergunta = dados.conteudo.strip()

    if not pergunta:
        raise HTTPException(
            status_code=400,
            detail="Digite uma pergunta."
        )

    # Verifica se a pergunta precisa de pesquisa externa.
    termos_pesquisa = [
        "hoje",
        "ontem",
        "atualmente",
        "atualizado",
        "atualizada",
        "recentemente",
        "últimas notícias",
        "notícias recentes",
        "notícias de hoje",
        "notícias de ontem",
        "resultado de hoje",
        "classificação atual",
        "tabela atual",
        "preço atual",
        "fonte",
        "fontes",
        "pesquise",
        "pesquisar na internet",
        "na internet",
        "notícias sobre",
        "quando será",
        "próximo jogo",
        "próximos jogos"
    ]

    pergunta_normalizada = pergunta.lower()

    precisa_pesquisar = any(
        termo in pergunta_normalizada
        for termo in termos_pesquisa
    )

    resultados_pesquisa = ""

    # Pesquisa externa quando necessário.
    if precisa_pesquisar:
        try:
            resultados_pesquisa = servico_pesquisa.pesquisar(
                pergunta
            )

            if not resultados_pesquisa:
                resultados_pesquisa = ""

            elif resultados_pesquisa.startswith(
                "Não foi possível consultar"
            ):
                resultados_pesquisa = ""

        except Exception as erro:
            print("Erro na pesquisa externa:", erro)
            resultados_pesquisa = ""

    # Recupera as últimas 20 mensagens ANTES da pergunta atual.
    historico_banco = banco.scalars(
        select(Mensagem)
        .where(
            Mensagem.conversa_id == conversa.id
        )
        .order_by(
            Mensagem.criada_em.desc(),
            Mensagem.id.desc()
        )
        .limit(20)
    ).all()

    # Inverte para manter a ordem cronológica.
    historico_banco.reverse()

    historico = [
        {
            "papel": mensagem.papel,
            "conteudo": mensagem.conteudo
        }
        for mensagem in historico_banco
        if mensagem.papel in ("user", "assistant")
    ]

    # Salva a pergunta atual.
    mensagem_usuario = Mensagem(
        conversa_id=conversa.id,
        papel="user",
        conteudo=pergunta
    )

    banco.add(mensagem_usuario)
    banco.commit()

    # Consulta a IA com o histórico anterior.
    try:
        resposta = servico_ia.responder(
            pergunta=pergunta,
            resultados_pesquisa=resultados_pesquisa,
            historico=historico
        )

        # Não salva mensagens de erro da API como respostas normais.
        erros_api = [
            "A autenticação com a Tokia falhou.",
            "O limite ou saldo disponível na API foi atingido.",
            "A resposta demorou.",
            "Não foi possível conectar à Tokia.",
            "A Tokia retornou um erro no serviço.",
            "Ocorreu um erro inesperado"
        ]

        if any(erro in resposta for erro in erros_api):
            raise HTTPException(
                status_code=503,
                detail=resposta
            )

        mensagem_assistente = Mensagem(
            conversa_id=conversa.id,
            papel="assistant",
            conteudo=resposta
        )

        banco.add(mensagem_assistente)
        banco.commit()

        return {
            "pergunta": pergunta,
            "resposta": resposta,
            "pesquisa_realizada": precisa_pesquisar
        }

    except HTTPException:
        banco.rollback()
        raise

    except Exception as erro:
        banco.rollback()

        print("Erro ao processar pergunta:", erro)

        raise HTTPException(
            status_code=503,
            detail=(
                "Não foi possível gerar uma resposta "
                "neste momento. Tente novamente."
            )
        )
