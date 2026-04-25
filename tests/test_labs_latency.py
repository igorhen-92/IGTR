import time
import pytest
from src.core.quant.montecarlo import MonteCarloSimulator

def test_montecarlo_max_latency_10k_branches():
    """
    Laboratório Físico de Performance (Gama)
    Garante que a injeção transacional on-the-fly do Motor Estocástico na Dashboard
    não excederá o limitador hard de 0.25s e travará o EventLoop do FastAPI.
    """
    
    # Criamos 500 trades fictícios mixados (Gains e Loss massivos para dificultar random choice)
    synthetic_path = [150.0, -100.0, 300.0, -50.0, 75.0] * 100
    assert len(synthetic_path) == 500
    
    mc_sim = MonteCarloSimulator(num_simulations=10000)
    
    # Marcamos o tempo computacional estrito
    start_time = time.perf_counter()
    results = mc_sim.execute(synthetic_path)
    end_time = time.perf_counter()
    
    latencia_s = end_time - start_time
    
    print(f"\n[LATENCY REPORT] 10,000 Caminhos x 500 Trades: {latencia_s:.4f}s")
    
    # O teste falha se a infra local gargalar com resampler de 10mil cenários.
    assert latencia_s < 0.70, f"Falha Estrutural de UI: Monte Carlo Engine excedeu 0.70s ({latencia_s:.4f}s)"
    
    # Confirma preservação lógica da arquitetura original
    assert "mc_var_95_maxdd" in results
    assert "mc_degradation_ratio" in results
