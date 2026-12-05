from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.routers import auth, usuarios

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(usuarios.router)
app.include_router(auth.router)


@app.exception_handler(RequestValidationError)
def validacao_sem_input(request: Request, exc: RequestValidationError) -> JSONResponse:
    """422 no formato padrão do FastAPI, mas sem o campo "input" (a senha não volta no corpo)."""
    erros = [{k: v for k, v in erro.items() if k != "input"} for erro in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(erros)})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
