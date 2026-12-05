"""Regras de negócio de usuário.

Não conhece HTTP: levanta exceções de domínio (app.services.erros) e o router traduz.
"""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Usuario
from app.schemas import LoginRequest, UsuarioCreate, UsuarioUpdate
from app.services import seguranca
from app.services.erros import LoginJaExisteError, UsuarioNaoEncontradoError

# Usado quando o login não existe: a verificação contra ele gasta o mesmo tempo de um login real,
# para o tempo de resposta não revelar quais logins existem. Calculado uma vez, na importação.
_HASH_FICTICIO = seguranca.hash_senha("senha-ficticia-para-equalizar-tempo")


def _commit_ou_conflito(db: Session) -> None:
    """Commit; violação do UNIQUE de login vira LoginJaExisteError (o banco é quem garante)."""
    try:
        db.commit()
    except IntegrityError as erro:
        db.rollback()
        # Mensagem do SQLite: "UNIQUE constraint failed: usuario.login".
        if "UNIQUE" in str(erro.orig) and "usuario.login" in str(erro.orig):
            raise LoginJaExisteError() from erro
        raise


def criar(db: Session, dados: UsuarioCreate) -> Usuario:
    usuario = Usuario(
        nome=dados.nome,
        login=dados.login,
        senha_hash=seguranca.hash_senha(dados.senha),
    )
    db.add(usuario)
    _commit_ou_conflito(db)
    db.refresh(usuario)
    return usuario


def listar(db: Session) -> list[Usuario]:
    # lower(): ordena sem diferenciar maiúsculas. No SQLite só trata ASCII,
    # então nomes com acento continuam fora de ordem.
    consulta = select(Usuario).order_by(func.lower(Usuario.nome), Usuario.login)
    return list(db.scalars(consulta))


def obter(db: Session, usuario_id: str) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise UsuarioNaoEncontradoError(usuario_id)
    return usuario


def atualizar(db: Session, usuario_id: str, dados: UsuarioUpdate) -> Usuario:
    usuario = obter(db, usuario_id)
    usuario.nome = dados.nome
    usuario.login = dados.login
    if dados.senha is not None:  # None = mantém a senha atual
        usuario.senha_hash = seguranca.hash_senha(dados.senha)
    _commit_ou_conflito(db)
    db.refresh(usuario)
    return usuario


def excluir(db: Session, usuario_id: str) -> None:
    usuario = obter(db, usuario_id)
    db.delete(usuario)
    db.commit()


def autenticar(db: Session, credenciais: LoginRequest) -> Usuario | None:
    """Usuário se login e senha conferem; None caso contrário (sem dizer qual dos dois falhou)."""
    usuario = db.scalars(select(Usuario).where(Usuario.login == credenciais.login)).one_or_none()

    if usuario is None:
        seguranca.verificar_senha(credenciais.senha, _HASH_FICTICIO)
        return None

    if not seguranca.verificar_senha(credenciais.senha, usuario.senha_hash):
        return None

    if seguranca.precisa_rehash(usuario.senha_hash):
        usuario.senha_hash = seguranca.hash_senha(credenciais.senha)
        db.commit()
        db.refresh(usuario)

    return usuario
