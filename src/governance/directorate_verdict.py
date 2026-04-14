from datetime import datetime
import json
import os

class DirectorateVerdict:
    """
    IGTR Institutional Verdict System (B12.1).
    Fulfillment of Wave 4.1 Directorate Sign-off.
    """
    def __init__(self, log_path="src/governance/setup_approval_manifest.md"):
        self.path = log_path

    def emit_verdict(self, director: str, setup_id: str, verdict: str, rationale: str):
        """Registra o parecer formal em Markdown para auditoria."""
        entry = (
            f"\n| {datetime.now().strftime('%Y-%m-%d')} | {director} | {setup_id} | **{verdict}** | {rationale} |\n"
        )
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(entry)
        print(f"⚖️ [B12.1] Veredito emitido por {director} para {setup_id}: {verdict}")
