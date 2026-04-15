from datetime import datetime
import pandas as pd


class RegimeIntelligence:
    """
    IGTR Regime Intelligence Engine V2.
    Multi-layer regime classification as required by institutional blueprint.
    """
    
    # 19 sinais disponiveis no universo IGTR
    ALL_SIGNALS = [
        "3BARPLAY", "BBSQ", "BOPB", "BOSCONT", "DONCH", "EENGULF", 
        "EMAPB", "EMAX", "IBREAK", "IDOUBLE", "LWBARS", "NR7", 
        "ORBreak", "ORFade", "RETEST", "RSIPB", "TLBREAK", 
        "TURTLESOUP", "VTRACK"
    ]
    
    @staticmethod
    def classify_regime(df: pd.DataFrame) -> str:
        """Classifica regime principal do ativo."""
        if df.empty or len(df) < 50:
            return "LATERAL"
            
        close = df['close'].iloc[-1]
        sma200 = df['close'].rolling(200).mean().iloc[-1] if len(df) >= 200 else close
        
        if close > sma200:
            return "BULL_TREND"
        else:
            return "BEAR_TREND"

    @staticmethod
    def classify_multi_layer(df: pd.DataFrame = None, asset: str = "", 
                              setup_id: str = "", trade_type: str = "SWING") -> dict:
        """
        Regime multi-camada (4 dimensoes):
        1. regime_ativo: tendencia do ativo individual
        2. regime_mercado: contexto geral do mercado
        3. regime_classe: por setor/classe do ativo  
        4. regime_trade: por tipo de operacao
        """
        # 1. Regime do Ativo
        if df is not None and not df.empty and len(df) >= 50:
            close = df['close'].iloc[-1]
            sma50 = df['close'].rolling(50).mean().iloc[-1] if len(df) >= 50 else close
            sma200 = df['close'].rolling(200).mean().iloc[-1] if len(df) >= 200 else close
            
            # Volatilidade (desvio padrao normalizado)
            vol_20 = df['close'].pct_change().tail(20).std() * 100 if len(df) >= 20 else 0
            
            if close > sma200 and close > sma50:
                regime_ativo = "TENDENCIA_ALTA"
            elif close < sma200 and close < sma50:
                regime_ativo = "TENDENCIA_BAIXA"
            elif vol_20 > 3.0:
                regime_ativo = "ALTA_VOLATILIDADE"
            elif vol_20 < 1.0:
                regime_ativo = "BAIXA_VOLATILIDADE"
            elif close > sma200:
                regime_ativo = "TRANSICAO_ALTA"
            else:
                regime_ativo = "LATERAL"
        else:
            regime_ativo = "SEM_DADOS"
        
        # 2. Regime de Mercado (sem dados intraday, classificacao por contexto)
        regime_mercado = "NORMAL"  # Pode ser: NORMAL, STRESS, EUFORIA, INCERTEZA
        
        # 3. Regime por Classe do Ativo
        sector_map = {
            "PETR4": "COMMODITIES", "VALE3": "COMMODITIES", "PRIO3": "COMMODITIES",
            "BRAV3": "COMMODITIES",
            "ITUB4": "FINANCEIRO", "BBAS3": "FINANCEIRO", "BBDC4": "FINANCEIRO",
            "WEGE3": "INDUSTRIAL", "VAMOS3": "INDUSTRIAL",
            "MGLU3": "CONSUMO", "RENT3": "CONSUMO",
            "CEAB3": "ENERGIA", "YDUQ3": "EDUCACAO",
            "AZUL4": "TRANSPORTE",
        }
        classe = sector_map.get(asset, "OUTROS")
        regime_classe = f"{classe}"
        
        # 4. Regime do Trade
        trade_regimes = {
            "SWING": "DIRECIONAL_MEDIO_PRAZO",
            "DAY": "INTRADAY_RAPIDO", 
            "POSITION": "DIRECIONAL_LONGO_PRAZO"
        }
        regime_trade = trade_regimes.get(trade_type, "DIRECIONAL_MEDIO_PRAZO")
        
        return {
            "regime_ativo": regime_ativo,
            "regime_mercado": regime_mercado,
            "regime_classe": regime_classe,
            "regime_trade": regime_trade,
            "resumo": f"{regime_ativo} | {regime_mercado} | {regime_classe} | {regime_trade}"
        }

    @staticmethod
    def get_setup_compatibility(setup_id: str, current_regime: str) -> bool:
        """Setups nao restringidos sao aceitos em qualquer regime."""
        restricted = {
            "PULLBACK_V8": ["BULL_TREND", "LATERAL", "TENDENCIA_ALTA", "TRANSICAO_ALTA", "SEM_DADOS"],
        }
        if setup_id in restricted:
            return current_regime in restricted[setup_id]
        return True

    @staticmethod
    def get_signals_for_setup(setup_id: str) -> list:
        """Retorna quais sinais compoem um setup."""
        # Mapeamento de setup -> sinais que o compoem
        composition = {
            "IBREAK": ["IBREAK", "NR7", "BBSQ"],
            "NR7": ["NR7", "BBSQ", "LWBARS"],
            "BBSQ": ["BBSQ", "NR7", "IBREAK"],
            "3BARPLAY": ["3BARPLAY", "LWBARS"],
            "BOPB": ["BOPB", "EMAPB", "RSIPB"],
            "BOSCONT": ["BOSCONT", "EMAX"],
            "DONCH": ["DONCH", "TURTLESOUP"],
            "EENGULF": ["EENGULF"],
            "EMAPB": ["EMAPB", "RSIPB", "BOPB"],
            "EMAX": ["EMAX", "BOSCONT"],
            "IDOUBLE": ["IDOUBLE", "RETEST"],
            "LWBARS": ["LWBARS", "3BARPLAY"],
            "ORBreak": ["ORBreak"],
            "ORFade": ["ORFade"],
            "RETEST": ["RETEST", "TLBREAK"],
            "RSIPB": ["RSIPB", "EMAPB"],
            "TLBREAK": ["TLBREAK", "RETEST"],
            "TURTLESOUP": ["TURTLESOUP", "DONCH"],
            "VTRACK": ["VTRACK"],
        }
        # Extrair base do setup_id (ex: IBREAK_V12 -> IBREAK)
        base = setup_id.split("_")[0] if "_" in setup_id else setup_id
        return composition.get(base, [base])

    @staticmethod
    def get_signals_not_used(setup_id: str) -> list:
        """Retorna sinais do universo NAO usados por este setup."""
        used = set(RegimeIntelligence.get_signals_for_setup(setup_id))
        return [s for s in RegimeIntelligence.ALL_SIGNALS if s not in used]
