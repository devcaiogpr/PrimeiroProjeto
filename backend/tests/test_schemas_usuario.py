import pytest
from pydantic import ValidationError

from app.models import Usuario
from app.schemas import (
    LoginRequest,
    UsuarioCreate,
    UsuarioRead,
    UsuarioUpdate,
    normalizar_login,
)

SENHA = "senha-secreta-123"


def _create(**overrides) -> UsuarioCreate:
    dados = {"nome": "Caio", "login": "caio", "senha": SENHA}
    dados.update(overrides)
    return UsuarioCreate(**dados)


def _update(**overrides) -> UsuarioUpdate:
    dados = {"nome": "Caio", "login": "caio"}
    dados.update(overrides)
    return UsuarioUpdate(**dados)


# --- login -------------------------------------------------------------------


def test_normalizar_login():
    assert normalizar_login("  Caio.Silva ") == "caio.silva"


@pytest.mark.parametrize("schema", [_create, _update])
def test_login_normalizado_no_schema(schema):
    assert schema(login="  Caio.Silva ").login == "caio.silva"


@pytest.mark.parametrize("login", ["caio silva", "joão", "a@b.com", "ab", "a" * 61])
@pytest.mark.parametrize("schema", [_create, _update])
def test_login_invalido_rejeitado(schema, login):
    with pytest.raises(ValidationError):
        schema(login=login)


@pytest.mark.parametrize("login", ["abc", "a" * 60, "caio_silva-2.x"])
def test_login_nos_limites_aceito(login):
    assert _create(login=login).login == login


# --- nome --------------------------------------------------------------------


def test_nome_com_espacos_nas_pontas_e_aparado():
    assert _create(nome="  Caio Rodrigues  ").nome == "Caio Rodrigues"


def test_nome_com_120_aceito():
    assert _create(nome="n" * 120).nome == "n" * 120


@pytest.mark.parametrize("nome", ["", "   ", "n" * 121])
def test_nome_invalido_rejeitado(nome):
    with pytest.raises(ValidationError):
        _create(nome=nome)


# --- senha -------------------------------------------------------------------


@pytest.mark.parametrize("senha", ["s" * 8, "s" * 128])
@pytest.mark.parametrize("schema", [_create, _update])
def test_senha_nos_limites_aceita(schema, senha):
    assert schema(senha=senha).senha == senha


@pytest.mark.parametrize("senha", ["s" * 7, "s" * 129])
@pytest.mark.parametrize("schema", [_create, _update])
def test_senha_fora_dos_limites_rejeitada(schema, senha):
    with pytest.raises(ValidationError):
        schema(senha=senha)


@pytest.mark.parametrize("schema", [_create, _update])
def test_senha_preserva_espacos_nas_pontas(schema):
    assert schema(senha="  senha123  ").senha == "  senha123  "


def test_update_senha_vazia_vira_none():
    assert _update(senha="").senha is None


def test_update_senha_ausente_vira_none():
    assert _update().senha is None


# --- campos extras -----------------------------------------------------------


@pytest.mark.parametrize("extra", [{"id": "123"}, {"senha_hash": "x"}])
@pytest.mark.parametrize(
    "schema",
    [_create, _update, lambda **kw: LoginRequest(login="caio", senha="x", **kw)],
)
def test_campos_extras_rejeitados(schema, extra):
    with pytest.raises(ValidationError):
        schema(**extra)


# --- senha fora do repr ------------------------------------------------------


@pytest.mark.parametrize(
    "objeto",
    [
        lambda: _create(),
        lambda: _update(senha=SENHA),
        lambda: LoginRequest(login="caio", senha=SENHA),
    ],
)
def test_repr_nao_mostra_senha(objeto):
    texto = repr(objeto())
    assert SENHA not in texto
    assert "senha" not in texto


def test_erro_de_validacao_nao_mostra_senha():
    with pytest.raises(ValidationError) as erro:
        _create(senha="curta")
    assert "curta" not in str(erro.value)


# --- UsuarioRead -------------------------------------------------------------


def test_usuario_read_a_partir_do_orm(db_session):
    usuario = Usuario(nome="Caio", login="caio", senha_hash="hash-fake")
    db_session.add(usuario)
    db_session.commit()
    db_session.refresh(usuario)

    lido = UsuarioRead.model_validate(usuario)
    dados = lido.model_dump()

    assert set(dados) == {"id", "nome", "login", "data_atualizacao"}
    assert "senha" not in dados
    assert "senha_hash" not in dados

    data_json = lido.model_dump(mode="json")["data_atualizacao"]
    assert data_json.endswith(("Z", "+00:00"))


# --- LoginRequest ------------------------------------------------------------


def test_login_request_aceita_login_malformado_e_normaliza():
    req = LoginRequest(login=" Joã o!! ", senha="x")
    assert req.login == "joã o!!"


def test_login_request_senha_vazia_rejeitada():
    with pytest.raises(ValidationError):
        LoginRequest(login="caio", senha="")
