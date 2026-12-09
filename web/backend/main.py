
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import criar_tabelas
from .routers.auth import router as auth_router
from .routers.conversas import router as conversas_router
from .routers.gestao import router as gestao_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    criar_tabelas()
    yield


app = FastAPI(
    title="Connect-IA API",
    description="API da plataforma Connect-IA, da Connect Spots.",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://connect-ia.netlify.app",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


app.include_router(auth_router)
app.include_router(conversas_router)
app.include_router(gestao_router)


@app.get("/")
def inicio():
    return {
        "mensagem": "Connect-IA está funcionando!",
        "status": "online"
    }


@app.get("/status")
def verificar_status():
    return {
        "status": "online",
        "servico": "Connect-IA API"
    }
