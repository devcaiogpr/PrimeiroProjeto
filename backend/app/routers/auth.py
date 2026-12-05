from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Usuario
from app.schemas import LoginRequest, UsuarioRead
from app.services import usuario as service

router = APIRouter(prefix="/auth", tags=["auth"])

DbSession = Annotated[Session, Depends(get_db)]

# Mesma resposta para login inexistente, malformado e senha errada.
CREDENCIAIS_INVALIDAS = "Login ou senha inválidos"


@router.post(
    "/login",
    response_model=UsuarioRead,
    status_code=status.HTTP_200_OK,
    responses={status.HTTP_401_UNAUTHORIZED: {"description": CREDENCIAIS_INVALIDAS}},
)
def login(credenciais: LoginRequest, db: DbSession) -> Usuario:
    usuario = service.autenticar(db, credenciais)
    if usuario is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=CREDENCIAIS_INVALIDAS)
    return usuario
