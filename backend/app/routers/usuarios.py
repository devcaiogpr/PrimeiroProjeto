from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Usuario
from app.schemas import UsuarioCreate, UsuarioRead, UsuarioUpdate
from app.services import usuario as service
from app.services.erros import LoginJaExisteError, UsuarioNaoEncontradoError

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

DbSession = Annotated[Session, Depends(get_db)]

NAO_ENCONTRADO = "Usuário não encontrado"
LOGIN_JA_EXISTE = "Login já existe"

_RESP_404 = {status.HTTP_404_NOT_FOUND: {"description": NAO_ENCONTRADO}}
_RESP_409 = {status.HTTP_409_CONFLICT: {"description": LOGIN_JA_EXISTE}}


def _404() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_ENCONTRADO)


def _409() -> HTTPException:
    return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=LOGIN_JA_EXISTE)


@router.get("", response_model=list[UsuarioRead], status_code=status.HTTP_200_OK)
def listar_usuarios(db: DbSession) -> list[Usuario]:
    return service.listar(db)


@router.get(
    "/{usuario_id}",
    response_model=UsuarioRead,
    status_code=status.HTTP_200_OK,
    responses=_RESP_404,
)
def obter_usuario(usuario_id: str, db: DbSession) -> Usuario:
    try:
        return service.obter(db, usuario_id)
    except UsuarioNaoEncontradoError:
        raise _404() from None


@router.post(
    "",
    response_model=UsuarioRead,
    status_code=status.HTTP_201_CREATED,
    responses=_RESP_409,
)
def criar_usuario(dados: UsuarioCreate, db: DbSession) -> Usuario:
    try:
        return service.criar(db, dados)
    except LoginJaExisteError:
        raise _409() from None


@router.put(
    "/{usuario_id}",
    response_model=UsuarioRead,
    status_code=status.HTTP_200_OK,
    responses={**_RESP_404, **_RESP_409},
)
def atualizar_usuario(usuario_id: str, dados: UsuarioUpdate, db: DbSession) -> Usuario:
    try:
        return service.atualizar(db, usuario_id, dados)
    except UsuarioNaoEncontradoError:
        raise _404() from None
    except LoginJaExisteError:
        raise _409() from None


@router.delete(
    "/{usuario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_RESP_404,
)
def excluir_usuario(usuario_id: str, db: DbSession) -> None:
    try:
        service.excluir(db, usuario_id)
    except UsuarioNaoEncontradoError:
        raise _404() from None
