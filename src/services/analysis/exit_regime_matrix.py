class ExitRegimeMatrix:
    """
    IGTR Exit Regime Matrix (B6.3).
    Define políticas de saída dinâmicas baseadas no regime atual.
    """
    
    @staticmethod
    def get_exit_params(regime: str) -> dict:
        """Retorna multiplicadores de stop e alvo baseados no regime."""
        matrix = {
            "BULL_TREND": {"target_mult": 1.5, "stop_mult": 1.0, "trailing": True},
            "BEAR_TREND": {"target_mult": 0.8, "stop_mult": 1.2, "trailing": False},
            "HIGH_VOL": {"target_mult": 2.0, "stop_mult": 1.5, "trailing": True},
            "LATERAL": {"target_mult": 0.5, "stop_mult": 0.5, "trailing": False}
        }
        return matrix.get(regime, matrix["LATERAL"])
