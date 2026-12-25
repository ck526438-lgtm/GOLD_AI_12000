"""Risk Manager indépendant : aucune décision n'est autorisée en simulation."""

from .models import Consensus, RiskDecision, RiskState


class RiskManager:
    def __init__(self, settings):
        self.s = settings

    def evaluate(self, consensus: Consensus, state: RiskState) -> RiskDecision:
        risk_amount = max(0.0, state.balance * self.s["max_risk_per_trade_pct"] / 100)

        if self.s.get("simulation_only", True):
            return RiskDecision(False, "Mode simulation : aucune transaction réelle autorisée.", risk_amount)
        if consensus.direction == "HOLD":
            return RiskDecision(False, "Consensus HOLD.", risk_amount)
        if state.spread_points > self.s["max_spread_points"]:
            return RiskDecision(False, "Spread supérieur à la limite.", risk_amount)
        if state.daily_loss_pct >= self.s["max_daily_loss_pct"]:
            return RiskDecision(False, "Limite de perte journalière atteinte.", 0.0)
        if state.drawdown_pct >= self.s["max_drawdown_pct"]:
            return RiskDecision(False, "Drawdown maximal atteint.", 0.0)
        if state.open_positions >= self.s["max_open_positions"]:
            return RiskDecision(False, "Nombre maximal de positions atteint.", 0.0)
        return RiskDecision(True, "Autorisation théorique en mode test contrôlé.", risk_amount)
