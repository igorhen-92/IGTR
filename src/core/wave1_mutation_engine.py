import json
from src.models.wave1 import SetupParameterBound, SetupSearchPolicy, SetupExperiment, SetupVersion
from src.core.state_machine import SetupState

class Wave1MutationEngine:
    """
    Motor Central de Search Governance. Impede que a IA faça brute force cego ou alucine parâmetros.
    """
    
    @staticmethod
    def _validate_bounds(session, instance_id: str, proposed_delta: dict) -> bool:
        """
        Valida fisicamente se a proposta de mutação respeita os bounds definidos para a instância.
        """
        bounds = session.query(SetupParameterBound).filter_by(instance_id=instance_id, is_active=True).all()
        bounds_map = {b.parameter_name: b for b in bounds}
        
        for key, value in proposed_delta.items():
            if key not in bounds_map:
                print(f"[!] MUTATION REJECTED: Parameter '{key}' is not allowed to mutate.")
                return False
                
            bound = bounds_map[key]
            if value < bound.min_value or value > bound.max_value:
                print(f"[!] MUTATION REJECTED: '{key}' value {value} out of bounds [{bound.min_value}, {bound.max_value}].")
                return False
                
            # Verifica step_size (simplificado)
            import math
            rem = abs(value - bound.min_value) % bound.step_size
            # Tolera precisão de float
            if rem > 0.0001 and (bound.step_size - rem) > 0.0001:
                print(f"[!] MUTATION REJECTED: '{key}' value {value} violates step size {bound.step_size}.")
                return False
                
        return True

    @staticmethod
    def propose_and_lock_mutation(session, parent_version: SetupVersion, policy: SetupSearchPolicy, ai_rationale: str, proposed_delta: dict) -> SetupExperiment:
        """
        Consome a hipótese da IA, valida Bounds, consome Budget, e cria o Experimento.
        Agora inclui Duplicate Collapse (P9) para evitar brute force no mesmo Search Space.
        """
        import hashlib
        import json
        
        # 1. Budget Control (Atomic Lock)
        from src.core.wave1_queue import Wave1QueueManager
        has_budget = Wave1QueueManager.consume_budget_safely(session, parent_version.version_id, policy)
        if not has_budget:
            raise RuntimeError(f"[SEARCH GOVERNANCE] Mutation Budget Exhausted ({policy.mutation_budget}). Stopping exploration.")
            
        # 2. Duplicate Collapse Check (P9)
        sorted_delta = json.dumps(proposed_delta, sort_keys=True)
        param_hash = hashlib.sha256(f"{parent_version.instance_id}_{sorted_delta}".encode()).hexdigest()
        
        duplicate_check = session.query(SetupExperiment).filter_by(parameter_hash=param_hash).first()
        if duplicate_check:
            # Gasta budget mesmo se a AI repetir
            exp_fail = SetupExperiment(
                parent_version_id=parent_version.version_id,
                policy_id=policy.policy_id,
                hypothesis_rationale="[DUPLICATED_MUTATION] " + ai_rationale,
                parameter_delta=proposed_delta,
                parameter_hash=param_hash,
                result_status="REJECTED"
            )
            session.add(exp_fail)
            raise ValueError(f"[DUPLICATE COLLAPSE] A IA propos uma mutacao redundante. Hash: {param_hash}")

        # 3. Hard Limits Validation
        is_valid = Wave1MutationEngine._validate_bounds(session, parent_version.instance_id, proposed_delta)
        
        if not is_valid:
            # Gasta budget mesmo se a AI errar, para impedir brute force loop
            exp_fail = SetupExperiment(
                parent_version_id=parent_version.version_id,
                policy_id=policy.policy_id,
                hypothesis_rationale="[REJECTED_BY_BOUNDS] " + ai_rationale,
                parameter_delta=proposed_delta,
                parameter_hash=param_hash,
                result_status="REJECTED"
            )
            session.add(exp_fail)
            raise ValueError("[SEARCH GOVERNANCE] AI proposed invalid parameters. Mutation blocked and budget consumed.")
            
        # 4. Create Valid Experiment
        exp = SetupExperiment(
            parent_version_id=parent_version.version_id,
            policy_id=policy.policy_id,
            hypothesis_rationale=ai_rationale,
            parameter_delta=proposed_delta,
            parameter_hash=param_hash,
            result_status="RUNNING"
        )
        session.add(exp)
        session.flush()
        
        return exp
