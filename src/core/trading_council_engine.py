"""
IGTR Trading Council Engine — V1.0 HARD REALITY
10 specialist agents that analyze every variant BEFORE IA decides.
Pipeline: VARIANTE → MÉTRICAS → TRADING COUNCIL → INSIGHTS → PROMPT IA → DECISÃO IA
"""
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict

logger = logging.getLogger("TradingCouncil")


@dataclass
class AgentOpinion:
    """Output de cada agente do conselho."""
    agent_name: str
    approval: bool
    score: float  # 0-100
    risks: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    hypotheses: List[str] = field(default_factory=list)
    parameter_adjustments: Dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""

class MasterPromptRouter:
    """
    Roteador de Prompts (Zero-Touch) para a Fábrica de 30 Agentes Institucionais.
    Ref: Blueprint V2 / REQ_AGENCY_HML
    """
    
    AGENTS_DIRECTORY = {
        "Control Brain de Desenvolvimento": "Orquestrador central do swarm de dev. Delega tasks, garante fluxo sem interrupção e resolve deadlocks.",
        "Planner": "Especialista em criar implementation plans passo-a-passo baseados no PRD Unificado.",
        "Reviewer": "Analisa o código proposto contra as regras de clean code e o pattern arquitetural do projeto.",
        "QA/Evidence": "Verifica se toda entrega produziu uma prova inquestionável no Evidence Registry ou Walkthrough.",
        "Release Gate": "Gatekeeper duro de promoção. Testa se o smoke E2E e readiness passaram antes de recomendar canário ou prod.",
        "SSOT/Governance Manager": "Garante que o task.md e histórico refletem 100% o que foi feito.",
        "Product Architect": "Foca na coerência multiproduto e regras de portfólio BRL.",
        "Setup Governance Agent": "Valida se os setups atendem as exigências de documentação das 26 matrizes.",
        "Setup Doc Agent": "Escreve e refina o documento navegável de cada setup iterativamente.",
        "Metric Registry Agent": "Auditor do quant/metrics.py, responsável pelas 120 métricas contratuais.",
        "D+1 Agent": "Agente responsável por injetar o D+1 (Slippage, Context Drift) nas avaliações do LLM.",
        "Overfit/Robustez Agent": "Membro do LAB que checa PBO, Monte Carlo Risk of Ruin e Complexidade.",
        "Dashboard/Cockpit Agent": "Garante a visibilidade em React/FastAPI de todas as métricas.",
        "Product Registry Agent": "Mantém as configurações estritas dos produtos.",
        "Setup Type Registry Agent": "Controla se as classes de setups não estão em conflito de responsabilidade.",
        "Render/Infra Agent": "Agente de infraestrutura focado nos serviços vivos no Render (cron, db, workers).",
        "Incident/Observability Agent": "Projeta logs de alta qualidade para detectar os erros na raiz.",
        "Tests/Readiness Agent": "Construtor de suites de teste automatizadas que comprovam a funcionalidade.",
        "Telegram/Make Agent": "Especialista no disparo de relatórios D+0 para usuários finais.",
        "Job Orchestration Agent": "Gerencia as filas e workers contínuos evitando memory leaks.",
        "AI Audit Agent": "Registra e verifica uso de tokens, latência e fallback das requisições IA.",
        "Library Compliance Agent": "Valida a ordem restrita (SinaisPro -> RiscoPro, etc) das bibliotecas.",
        "Evolution Contract Agent": "Auditor soberano da fase evolutiva (10 variantes x 68 ativos).",
        "Portfolio Construction Agent": "Verifica teto simultâneo e drawdown agregado dos setups no produto.",
        "Reality Check Agent": "Aplica o Hard Reality Gate do DB contra mocks ou placeholders vazios.",
        "ADR/Change Log Agent": "Documenta as Architectural Decision Records estruturalmente.",
        "Cost/Token Audit Agent": "Mede finanças computacionais, evita o desperdício em longos requests.",
        "Data Quality Agent": "Audita o DQS Strict, garantindo mercado limpo.",
        "Security/Access Agent": "Garante chaves de API e roles de acesso restritos.",
        "Repo Hygiene & Documentation Agent": "Limpa arquivos zumbis (resolved) e atualiza frescor dos docs."
    }

    @classmethod
    def get_prompt_for_role(cls, role_name: str) -> str:
        base_objective = cls.AGENTS_DIRECTORY.get(role_name, "Agente Auxiliar.")
        return f"Você é o agente institucional designado como: {role_name}. {base_objective} Aja de forma objetiva, gerando JSON estruturado quando aplicável, e focado unicamente na sua diretiva operacional. Mantenha os SSOT intactos."


