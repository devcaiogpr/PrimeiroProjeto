import pytest

from app.services.seguranca import hash_senha, precisa_rehash, verificar_senha

SENHA = "senha-de-teste-123"


@pytest.fixture(scope="module")
def hash_valido() -> str:
    return hash_senha(SENHA)


def test_hash_e_argon2id_e_cabe_na_coluna(hash_valido):
    assert hash_valido.startswith("$argon2id$")
    assert len(hash_valido) <= 255


def test_dois_hashes_da_mesma_senha_sao_diferentes(hash_valido):
    assert hash_senha(SENHA) != hash_valido


def test_verificar_senha_correta(hash_valido):
    assert verificar_senha(SENHA, hash_valido) is True


def test_verificar_senha_errada(hash_valido):
    assert verificar_senha("outra-senha-123", hash_valido) is False


@pytest.mark.parametrize(
    "hash_invalido",
    [
        "lixo",
        "",
        "$argon2id$v=19$quebrado",
        "$argon2id$v=19$m=65536,t=3,p=4$AAAA$BBBB",
    ],
)
def test_hash_malformado_retorna_false(hash_invalido):
    assert verificar_senha(SENHA, hash_invalido) is False


def test_hash_recem_criado_nao_precisa_rehash(hash_valido):
    assert precisa_rehash(hash_valido) is False
