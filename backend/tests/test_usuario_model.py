import uuid
from datetime import UTC, datetime

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, StatementError

from app.models import Usuario


def _usuario(**overrides) -> Usuario:
    dados = {"nome": "Caio", "login": "caio", "senha_hash": "hash-fake"}
    dados.update(overrides)
    return Usuario(**dados)


def test_criacao_gera_id_uuid4_e_data_atualizacao_utc(db_session):
    usuario = _usuario()
    db_session.add(usuario)
    db_session.commit()

    assert len(usuario.id) == 36
    assert uuid.UUID(usuario.id).version == 4
    assert usuario.data_atualizacao is not None
    assert usuario.data_atualizacao.tzinfo == UTC


def test_data_atualizacao_lida_do_banco_volta_em_utc(db_session):
    db_session.add(_usuario())
    db_session.commit()
    db_session.expire_all()  # força nova leitura do banco

    lido = db_session.scalars(select(Usuario).where(Usuario.login == "caio")).one()

    assert lido.data_atualizacao.tzinfo == UTC


def test_login_duplicado_levanta_integrity_error(db_session):
    db_session.add(_usuario())
    db_session.commit()

    db_session.add(_usuario(nome="Outro"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


@pytest.mark.parametrize("campo", ["nome", "login", "senha_hash"])
def test_campo_obrigatorio_nulo_levanta_integrity_error(db_session, campo):
    db_session.add(_usuario(**{campo: None}))

    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_data_atualizacao_muda_ao_alterar(db_session):
    antiga = datetime(2000, 1, 1, tzinfo=UTC)
    usuario = _usuario(data_atualizacao=antiga)
    db_session.add(usuario)
    db_session.commit()
    db_session.refresh(usuario)
    assert usuario.data_atualizacao == antiga

    usuario.nome = "Caio Rodrigues"
    db_session.commit()
    db_session.refresh(usuario)

    assert usuario.data_atualizacao > antiga
    assert usuario.data_atualizacao.tzinfo == UTC


def test_datetime_sem_fuso_e_rejeitado(db_session):
    db_session.add(_usuario(data_atualizacao=datetime(2000, 1, 1)))

    with pytest.raises(StatementError) as erro:
        db_session.commit()
    assert isinstance(erro.value.orig, ValueError)
    db_session.rollback()