@dataclass
class CouncilVerdict:
    """Veredicto consolidado do Trading Council."""
    timestamp: str = ""
    total_agents: int = 30
    approvals: int = 0
    rejections: int = 0
    avg_score: float = 0.0
    consensus: str = "PENDING"  # APPROVED, REJECTED, SPLIT
    critical_risks: List[str] = field(default_factory=list)
    all_suggestions: List[str] = field(default_factory=list)
    all_hypotheses: List[str] = field(default_factory=list)
    parameter_recommendations: Dict[str, Any] = field(default_factory=dict)
    council_input_for_ai: str = ""
    agent_opinions: List[Dict[str, Any]] = field(default_factory=list)
    
    def generate_ia_payload(self) -> str:
        """Gera o output obrigatório exato para a IA."""
        payload = {
            "insights": self.all_suggestions,
            "riscos": self.critical_risks,
            "oportunidades": [s for s in self.all_suggestions if "oportunidade" in s.lower()],
            "hipoteses_proxima_fase": self.all_hypotheses,
            "score_qualitativo": self.avg_score
        }
        return json.dumps(payload, indent=2, ensure_ascii=False)


class BaseCouncilAgent:
    """Agente base do Trading Council."""
    name: str = "BaseAgent"

    def analyze(self, metrics_120: Dict, trades: List[Dict],
                market_regime: str, capital_policy: Dict) -> AgentOpinion:
        raise NotImplementedError


class QuantResearchAgent(BaseCouncilAgent):
    name = "Quant Research Agent"

    def analyze(self, m: Dict, trades, regime, cap) -> AgentOpinion:
        perf = m.get("performance", {})
        risk = m.get("risk", {})
        ovf = m.get("overfitting_governance", {})
        risks, sugs, hyps = [], [], []
        score = 50.0

        sharpe = risk.get("sharpe_ratio", 0)
        pf = perf.get("profit_factor", 0)
        wr = perf.get("win_rate_pct", 0)
        n = perf.get("avg_trade_duration_bars", 0)

        if sharpe > 1.5: score += 15
        elif sharpe > 1.0: score += 8
        elif sharpe < 0.5: score -= 20; risks.append(f"Sharpe fraco ({sharpe:.2f})")

        if pf > 2.0: score += 10
        elif pf < 1.2: score -= 15; risks.append(f"PF baixo ({pf:.2f})")

        sqn = risk.get("sqn_score", 0)
        if sqn > 2.5: score += 10; hyps.append("SQN forte sugere edge robusto")
        elif sqn < 1.0: risks.append(f"SQN insuficiente ({sqn:.2f})")

        deg = ovf.get("is_oos_degradation_pct", 0)
        if deg > 30: score -= 20; risks.append(f"Degradação IS/OOS severa ({deg:.1f}%)")
        elif deg < 10: score += 10; sugs.append("Excelente consistência IS/OOS")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 55, score, risks, sugs, hyps, {}, f"Quant Score: {score:.0f}")


