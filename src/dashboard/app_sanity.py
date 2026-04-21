"""
Proxy de Emergência para o Render.com
Motivo: A interface Web do Render está travada configurada para inicializar 'src.dashboard.app_sanity:app'.
Como o app_sanity foi deletado em 20 de Abril, todos os deploys falham silenziosamente e mantem o frontend de fallback.
Este arquivo age como um pass-through importando o app principal para destravar o deploy imediatamente.
"""
from src.dashboard.app import app
