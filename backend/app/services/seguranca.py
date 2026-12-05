"""Hash e verificação de senha (Argon2id via pwdlib, parâmetros padrão da biblioteca).

Este módulo nunca loga nem faz repr de senha ou de hash.
"""

from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError

_hasher = PasswordHash.recommended()


def hash_senha(senha: str) -> str:
    return _hasher.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    """True se a senha confere com o hash; False se não confere ou se o hash for inválido."""
    try:
        return _hasher.verify(senha, senha_hash)
    except (UnknownHashError, HashVerificationError):
        return False


def precisa_rehash(senha_hash: str) -> bool:
    """True se o hash foi gerado com parâmetros diferentes dos atuais e deve ser refeito."""
    return _hasher.current_hasher.check_needs_rehash(senha_hash)