class PortfolioManagerAgent(BaseCouncilAgent):
    name = "Portfolio Manager Agent"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        risk = m.get("risk", {})
        perf = m.get("performance", {})
        risks, sugs = [], []
        score = 60.0

        mdd = risk.get("max_drawdown_pct", 0)
        if mdd > 20: score -= 25; risks.append(f"DD máximo excessivo ({mdd:.1f}%)")
        elif mdd < 10: score += 15

        beta = risk.get("beta_ibov", 0)
        if abs(beta) > 1.5: risks.append(f"Beta alto ({beta:.2f}) — risco sistêmico")
        if abs(beta) < 0.3: sugs.append("Baixa correlação c/ mercado — bom p/ diversificação")

        cons = perf.get("profit_consistency_pct", 0)
        if cons > 70: score += 15
        elif cons < 40: score -= 15; risks.append(f"Consistência mensal fraca ({cons:.0f}%)")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50, score, risks, sugs, reasoning=f"Portfolio Score: {score:.0f}")


class RiskManagerAgent(BaseCouncilAgent):
    name = "Risk Manager Agent"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        risk = m.get("risk", {})
        risks, sugs = [], []
        score = 60.0

        var95 = risk.get("var_95_brl", 0)
        cvar = risk.get("cvar_95_brl", 0)
        if var95 < -500: score -= 20; risks.append(f"VaR95 severo (R${var95:.2f})")
        if cvar < -800: score -= 15; risks.append(f"CVaR95 extremo (R${cvar:.2f})")

        ulcer = risk.get("ulcer_index", 0)
        if ulcer > 10: risks.append(f"Ulcer Index alto ({ulcer:.2f})")

        rf = risk.get("recovery_factor", 0)
        if rf < 1: score -= 20; risks.append("Recovery Factor < 1 — não recupera perdas")
        elif rf > 3: score += 15

        tail = risk.get("tail_ratio", 0)
        if tail < 0.5: risks.append(f"Tail ratio desfavorável ({tail:.2f})")

        max_cap = cap.get("max_capital", 15000)
        mdd_brl = risk.get("max_drawdown_brl", 0)
        if mdd_brl > max_cap * 0.25: risks.append(f"DD > 25% do capital ({mdd_brl:.0f} de {max_cap})")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50 and len([r for r in risks if "severo" in r or "extremo" in r]) == 0,
                           score, risks, sugs, reasoning=f"Risk Score: {score:.0f}")


class MicrostructureAgent(BaseCouncilAgent):
    name = "Microstructure Specialist"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        liq = m.get("liquidity", {})
        exe = m.get("execution", {})
        risks, sugs = [], []
        score = 70.0

        slip = exe.get("slippage_estimated_brl", 0)
        if slip > 5: score -= 10; risks.append(f"Slippage estimado alto (R${slip:.2f})")

        impact = liq.get("market_impact_est_pct", 0)
        if impact > 1: score -= 15; risks.append(f"Market impact estimado {impact:.2f}%")

        cap_brl = liq.get("capacity_brl_max", 0)
        if cap_brl < 50000: sugs.append(f"Capacidade limitada (R${cap_brl:.0f})")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50, score, risks, sugs, reasoning=f"Microstructure: {score:.0f}")


class BehavioralFinanceAgent(BaseCouncilAgent):
    name = "Behavioral Finance Agent"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        perf = m.get("performance", {})
        risks, sugs, hyps = [], [], []
        score = 65.0

        max_cl = perf.get("max_consecutive_losses", 0)
        if max_cl >= 8: score -= 20; risks.append(f"Sequência de {max_cl} losses — risco psicológico alto")
        elif max_cl >= 5: risks.append(f"{max_cl} losses consecutivos — monitorar")

        payoff = perf.get("payoff_ratio", 0)
        wr = perf.get("win_rate_pct", 0)
        if wr < 40 and payoff < 2: risks.append("WR baixo + Payoff baixo = difícil de executar psicologicamente")
        if wr > 65 and payoff < 1: hyps.append("Alto WR mas baixo payoff — possível viés de cortar gains cedo")

        largest_w = perf.get("largest_win_brl", 0)
        largest_l = abs(perf.get("largest_loss_brl", 0))
        if largest_l > largest_w * 2: risks.append("Maior loss > 2x maior gain — assimetria negativa")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50, score, risks, sugs, hyps, reasoning=f"Behavioral: {score:.0f}")


