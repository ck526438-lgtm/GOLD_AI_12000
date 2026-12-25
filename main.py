"""CLI GOLD AI 12,000 AGENTS — analyse unique en simulation ou lecture MT5."""

import argparse
import sys

from gold_ai import __version__
from gold_ai.config import load_settings, normalize_settings
from gold_ai.engine import build_journal_record, run_analysis
from gold_ai.journal import Journal


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="gold-ai",
        description="GOLD AI 12,000 AGENTS — analyse multi-agents XAUUSD (simulation uniquement).",
    )
    parser.add_argument("--source", choices=("simulation", "mt5"), help="Source de données (écrase les réglages).")
    parser.add_argument("--agents", type=int, help="Nombre d'agents logiques à consulter.")
    parser.add_argument("--version", action="version", version=f"GOLD AI 12,000 AGENTS {__version__}")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    settings = load_settings()
    if args.source:
        settings["data_source"] = args.source
    if args.agents is not None:
        settings["agent_count"] = args.agents
    settings = normalize_settings(settings)

    try:
        result = run_analysis(settings)
    except Exception as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    market, consensus, risk = result.market, result.consensus, result.risk
    print()
    print("=== GOLD AI 12,000 AGENTS ===")
    print(f"Marché : {market.symbol} | {market.timeframe} | Prix : {market.price:.2f}")
    print(f"Spread : {market.spread_points:.1f} points")
    print(f"Agents consultés : {consensus.participation:,}")
    print(f"Consensus : {consensus.direction}")
    print(f"Confiance moyenne du camp : {consensus.confidence:.1%}")
    print(f"Accord pondéré : {consensus.agreement:.1%}")
    print(f"Scores BUY/SELL/HOLD : {consensus.buy_score:.1%} / {consensus.sell_score:.1%} / {consensus.hold_score:.1%}")
    print(f"Risk Manager : {'AUTORISÉ' if risk.approved else 'BLOQUÉ'} — {risk.reason}")
    print(f"Risque théorique maximal : {risk.max_risk_amount:.2f} (devise du compte)")
    print()
    print("NOTE : prototype de recherche, aucun ordre n'est envoyé.")

    journal_path = Journal().write(build_journal_record(result, settings))
    print(f"Journal : {journal_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
