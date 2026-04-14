from datetime import datetime

class DPlus1ReviewEngine:
    """
    IGTR D+1 Institutional Review Engine (B7.2).
    Analisa os resultados reais vs expectativas para governança.
    """
    
    @staticmethod
    def generate_review(decision_id: str, results: list) -> dict:
        """Gera parecer de aderência e robustez pós-mercado."""
        if not results:
            return {"status": "INFO", "message": "No results to review for this cycle."}
            
        success_rate = sum(1 for r in results if r.get('success')) / len(results)
        
        return {
            "decision_id": decision_id,
            "timestamp": datetime.now().isoformat(),
            "institutional_adherence": round(success_rate, 2),
            "verdict": "HIGH_ADHERENCE" if success_rate > 0.7 else "REVIEW_REQUIRED"
        }