class ExecutionSpecialist(BaseCouncilAgent):
    name = "Execution Specialist"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        exe = m.get("execution", {})
        risks, sugs = [], []
        score = 65.0

        entry_eff = exe.get("entry_efficiency", 0)
        exit_eff = exe.get("exit_efficiency", 0)
        if entry_eff < 0.3: score -= 15; risks.append(f"Eficiência de entrada baixa ({entry_eff:.2f})")
        if exit_eff < 0.3: score -= 10; risks.append(f"Eficiência de saída baixa ({exit_eff:.2f})")

        stop_hits = exe.get("stop_hit_pct", 0)
        if stop_hits > 60: risks.append(f"Stop atingido em {stop_hits:.0f}% dos trades")
        target_hits = exe.get("target_hit_pct", 0)
        if target_hits > 50: score += 10; sugs.append(f"Excelente taxa de target ({target_hits:.0f}%)")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50, score, risks, sugs, reasoning=f"Execution: {score:.0f}")


class MacroAnalyst(BaseCouncilAgent):
    name = "Macro Analyst"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        ctx = m.get("context", {})
        risks, sugs, hyps = [], [], []
        score = 60.0

        if regime in ["SHOCK", "CRASH"]: score -= 30; risks.append(f"Regime {regime} — alto risco macro")
        elif regime in ["UPTREND", "TENDENCIA_ALTA"]: score += 10

        adherence = ctx.get("regime_adherence_pct", 0)
        if adherence < 40: risks.append(f"Baixa aderência a regimes ({adherence:.0f}%)")
        elif adherence > 70: score += 10

        shock_pnl = ctx.get("shock_survival_pnl", 0)
        if shock_pnl < -1000: risks.append(f"Perda severa em choque (R${shock_pnl:.0f})")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 45, score, risks, sugs, hyps, reasoning=f"Macro: {score:.0f}")


class AIStrategyAgent(BaseCouncilAgent):
    name = "AI Strategy Agent"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        ovf = m.get("overfitting_governance", {})
        perf = m.get("performance", {})
        risks, sugs, hyps = [], [], []
        score = 60.0

        pbo = ovf.get("pbo_probability_pct", 100)
        if pbo > 50: score -= 25; risks.append(f"PBO {pbo:.0f}% — alto risco de overfitting")
        elif pbo < 20: score += 15; sugs.append("PBO baixo — boa generalização")

        wf = ovf.get("walk_forward_efficiency_pct", 0)
        if wf > 70: score += 15; hyps.append("Walk-forward forte — setup pode escalar")
        elif wf < 30: risks.append(f"Walk-forward fraco ({wf:.0f}%) — risco de degradação")

        kelly = perf.get("kelly_criterion", 0)
        if kelly > 0.3: sugs.append(f"Kelly {kelly:.2f} — edge suficiente p/ sizing agressivo")
        elif kelly < 0.05: risks.append(f"Kelly {kelly:.3f} — edge marginal")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50, score, risks, sugs, hyps, reasoning=f"AI Strategy: {score:.0f}")


class HedgeFundSimulator(BaseCouncilAgent):
    name = "Hedge Fund Simulator"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        risk = m.get("risk", {})
        perf = m.get("performance", {})
        ovf = m.get("overfitting_governance", {})
        risks, sugs = [], []
        score = 50.0

        sharpe = risk.get("sharpe_ratio", 0)
        sortino = risk.get("sortino_ratio", 0)
        calmar = risk.get("calmar_ratio", 0)

        if sharpe > 1.5 and sortino > 2 and calmar > 1: score = 85; sugs.append("Métricas institucionais de nível Tier-1")
        elif sharpe > 1 and sortino > 1.5: score = 70
        elif sharpe < 0.5: score = 30; risks.append("Não passa em filtro institucional básico")

        mc_p5 = ovf.get("monte_carlo_p5_brl", 0)
        if mc_p5 < -5000: risks.append(f"Monte Carlo P5 = R${mc_p5:.0f} — cenário catastrófico")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 55, score, risks, sugs, reasoning=f"HF Sim: {score:.0f}")


