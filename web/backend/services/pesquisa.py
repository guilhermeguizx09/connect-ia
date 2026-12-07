
import os
from pathlib import Path
from datetime import date, timedelta
from urllib.parse import urlparse

from dotenv import load_dotenv
from tavily import TavilyClient


RAIZ_PROJETO = Path(__file__).resolve().parents[3]
load_dotenv(RAIZ_PROJETO / ".env")


class ServicoPesquisa:

    FONTES_OFICIAIS_HANDEBOL = [
        "cbhb.org.br",
        "ihf.info",
        "cob.org.br",
        "olympics.com",
    ]

    def __init__(self):
        chave = os.getenv("TAVILY_API_KEY", "").strip()

        if not chave:
            raise RuntimeError(
                "TAVILY_API_KEY não encontrada no arquivo .env."
            )

        self.cliente = TavilyClient(api_key=chave)

    @staticmethod
    def _data_valida(valor):
        if not valor:
            return None

        try:
            return date.fromisoformat(str(valor)[:10])
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _dominio(url):
        try:
            return (
                urlparse(url).hostname or ""
            ).lower().removeprefix("www.")
        except (ValueError, AttributeError):
            return ""

    @staticmethod
    def _eh_handebol(pergunta):
        termos = ["handebol", "handball", "cbhb"]
        texto = pergunta.lower()
        return any(termo in texto for termo in termos)

    def _buscar(self, pergunta, recente=True):

        parametros = {
            "query": pergunta,
            "search_depth": "advanced" if recente else "basic",
            "max_results": 8,
            "include_answer": False,
            "include_raw_content": False,
        }

        if recente:
            parametros["topic"] = "news"
            parametros["days"] = 7

        if self._eh_handebol(pergunta):
            parametros["include_domains"] = (
                self.FONTES_OFICIAIS_HANDEBOL
            )
            parametros["include_domains_mode"] = "prefer"

        resposta = self.cliente.search(**parametros)
        return resposta.get("results", [])

    def pesquisar(self, pergunta: str) -> str:

        pergunta = pergunta.strip()

        if not pergunta:
            return ""

        try:
            hoje = date.today()
            inicio = hoje - timedelta(days=7)

            # Primeira pesquisa: notícias dos últimos sete dias.
            resultados = self._buscar(pergunta, recente=True)

            def possui_data_recente(lista):
                for item in lista:
                    data = self._data_valida(
                        item.get("published_date")
                        or item.get("published")
                    )

                    if data and inicio <= data <= hoje:
                        return True

                return False

            # Segunda pesquisa: executada se não houver resultados
            # ou se nenhum resultado tiver data recente confirmada.
            busca_complementar = False

            if not possui_data_recente(resultados):
                busca_complementar = True
                complementares = self._buscar(
                    pergunta,
                    recente=False
                )

                urls_existentes = {
                    item.get("url")
                    for item in resultados
                }

                for item in complementares:
                    if item.get("url") not in urls_existentes:
                        resultados.append(item)

            if not resultados:
                return "Nenhum resultado foi encontrado."

            textos = []

            for item in resultados:

                titulo = item.get("title") or "Sem título"
                url = item.get("url") or ""
                conteudo = item.get("content") or ""

                if not url or not conteudo.strip():
                    continue

                data_publicacao = self._data_valida(
                    item.get("published_date")
                    or item.get("published")
                )

                if data_publicacao:
                    data_texto = data_publicacao.isoformat()

                    if inicio <= data_publicacao <= hoje:
                        classificacao = (
                            "DATA DENTRO DOS ÚLTIMOS 7 DIAS"
                        )
                    elif data_publicacao > hoje:
                        classificacao = "DATA FUTURA — NÃO CONFIRMAR"
                    else:
                        classificacao = (
                            "PUBLICAÇÃO ANTERIOR AOS ÚLTIMOS 7 DIAS"
                        )
                else:
                    data_texto = "NÃO INFORMADA"
                    classificacao = "DATA NÃO CONFIRMADA"

                dominio = self._dominio(url)

                textos.append(
                    f"TÍTULO: {titulo}\n"
                    f"DOMÍNIO: {dominio}\n"
                    f"DATA INFORMADA PELA FONTE: {data_texto}\n"
                    f"CLASSIFICAÇÃO DA DATA: {classificacao}\n"
                    f"LINK ORIGINAL: {url}\n"
                    f"CONTEÚDO: {conteudo[:2500]}"
                )

            if not textos:
                return (
                    "A pesquisa foi realizada, mas não encontrou "
                    "conteúdos utilizáveis."
                )

            situacao = (
                "Foi realizada uma busca complementar."
                if busca_complementar
                else "Foram encontrados resultados recentes."
            )

            return (
                f"DATA DA CONSULTA: {hoje.isoformat()}\n"
                f"PERÍODO RECENTE: {inicio.isoformat()} "
                f"até {hoje.isoformat()}\n"
                f"OBSERVAÇÃO: {situacao}\n\n"
                "REGRAS OBRIGATÓRIAS:\n"
                "- Só classifique como recente um resultado "
                "marcado como DATA DENTRO DOS ÚLTIMOS 7 DIAS.\n"
                "- Não confunda a data de um evento com a "
                "data de publicação.\n"
                "- Não invente datas, títulos ou links.\n"
                "- Preserve os links originais.\n"
                "- Resultados sem data devem ser identificados "
                "como data não confirmada.\n\n"
                + "\n\n".join(textos)
            )

        except Exception as erro:
            print("Erro na pesquisa Tavily:", erro)

            return (
                "Não foi possível consultar a internet "
                "neste momento."
            )
