import numpy as np
import pandas as pd

class DiversityService:
    """
    Serviço de Governança Genética para evitar clones estatísticos no IGTR.
    Filtra mutações com correlação de retorno > 75%.
    """
    
    @staticmethod
    def is_clone(new_equity_curve: list, existing_curves: list, threshold: float = 0.75) -> bool:
        """
        Verifica se a nova curva de equity é muito similar às existentes.
        """
        if not existing_curves:
            return False
            
        new_series = pd.Series(new_equity_curve)
        
        for curve in existing_curves:
            existing_series = pd.Series(curve)
            # Garante que tenham o mesmo tamanho para correlação
            min_len = min(len(new_series), len(existing_series))
            if min_len < 10: continue # Ignora se tiver poucos dados
            
            correlation = new_series[:min_len].corr(existing_series[:min_len])
            if correlation > threshold:
                return True
                
        return False
