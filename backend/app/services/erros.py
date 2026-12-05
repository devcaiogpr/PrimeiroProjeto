"""Exceções de domínio. Os services levantam estas; os routers traduzem para HTTP."""


class LoginJaExisteError(Exception):
    """Já existe outro usuário com o mesmo login (normalizado)."""


class UsuarioNaoEncontradoError(Exception):
    """Nenhum usuário com o id informado."""
