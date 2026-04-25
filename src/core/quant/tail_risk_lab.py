import logging
import pandas as pd
import numpy as np

class TailRiskCopulaLab:
    """
    Risco de Cauda por Cópulas (Tail Dependency).
    Evita o viés da correlação de Pearson de "sumir" justamente durante Crashes (Black Swans).
    Neste laboratório, medimos a correlação de ordem (Rank) apenas nas amostras 
    onde ambos ou pelo menos um cruzam a extremidade inferior da distribuição (Left Tail).
    """
    def __init__(self):
        self.logger = logging.getLogger("TailRiskLab")
        self.max_tail_correlation = 0.65
        self.tail_threshold_pct = 0.025 # piores 2.5% do histórico 

    def calculate_left_tail_dependency(self, returns_a: pd.Series, returns_b: pd.Series) -> float:
        """
        Calcula empíricamente a dependência da cauda esquerda.
        Para evitar bibliotecas externas extremas de cópulas paramétricas no container,
        utilizamos um Estimador de Cópula Empírico na base estritamente do P(U < u | V < u).
        Se a amostra for suficiente, aproxima via correlação de Spearman na subamostra.
        """
        try:
            from scipy.stats import spearmanr
        except ImportError:
            self.logger.error("Scipy não encontrado. Retornando pior cenário por fail-safe.")
            return 1.0

        # Alinhando dados temporais
        df = pd.concat([returns_a, returns_b], axis=1).dropna()
        if df.empty or len(df) < 50:
             return 0.0 # Sem dado suficiente, pula
            
        df.columns = ['A', 'B']

        # Definindo o Threshold estocástico X%
        threshold_a = df['A'].quantile(self.tail_threshold_pct)
        threshold_b = df['B'].quantile(self.tail_threshold_pct)

        # Selecionando o conjunto "Black Swan" Onde a coisa fica feia
        # A condicional de cópulas de perda sincronizada avalia quando ao menos um derreteu ou os 2 derreteram 
        tail_events = df[(df['A'] <= threshold_a) | (df['B'] <= threshold_b)]

        if len(tail_events) < 5:
            # Não houve interseção relevante de left-tail para se avaliar
            return 0.0

        # Aplica a dependência ordinal de Spearman (Copula não paramétrica linear na amostra restrita)
        corr, _ = spearmanr(tail_events['A'], tail_events['B'])
        
        return float(corr) if pd.notna(corr) else 0.0

    def evaluate_pair(self, returns_a: pd.Series, returns_b: pd.Series, active_ticker: str, incoming_ticker: str) -> dict:
        """
        Pipeline principal das Cópulas consumido por AllocationEngine.
        """
        tail_corr = self.calculate_left_tail_dependency(returns_a, returns_b)
        
        if tail_corr > self.max_tail_correlation:
            msg = f"Risco de Cauda Crítico ({tail_corr:.2f}) > {self.max_tail_correlation}. Em stress, o {incoming_ticker} cairá junto ao {active_ticker}."
            self.logger.warning(msg)
            return {"status": "REJECTED_TAIL_CORRELATION", "reason": msg, "value": tail_corr}

        return {"status": "SAFE", "reason": "Tail Dependency under limits.", "value": tail_corr}