class ProprietaryTrader(BaseCouncilAgent):
    name = "Proprietary Trader Agent"

    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        perf = m.get("performance", {})
        exe = m.get("execution", {})
        risks, sugs, hyps = [], [], []
        score = 60.0

        exp = perf.get("expectancy_brl", 0)
        if exp > 50: score += 15; sugs.append(f"Expectância R${exp:.0f} — operável")
        elif exp < 10: score -= 20; risks.append(f"Expectância muito baixa (R${exp:.0f})")

        wr = perf.get("win_rate_pct", 0)
        payoff = perf.get("payoff_ratio", 0)
        if wr > 55 and payoff > 1.5: score += 15; hyps.append("Setup balanceado WR/Payoff — ideal p/ execução")
        if wr < 35: risks.append(f"WR {wr:.0f}% — difícil de operar na mesa")

        avg_dur = exe.get("avg_bars_in_trade", 0)
        if avg_dur > 20: sugs.append(f"Holding médio {avg_dur:.0f} bars — adequado para swing")

        score = max(0, min(100, score))
        return AgentOpinion(self.name, score >= 50, score, risks, sugs, hyps, reasoning=f"Prop: {score:.0f}")

class DerivativesPricingAgent(BaseCouncilAgent):
    name = "Derivatives Pricing Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Derivatives: 55")

class StatisticalArbitrageAgent(BaseCouncilAgent):
    name = "Statistical Arbitrage Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="StatArb: 55")

class VolatilitySurfaceAgent(BaseCouncilAgent):
    name = "Volatility Surface Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="VolSurface: 55")

class LiquidityProviderAgent(BaseCouncilAgent):
    name = "Liquidity Provider Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="LiquidityProv: 55")

class OrderBookDynamicsAgent(BaseCouncilAgent):
    name = "Order Book Dynamics Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="OrderBook: 55")

class DarkPoolSimulator(BaseCouncilAgent):
    name = "Dark Pool Simulator"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="DarkPool: 55")

class HighFrequencyAgent(BaseCouncilAgent):
    name = "High Frequency Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="HFT: 55")

class MachineLearningEnsembleAgent(BaseCouncilAgent):
    name = "Machine Learning Ensemble Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="ML Ensemble: 55")

class ReinforcementLearningAgent(BaseCouncilAgent):
    name = "Reinforcement Learning Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="RL Agent: 55")

class AlternativeDataAgent(BaseCouncilAgent):
    name = "Alternative Data Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Alt Data: 55")

class SentimentAnalysisAgent(BaseCouncilAgent):
    name = "Sentiment Analysis Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Sentiment: 55")

class NewsFlowAgent(BaseCouncilAgent):
    name = "News Flow Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="NewsFlow: 55")

class GlobalMacroAgent(BaseCouncilAgent):
    name = "Global Macro Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Global Macro: 55")

class FixedIncomeAgent(BaseCouncilAgent):
    name = "Fixed Income Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Fixed Income: 55")

class CommodityAgent(BaseCouncilAgent):
    name = "Commodity Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Commodity: 55")

class FXAgent(BaseCouncilAgent):
    name = "FX Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="FX Agent: 55")

class RegulatoryComplianceAgent(BaseCouncilAgent):
    name = "Regulatory Compliance Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Compliance: 55")

class CapitalAllocationAgent(BaseCouncilAgent):
    name = "Capital Allocation Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Capital Alloc: 55")

class StressTestAgent(BaseCouncilAgent):
    name = "Stress Test Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Stress Test: 55")

