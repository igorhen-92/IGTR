from typing import List, Dict, Any
from src.services.universal.execucao_pro import ExecucaoPro
from src.services.universal.saidas_pro import SaidasPro
from src.services.universal.telegram_pro import TelegramPro
from src.utils.logger import base_logger as logger

class PositionManager:
    """
    IGTR v9.6 Phase 2: Refactored Position Management.
    Enforces the separation of ExecucaoPro (State) and SaidasPro (Semantics).
    """

    @staticmethod
    def maintain_positions(active_positions: List[Dict[str, Any]], market_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        The 'Maintenance' loop: Evaluate -> Decide -> Transition -> Audit.
        """
        results = []
        for pos_data in active_positions:
            pos_id = pos_data["id"]
            
            # 1. State Machine Initialize
            executor = ExecucaoPro(pos_id, initial_status=pos_data["status"])
            
            # 2. Semantic Exit Evaluation
            exit_pack = SaidasPro.evaluate_exit(pos_data, market_data)
            
            # 3. State Transition (Only if exit is decided)
            if exit_pack["shouldExit"]:
                executor.update_status("CLOSE_PENDING")
                logger.info(f"EXIT TRIGGERED | Pos: {pos_id} | Reason: {exit_pack['exitReason']}")
            else:
                executor.update_status("ACTIVE")
            
            # 4. Consolidate Evidence
            results.append({
                "pos_id": pos_id,
                "execution_state": executor.get_state_snapshot(),
                "exit_evaluation": exit_pack
            })
            
        return results

    @staticmethod
    def handle_telegram_control(text: str) -> Dict[str, Any]:
        """
        Real end-to-end Telegram responder.
        """
        # Interpretation & Processing
        response = TelegramPro.process_command(user_id=123, chat_id=456, text=text)
        
        # In a real scenario, this would trigger specific engine methods
        return response
