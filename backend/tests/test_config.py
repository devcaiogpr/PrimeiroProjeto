import pytest
from sqlalchemy.engine import make_url

from app.core.config import BASE_DIR, Settings


def test_sqlite_relativo_vira_absoluto_dentro_de_backend():
    settings = Settings(database_url="sqlite:///app.db")

    database = make_url(settings.database_url).database
    assert database == (BASE_DIR / "app.db").resolve().as_posix()


def test_sqlite_absoluto_fica_intacto(tmp_path):
    url = f"sqlite:///{(tmp_path / 'teste.db').as_posix()}"

    settings = Settings(database_url=url)

    assert settings.database_url == url


@pytest.mark.parametrize("url", ["sqlite:///:memory:", "sqlite://"])
def test_sqlite_em_memoria_nao_e_alterado(url):
    settings = Settings(database_url=url)

    assert settings.database_url == url