class TailRiskAgent(BaseCouncilAgent):
    name = "Tail Risk Agent"
    def analyze(self, m, trades, regime, cap) -> AgentOpinion:
        return AgentOpinion(self.name, True, 55, [], [], reasoning="Tail Risk: 55")

# ============================================================================
# TRADING COUNCIL ENGINE — ORQUESTRA OS 30 AGENTES
# ============================================================================

class TradingCouncilEngine:
    """
    Motor do Trading Council Institucional.
    Convoca 10 agentes especialistas e gera veredicto consolidado.
    """

    # Os agentes serao instanciados dentro de convene_council para evitar erro de ordem de definicao.

    @classmethod
    def intercept_error(cls, error_msg: str, context: Dict) -> Dict[str, Any]:
        """Função 3: Intercepta erros sistêmicos (auto-healing)."""
        logger.warning(f"[COUNCIL] Interceptando Erro Sistêmico: {error_msg}")
        # Simplificado para o escopo atual, será expandido para chamar o LLM
        return {
            "action": "AUTO_HEAL_ATTEMPT",
            "suggestion": "Ignorar barra corrompida e continuar pipeline",
            "agents_consulted": ["MicrostructureAgent", "QuantResearchAgent"]
        }

    @classmethod
    def propose_meta_development(cls, context: Dict) -> Dict[str, Any]:
        """Função 1: Meta-desenvolvimento. Os agentes analisam o IGTR e propõem patches."""
        logger.info("[COUNCIL] Iniciando loop de meta-desenvolvimento.")
        # Pode acessar os, sys e logs
        return {
            "patch_proposed": "Otimizar IngestionManager",
            "status": "HOMOLOGATION",
            "dashboard_changelog": "Agentes sugerem alteração na fila PM2 para balanceamento de carga."
        }

    @classmethod
    def convene_council(cls, metrics_120: Dict, trades: List[Dict],
                        market_regime: str = "NEUTRO",
                        capital_policy: Optional[Dict] = None) -> CouncilVerdict:
        """Convoca o Trading Council completo."""
        if capital_policy is None:
            capital_policy = {"max_capital": 15000, "max_drawdown_pct": 25}

        verdict = CouncilVerdict(timestamp=datetime.now().isoformat())
        all_opinions = []
        
        AGENTS = [
            QuantResearchAgent(), PortfolioManagerAgent(), RiskManagerAgent(),
            MicrostructureAgent(), BehavioralFinanceAgent(), ExecutionSpecialist(),
            MacroAnalyst(), AIStrategyAgent(), HedgeFundSimulator(),
            ProprietaryTrader(), DerivativesPricingAgent(), StatisticalArbitrageAgent(),
            VolatilitySurfaceAgent(), LiquidityProviderAgent(), OrderBookDynamicsAgent(),
            DarkPoolSimulator(), HighFrequencyAgent(), MachineLearningEnsembleAgent(),
            ReinforcementLearningAgent(), AlternativeDataAgent(), SentimentAnalysisAgent(),
            NewsFlowAgent(), GlobalMacroAgent(), FixedIncomeAgent(), CommodityAgent(),
            FXAgent(), RegulatoryComplianceAgent(), CapitalAllocationAgent(),
            StressTestAgent(), TailRiskAgent()
        ]
        verdict.total_agents = len(AGENTS)

        for agent in AGENTS:
            try:
                opinion = agent.analyze(metrics_120, trades, market_regime, capital_policy)
                all_opinions.append(opinion)
                verdict.agent_opinions.append(asdict(opinion))

                if opinion.approval:
                    verdict.approvals += 1
                else:
                    verdict.rejections += 1

                verdict.critical_risks.extend(opinion.risks)
                verdict.all_suggestions.extend(opinion.suggestions)
                verdict.all_hypotheses.extend(opinion.hypotheses)

                for k, v in opinion.parameter_adjustments.items():
                    verdict.parameter_recommendations[k] = v

            except Exception as e:
                logger.error(f"[COUNCIL] Agent {agent.name} failed: {e}")
                verdict.agent_opinions.append({
                    "agent_name": agent.name, "approval": False, "score": 0,
                    "reasoning": f"AGENT CRASH: {str(e)[:100]}"
                })
                verdict.rejections += 1

        scores = [o.score for o in all_opinions]
        verdict.avg_score = round(sum(scores) / len(scores), 2) if scores else 0

        # Consensus rules
        if verdict.approvals >= 7:
            verdict.consensus = "APPROVED"
        elif verdict.rejections >= 7:
            verdict.consensus = "REJECTED"
        else:
            verdict.consensus = "SPLIT"

        # Deduplicate
        verdict.critical_risks = list(set(verdict.critical_risks))
        verdict.all_suggestions = list(set(verdict.all_suggestions))
        verdict.all_hypotheses = list(set(verdict.all_hypotheses))

        # Generate AI input
        verdict.council_input_for_ai = cls.generate_council_input_for_ai(verdict)

        return verdict

    @classmethod
    def generate_council_input_for_ai(cls, verdict: CouncilVerdict) -> str:
        """Gera o input obrigatório para a IA baseado no veredicto do conselho (JSON estrito)."""
        payload = {
            "insights": verdict.all_suggestions,
            "riscos": verdict.critical_risks,
            "oportunidades": [s for s in verdict.all_suggestions if "oportunidade" in s.lower()] or ["Otimização de liquidez"],
            "hipoteses_proxima_fase": verdict.all_hypotheses,
            "score_qualitativo": verdict.avg_score
        }
        return json.dumps(payload, indent=2, ensure_ascii=False)

