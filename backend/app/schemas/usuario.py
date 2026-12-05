from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints


def normalizar_login(valor: Any) -> Any:
    """Única fonte da normalização do login: sem espaços nas pontas e em minúsculas.

    Valores que não são str passam intactos, para o Pydantic acusar o erro de tipo.
    """
    if isinstance(valor, str):
        return valor.strip().lower()
    return valor


def _vazio_para_none(valor: Any) -> Any:
    return None if valor == "" else valor


Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Login = Annotated[
    str,
    BeforeValidator(normalizar_login),
    StringConstraints(min_length=3, max_length=60, pattern=r"^[a-z0-9._-]+$"),
]
# Senha sem strip e sem regras de composição.
Senha = Annotated[str, Field(min_length=8, max_length=128, repr=False)]

_CONFIG_ENTRADA = ConfigDict(extra="forbid", hide_input_in_errors=True)


class UsuarioCreate(BaseModel):
    model_config = _CONFIG_ENTRADA

    nome: Nome
    login: Login
    senha: Senha


class UsuarioUpdate(BaseModel):
    model_config = _CONFIG_ENTRADA

    nome: Nome
    login: Login
    # Ausente ou "" = None = mantém a senha atual.
    senha: Annotated[str | None, BeforeValidator(_vazio_para_none)] = Field(
        default=None, min_length=8, max_length=128, repr=False
    )


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nome: str
    login: str
    data_atualizacao: datetime


class LoginRequest(BaseModel):
    """Login só normalizado, sem checar formato: login inexistente e malformado
    devem receber a mesma resposta."""

    model_config = _CONFIG_ENTRADA

    login: Annotated[str, BeforeValidator(normalizar_login)]
    senha: Annotated[str, Field(min_length=1, max_length=128, repr=False)]
