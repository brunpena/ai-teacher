from app.modules.auth.models import Usuario


def credenciais_validas(usuario: Usuario | None, senha_confere: bool) -> bool:
    """Conta inexistente, senha errada e conta desativada dão o mesmo resultado (UC-02)."""
    return usuario is not None and senha_confere and usuario.ativo


def pode_entrar_sem_escola(usuario: Usuario) -> bool:
    """Só o superadmin entra sem escola (painel global em admin.aivo.app)."""
    return usuario.is_superadmin


def pode_excluir_a_propria_conta(usuario: Usuario) -> bool:
    """RNF-05. O superadmin não se exclui pela rota comum: a plataforma ficaria sem dono."""
    return not usuario.is_superadmin