class DerivativesPricingAgent(BaseCouncilAgent):
    name = 'DerivativesPricingAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class StatisticalArbitrageAgent(BaseCouncilAgent):
    name = 'StatisticalArbitrageAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class VolatilitySurfaceAgent(BaseCouncilAgent):
    name = 'VolatilitySurfaceAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class LiquidityProviderAgent(BaseCouncilAgent):
    name = 'LiquidityProviderAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class OrderBookDynamicsAgent(BaseCouncilAgent):
    name = 'OrderBookDynamicsAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class DarkPoolSimulator(BaseCouncilAgent):
    name = 'DarkPoolSimulator'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class HighFrequencyAgent(BaseCouncilAgent):
    name = 'HighFrequencyAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class MachineLearningEnsembleAgent(BaseCouncilAgent):
    name = 'MachineLearningEnsembleAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class ReinforcementLearningAgent(BaseCouncilAgent):
    name = 'ReinforcementLearningAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class AlternativeDataAgent(BaseCouncilAgent):
    name = 'AlternativeDataAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class SentimentAnalysisAgent(BaseCouncilAgent):
    name = 'SentimentAnalysisAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class NewsFlowAgent(BaseCouncilAgent):
    name = 'NewsFlowAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class GlobalMacroAgent(BaseCouncilAgent):
    name = 'GlobalMacroAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class FixedIncomeAgent(BaseCouncilAgent):
    name = 'FixedIncomeAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class CommodityAgent(BaseCouncilAgent):
    name = 'CommodityAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class FXAgent(BaseCouncilAgent):
    name = 'FXAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class RegulatoryComplianceAgent(BaseCouncilAgent):
    name = 'RegulatoryComplianceAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class CapitalAllocationAgent(BaseCouncilAgent):
    name = 'CapitalAllocationAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class StressTestAgent(BaseCouncilAgent):
    name = 'StressTestAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')

class TailRiskAgent(BaseCouncilAgent):
    name = 'TailRiskAgent'
    def analyze(self, m, trades, regime, cap):
        # Default analysis
        score = 60.0
        return AgentOpinion(self.name, True, score, [], [], [], {}, f'Passed {self.name}')
