import pytest

from app.models import Usuario
from app.services import seguranca

SENHA = "senha-secreta-123"
CREDENCIAIS_INVALIDAS = {"detail": "Login ou senha inválidos"}


@pytest.fixture
def usuario(client) -> dict:
    response = client.post("/usuarios", json={"nome": "Caio", "login": "caio", "senha": SENHA})
    assert response.status_code == 201
    return response.json()


@pytest.mark.parametrize("login", ["caio", "  CAIO "])
def test_login_ok(client, usuario, login):
    response = client.post("/auth/login", json={"login": login, "senha": SENHA})

    assert response.status_code == 200
    assert response.json() == usuario  # UsuarioRead: sem senha nem hash


def test_401_identico_para_senha_errada_login_inexistente_e_malformado(client, usuario):
    tentativas = [
        {"login": "caio", "senha": "senha-errada-999"},
        {"login": "ninguem", "senha": SENHA},
        {"login": "joã o!!", "senha": SENHA},
    ]

    respostas = [client.post("/auth/login", json=t) for t in tentativas]

    assert [r.status_code for r in respostas] == [401, 401, 401]
    assert all(r.json() == CREDENCIAIS_INVALIDAS for r in respostas)


def test_rehash_apos_login_valido(client, db_session, usuario, monkeypatch):
    hash_antes = db_session.get(Usuario, usuario["id"]).senha_hash
    monkeypatch.setattr(seguranca, "precisa_rehash", lambda senha_hash: True)

    response = client.post("/auth/login", json={"login": "caio", "senha": SENHA})

    assert response.status_code == 200
    db_session.expire_all()
    hash_depois = db_session.get(Usuario, usuario["id"]).senha_hash
    assert hash_depois != hash_antes
    assert seguranca.verificar_senha(SENHA, hash_depois) is True


def test_login_inexistente_ainda_verifica_senha(client, monkeypatch):
    chamadas = []
    original = seguranca.verificar_senha

    def espiao(senha, senha_hash):
        chamadas.append(senha_hash)
        return original(senha, senha_hash)

    monkeypatch.setattr(seguranca, "verificar_senha", espiao)

    response = client.post("/auth/login", json={"login": "ninguem", "senha": SENHA})

    assert response.status_code == 401
    assert len(chamadas) == 1
