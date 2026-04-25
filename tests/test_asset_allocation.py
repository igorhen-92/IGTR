import pytest
from src.core.allocation_engine import AllocationEngine

def test_allocation_teto_simultaneo_brl_15k():
    """
    Testes provando a rigidez matemática contra quebra do Teto Institucional de Capital.
    O AllocationEngine não deve comprar o 3º ativo se exceder os BRL 15.000 globais, 
    mesmo que o max_assets=3 o permitisse originalmente.
    """
    engine = AllocationEngine(min_capital_per_asset=6500.0, max_assets=3, max_total_capital=15000.0)
    
    # 3 Sinais perfeitamente modelados
    # 6500 de minimum target, o lote mínimo (100) com preço 70 resulta em capital_real de ~ R$ 7.000,00
    signals = [
        {"asset": "PETR4", "allocation_status": "CANDIDATO", "entry_price": 70.0, "quality_score": 100},
        {"asset": "VALE3", "allocation_status": "CANDIDATO", "entry_price": 75.0, "quality_score": 90},
        {"asset": "ITUB4", "allocation_status": "CANDIDATO", "entry_price": 30.0, "quality_score": 80}
    ]
    
    allocated = engine.allocate_capital(signals)
    
    # PETR4 Entry 70: Lot: ceil(6500 / (70*100)) = ceil(0.92) = 1. Qty = 100. Cap_real = 7000. Consumido: 7000
    # VALE3 Entry 75: Lot: ceil(6500 / (75*100)) = ceil(0.86) = 1. Qty = 100. Cap_real = 7500. Consumido: 14500
    # ITUB4 Entry 30: Lot: ceil(6500 / (30*100)) = ceil(2.16) = 3. Qty = 300. Cap_real = 9000.
    # Total projetado com ITUB4 seria 23500 > 15000. 
    # LOGO: ITUB4 TEM QUE SER REJEITADO_GLOBAL_LIMIT e o len(allocated) deve ser igual a 2.
    
    assert len(allocated) == 2, "A alocação vazou fundos. Foram alocados ativos que excedem o teto BRL 15.000!"
    
    # Valida presença e capital consumido real
    total_consumed = sum(a.get("capital_real_utilizado", 0.0) for a in allocated)
    assert total_consumed <= 15000.0, f"Consumed {total_consumed} > 15000"
    
    # Valida que o rejeitado realmente foi marcado na property do DB
    # signals list é modificada in-place na memória
    assert signals[2]["allocation_status"] == "REJECTED_GLOBAL_LIMIT"
    assert signals[0]["allocation_status"] == "SELECIONADO"
    assert signals[1]["allocation_status"] == "SELECIONADO"

def test_allocation_deduplication():
    engine = AllocationEngine()
    signals = [
        {"asset": "PETR4", "allocation_status": "CANDIDATO", "entry_price": 70.0},
        {"asset": "PETR4", "allocation_status": "CANDIDATO", "entry_price": 71.0}
    ]
    allocated = engine.allocate_capital(signals)
    assert len(allocated) == 1
    assert signals[1]["allocation_status"] == "REJECTED_DUPLICATE_ASSET"

def test_allocation_limit_sector_60_percent():
    """
    Testes provando a Saturação Setorial.
    O limite total é 15k, o teto setorial (60%) é R$ 9.000.
    PETR4 + PRIO3 vão somar juntas > 13.000 (Oleo Gás).
    Logo, o segundo ativo OLEO_GAS deve ser vetado.
    """
    engine = AllocationEngine(min_capital_per_asset=6500.0, max_assets=3, max_total_capital=15000.0, sector_max_exposure_pct=0.60)
    
    signals = [
        {"asset": "PETR4", "allocation_status": "CANDIDATO", "entry_price": 70.0, "quality_score": 100},
        {"asset": "PRIO3", "allocation_status": "CANDIDATO", "entry_price": 15.0, "quality_score": 90},
        {"asset": "ITUB4", "allocation_status": "CANDIDATO", "entry_price": 30.0, "quality_score": 80}
    ]
    
    allocated = engine.allocate_capital(signals)
    
    # 1. PETR4 @ 70 -> Mínimo 6500 -> Lote 100 -> R$ 7.000. Consumido (OLEO_GAS): 7000. Limite Setor = 9000.
    # 2. PRIO3 @ 15 -> Mínimo 6500 -> Lote 500 -> R$ 7.500. Consumido Setor: 7000 + 7500 = 14.500 > 9.000! 
    #    Logo: PRIO3 TEM QUE SER REJECTED_SECTOR_SATURATION. O total global testado seria 14.500 < 15.000 (Passaria global).
    # 3. ITUB4 @ 30 -> Mínimo 6500 -> Lote 300 -> R$ 9.000. (FINANCEIRO). Consumido Real Atual = 7000 + 9000 = 16.000 > 15.000.
    #    Entao ITUB4 TEM QUE SER REJECTED_GLOBAL_LIMIT!
    
    assert signals[0]["allocation_status"] == "SELECIONADO"
    assert signals[1]["allocation_status"] == "REJECTED_SECTOR_SATURATION"
    assert signals[2]["allocation_status"] == "REJECTED_GLOBAL_LIMIT"
    assert len(allocated) == 1, "Excedeu as travas institucionais setoriais e globais juntas!"

def test_allocation_limit_correlation_cross():
    """
    Testes provando limite duro matemático de Correlação de Pearson (>0.8).
    Dois ativos com a mesma série histórica devem vetar o segundo ingresso.
    """
    import pandas as pd
    import numpy as np
    
    engine = AllocationEngine(min_capital_per_asset=6500.0, max_assets=3, max_total_capital=45000.0) # High limit 
    
    signals = [
        {"asset": "PETR4", "allocation_status": "CANDIDATO", "entry_price": 70.0, "quality_score": 100},
        {"asset": "VALE3", "allocation_status": "CANDIDATO", "entry_price": 75.0, "quality_score": 90}
    ]
    
    # Criar DataFrame fictício com 40 elementos altamente correlacionados (iguais)
    dates = pd.date_range("2026-01-01", periods=40)
    prices = np.linspace(10, 50, 40)
    df_petr4 = pd.DataFrame({"close": prices}, index=dates)
    df_vale3 = pd.DataFrame({"close": prices * 1.05}, index=dates) # Variação percentual identica
    
    dfs = {
        "PETR4": df_petr4,
        "VALE3": df_vale3
    }
    
    allocated = engine.allocate_capital(signals, market_data_dfs=dfs)
    
    assert signals[0]["allocation_status"] == "SELECIONADO"
    assert signals[1]["allocation_status"] == "REJECTED_CORRELATION_LIMIT"
    assert len(allocated) == 1
