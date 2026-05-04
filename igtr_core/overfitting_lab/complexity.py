from igtr_core.schemas import SetupPolicy
import math

def calculate_degrees_of_freedom(setup: SetupPolicy) -> int:
    """
    Calculates the complexity penalty of the setup.
    Higher degrees of freedom = higher overfitting risk.
    """
    dof = 0
    
    # Each allowed signal adds to DOF
    dof += len(setup.allowed_signals)
    
    # Active filters add to DOF
    active_filters = sum(1 for w in setup.filter_weights.values() if w > 0)
    dof += active_filters
    
    return dof

def calculate_dsr(sharpe_ratio: float, total_trades: int, dof: int) -> float:
    """
    Deflated Sharpe Ratio (Proxy).
    Penalizes Sharpe Ratio based on the number of trials/parameters (DOF).
    """
    if total_trades < 30:
        return 0.0 # Statistically insignificant
        
    # Simple heuristic penalty for DOF
    # The more parameters, the higher the discount
    penalty_factor = math.log1p(dof) * 0.1
    
    dsr = sharpe_ratio * (1.0 - penalty_factor)
    return max(0.0, dsr)
