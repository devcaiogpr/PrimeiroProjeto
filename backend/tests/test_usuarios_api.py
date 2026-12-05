from datetime import UTC, datetime

import pytest

from app.models import Usuario

SENHA = "senha-secreta-123"
ID_INEXISTENTE = "00000000-0000-4000-8000-000000000000"
CAMPOS_READ = {"id", "nome", "login", "data_atualizacao"}


def _criar(client, **overrides) -> dict:
    dados = {"nome": "Caio", "login": "caio", "senha": SENHA}
    dados.update(overrides)
    response = client.post("/usuarios", json=dados)
    assert response.status_code == 201, response.text
    return response.json()


def _hash_no_banco(db_session, usuario_id: str) -> str:
    db_session.expire_all()  # a sessão é compartilhada com o endpoint: força nova leitura
    return db_session.get(Usuario, usuario_id).senha_hash


# --- POST --------------------------------------------------------------------


def test_post_cria_usuario(client):
    response = client.post(
        "/usuarios", json={"nome": "Caio Silva", "login": "  Caio.Silva ", "senha": SENHA}
    )

    assert response.status_code == 201
    corpo = response.json()
    assert set(corpo) == CAMPOS_READ
    assert len(corpo["id"]) == 36
    assert corpo["login"] == "caio.silva"
    assert corpo["nome"] == "Caio Silva"


@pytest.mark.parametrize("login_repetido", ["caio", "CAIO", "  Caio  "])
def test_post_login_duplicado_409(client, login_repetido):
    _criar(client, login="caio")

    response = client.post(
        "/usuarios", json={"nome": "Outro", "login": login_repetido, "senha": SENHA}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Login já existe"}


@pytest.mark.parametrize(
    "dados",
    [
        {"nome": "Caio", "login": "caio", "senha": "curta1"},
        {"nome": "Caio", "login": "caio", "senha": SENHA, "senha_hash": "x"},
        {"nome": "Caio", "login": "caio silva", "senha": SENHA},
    ],
    ids=["senha-curta", "campo-extra", "login-invalido"],
)
def test_post_invalido_422_sem_input(client, dados):
    response = client.post("/usuarios", json=dados)

    assert response.status_code == 422
    erros = response.json()["detail"]
    assert erros
    assert all("input" not in erro for erro in erros)
    assert dados["senha"] not in response.text


# --- GET lista ---------------------------------------------------------------


def test_get_lista_vazia(client):
    response = client.get("/usuarios")

    assert response.status_code == 200
    assert response.json() == []


def test_get_lista_ordenada_sem_diferenciar_maiusculas(client):
    # "ana" e "Ana" empatam no lower() e o login desempata; "bruno" vem depois de "Ana"
    # (na ordenação binária, maiúsculas viriam antes de qualquer minúscula).
    _criar(client, nome="bruno", login="b01")
    _criar(client, nome="Ana", login="a02")
    _criar(client, nome="ana", login="a01")

    response = client.get("/usuarios")

    assert response.status_code == 200
    corpo = response.json()
    nomes_logins = [(u["nome"], u["login"]) for u in corpo]
    assert nomes_logins == [("ana", "a01"), ("Ana", "a02"), ("bruno", "b01")]
    assert all(set(u) == CAMPOS_READ for u in corpo)


# --- CORS --------------------------------------------------------------------


@pytest.mark.parametrize("metodo", ["POST", "PUT", "DELETE"])
def test_cors_preflight_libera_metodos_de_escrita(client, metodo):
    origem = "http://localhost:5173"
    response = client.options(
        "/usuarios",
        headers={"Origin": origem, "Access-Control-Request-Method": metodo},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origem
    assert metodo in response.headers["access-control-allow-methods"]


# --- GET por id --------------------------------------------------------------


def test_get_por_id(client):
    criado = _criar(client)

    response = client.get(f"/usuarios/{criado['id']}")

    assert response.status_code == 200
    assert response.json() == criado


def test_get_por_id_404(client):
    response = client.get(f"/usuarios/{ID_INEXISTENTE}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Usuário não encontrado"}


# --- PUT ---------------------------------------------------------------------


def test_put_altera_nome_e_data_atualizacao(client, db_session):
    criado = _criar(client)
    antiga = datetime(2000, 1, 1, tzinfo=UTC)
    db_session.get(Usuario, criado["id"]).data_atualizacao = antiga
    db_session.commit()

    response = client.put(
        f"/usuarios/{criado['id']}", json={"nome": "Caio Rodrigues", "login": "caio"}
    )

    assert response.status_code == 200
    corpo = response.json()
    assert corpo["nome"] == "Caio Rodrigues"
    assert datetime.fromisoformat(corpo["data_atualizacao"]) > antiga


@pytest.mark.parametrize("extra", [{}, {"senha": ""}], ids=["senha-ausente", "senha-vazia"])
def test_put_sem_senha_mantem_hash(client, db_session, extra):
    criado = _criar(client)
    hash_antes = _hash_no_banco(db_session, criado["id"])

    response = client.put(
        f"/usuarios/{criado['id']}", json={"nome": "Novo Nome", "login": "caio", **extra}
    )

    assert response.status_code == 200
    assert _hash_no_banco(db_session, criado["id"]) == hash_antes


def test_put_com_senha_troca_hash(client, db_session):
    criado = _criar(client)
    hash_antes = _hash_no_banco(db_session, criado["id"])
    nova = "nova-senha-456"

    response = client.put(
        f"/usuarios/{criado['id']}", json={"nome": "Caio", "login": "caio", "senha": nova}
    )

    assert response.status_code == 200
    assert _hash_no_banco(db_session, criado["id"]) != hash_antes
    antiga_login = client.post("/auth/login", json={"login": "caio", "senha": SENHA})
    assert antiga_login.status_code == 401
    nova_login = client.post("/auth/login", json={"login": "caio", "senha": nova})
    assert nova_login.status_code == 200


def test_put_login_de_outro_usuario_409_banco_intacto(client, db_session):
    _criar(client, nome="Ana", login="ana")
    bruno = _criar(client, nome="Bruno", login="bruno")

    response = client.put(f"/usuarios/{bruno['id']}", json={"nome": "Bruno X", "login": "ANA"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Login já existe"}
    db_session.expire_all()
    no_banco = db_session.get(Usuario, bruno["id"])
    assert (no_banco.nome, no_banco.login) == ("Bruno", "bruno")


def test_put_mantendo_proprio_login_200(client):
    criado = _criar(client)

    response = client.put(f"/usuarios/{criado['id']}", json={"nome": "Caio", "login": " CAIO "})

    assert response.status_code == 200
    assert response.json()["login"] == "caio"


def test_put_404(client):
    response = client.put(f"/usuarios/{ID_INEXISTENTE}", json={"nome": "X", "login": "xyz"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Usuário não encontrado"}


# --- DELETE ------------------------------------------------------------------


def test_delete_204_e_depois_get_404(client):
    criado = _criar(client)

    response = client.delete(f"/usuarios/{criado['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/usuarios/{criado['id']}").status_code == 404


def test_delete_404(client):
    response = client.delete(f"/usuarios/{ID_INEXISTENTE}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Usuário não encontrado"}
