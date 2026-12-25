"""Application desktop GOLD AI 12,000 AGENTS (Tkinter, mode simulation)."""

import queue
import sys
import threading
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from gold_ai import __version__
from gold_ai.config import load_settings, save_settings
from gold_ai.engine import build_journal_record, run_analysis
from gold_ai.journal import Journal
from gold_ai.paths import resource_path

BG = "#0b1220"
PANEL = "#111c2e"
BORDER = "#26364f"
TEXT = "#eaf1fb"
MUTED = "#8ea5c4"
SIGNAL_COLORS = {
    "BUY": ("#123a2f", "#74e0b6"),
    "SELL": ("#3d1a24", "#ff9aa8"),
    "HOLD": ("#3a3220", "#f4d58a"),
}


class GoldAIApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"GOLD AI 12,000 AGENTS — v{__version__}")
        self.geometry("1120x760")
        self.minsize(960, 650)
        self.configure(bg=BG)
        self._apply_icon()
        self.settings = load_settings()
        self._queue = queue.Queue()
        self._style()
        self._build()
        self._refresh_status(self._idle_status())

    def _apply_icon(self):
        icon = resource_path("assets", "icon.ico")
        if icon.exists():
            try:
                self.iconbitmap(str(icon))
            except tk.TclError:
                pass

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background="#111c2e", foreground="#e5edf8",
                        fieldbackground="#111c2e", rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background="#1c2b42", foreground="#bcd0eb",
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#234c78")])
        style.configure("TProgressbar", troughcolor="#1b2940", background="#35c79a")

    def panel(self, parent, title, value, subtitle=""):
        frame = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(frame, text=title.upper(), bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(13, 3))
        val = tk.Label(frame, text=value, bg=PANEL, fg="#f3f7ff",
                       font=("Segoe UI", 22, "bold"))
        val.pack(anchor="w", padx=16)
        sub = tk.Label(frame, text=subtitle, bg=PANEL, fg=MUTED,
                       font=("Segoe UI", 8))
        sub.pack(anchor="w", padx=16, pady=(2, 13))
        return frame, val, sub

    def _build(self):
        header = tk.Frame(self, bg="#101b2d", height=88)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="GOLD AI", bg="#101b2d", fg="#ffffff",
                 font=("Segoe UI", 23, "bold")).pack(side="left", padx=(24, 10), pady=18)
        tk.Label(header, text="12,000 AGENTS  /  MULTI-AGENT MARKET LAB",
                 bg="#101b2d", fg="#8fa8c9", font=("Segoe UI", 9, "bold")).pack(side="left", pady=25)
        self.status = tk.Label(header, text="", bg="#153c36", fg="#74e0b6",
                               padx=14, pady=8, font=("Segoe UI", 9, "bold"))
        self.status.pack(side="right", padx=22, pady=22)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=20)

        cards = tk.Frame(body, bg=BG)
        cards.pack(fill="x")
        self.metric_agents = self.panel(cards, "Agents consultés", f'{int(self.settings["agent_count"]):,}', "13 équipes logiques")
        self.metric_price = self.panel(cards, "Prix XAUUSD", "—", "Dernier prix observé")
        self.metric_signal = self.panel(cards, "Consensus", "HOLD", "En attente d'analyse")
        self.metric_risk = self.panel(cards, "Risk Manager", "BLOQUÉ", "Mode simulation verrouillé")
        for i, item in enumerate((self.metric_agents, self.metric_price, self.metric_signal, self.metric_risk)):
            item[0].grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            cards.grid_columnconfigure(i, weight=1)

        toolbar = tk.Frame(body, bg=BG)
        toolbar.pack(fill="x", pady=(20, 12))
        tk.Label(toolbar, text="CENTRE D'ANALYSE", bg=BG, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.run_btn = tk.Button(toolbar, text="▶  LANCER L'ANALYSE", command=self.run_analysis,
                                 bg="#087f67", fg="white", activebackground="#0a9c7d",
                                 activeforeground="white", relief="flat", padx=18, pady=10,
                                 font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.run_btn.pack(side="right")
        self.mode_btn = tk.Button(toolbar, text=self._source_label(), command=self.toggle_source,
                                  bg="#1b2b42", fg="#c8d8ee", activebackground="#263d5b",
                                  activeforeground="white", relief="flat", padx=14, pady=10,
                                  font=("Segoe UI", 8, "bold"), cursor="hand2")
        self.mode_btn.pack(side="right", padx=10)

        content = tk.Frame(body, bg=BG)
        content.pack(fill="both", expand=True)
        left = tk.Frame(content, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(left, text="RÉSULTATS DES ÉQUIPES", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=13)
        self.tree = ttk.Treeview(left, columns=("team", "count", "signal", "confidence"),
                                 show="headings", height=12)
        for col, label, width in (("team", "Équipe", 210), ("count", "Agents", 90),
                                  ("signal", "Orientation", 120), ("confidence", "Confiance moy.", 130)):
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor="center" if col != "team" else "w")
        for direction, (_, fg) in SIGNAL_COLORS.items():
            self.tree.tag_configure(direction, foreground=fg)
        self.tree.pack(fill="both", expand=True, padx=12, pady=(0, 14))

        right = tk.Frame(content, bg=PANEL, width=300,
                         highlightbackground=BORDER, highlightthickness=1)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        tk.Label(right, text="DÉCISION & CONTRÔLES", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=13)
        self.decision = tk.Label(right, text="HOLD", bg="#3a3220", fg="#f4d58a",
                                 font=("Segoe UI", 24, "bold"), padx=18, pady=12)
        self.decision.pack(fill="x", padx=14)
        self.detail = tk.Label(right, text="Lance une analyse pour afficher le consensus.",
                               bg=PANEL, fg="#9fb2cc", justify="left", wraplength=255,
                               font=("Segoe UI", 9))
        self.detail.pack(anchor="w", padx=15, pady=14)
        self._separator(right)
        self._control_line(right, "Stop Loss monétaire", "Non connecté")
        self._control_line(right, "Trailing stop", "Non connecté")
        self._control_line(right, "Limite journalière", f'{self.settings["max_daily_loss_pct"]:.1f} %')
        self._control_line(right, "Spread maximal", f'{self.settings["max_spread_points"]:.0f} points')
        self._control_line(right, "Ordres réels", "DÉSACTIVÉS")
        self._separator(right)
        tk.Label(right, text="JOURNAL", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=15, pady=(5, 6))
        self.log = tk.Text(right, height=7, bg="#0b1422", fg="#9db4d2",
                           insertbackground="white", relief="flat", wrap="word",
                           font=("Consolas", 8), padx=9, pady=8)
        self.log.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.log.insert("end", f"GOLD AI v{__version__} initialisé.\nAucun ordre réel ne sera envoyé.\n")
        self.log.configure(state="disabled")

        footer = tk.Label(body,
            text=f"v{__version__} • RESEARCH BUILD • Les signaux sont expérimentaux • Trading réel désactivé • Vérifier en compte démo",
            bg=BG, fg="#637994", font=("Segoe UI", 8))
        footer.pack(anchor="w", pady=(12, 0))

    def _separator(self, parent):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=14, pady=8)

    def _control_line(self, parent, label, value):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", padx=15, pady=5)
        tk.Label(row, text=label, bg=PANEL, fg="#91a7c5",
                 font=("Segoe UI", 8)).pack(side="left")
        tk.Label(row, text=value, bg=PANEL, fg="#e5edf8",
                 font=("Segoe UI", 8, "bold")).pack(side="right")

    def _source_label(self):
        if self.settings.get("data_source") == "mt5":
            return "SOURCE : MT5 LECTURE"
        return "SOURCE : SIMULATION"

    def _idle_status(self):
        if self.settings.get("data_source") == "mt5":
            return "SOURCE MT5 — LECTURE SEULE"
        return "PRÊT — MODE SIMULATION"

    def _refresh_status(self, text):
        self.status.config(text=text)

    def _append_log(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", f"{datetime.now():%H:%M:%S} {text}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def toggle_source(self):
        current = self.settings.get("data_source", "simulation")
        new = "mt5" if current == "simulation" else "simulation"
        if new == "mt5":
            messagebox.showinfo(
                "Connexion MT5",
                "Le mode MT5 lit uniquement les bougies et le spread.\n"
                "Il ne passe aucun ordre.\n"
                "Ouvre MetaTrader 5 avant de continuer.",
            )
        self.settings["data_source"] = new
        try:
            save_settings(self.settings)
        except OSError as exc:
            self._append_log(f"Réglages non sauvegardés : {exc}")
        self.mode_btn.config(text=self._source_label())
        self._refresh_status(self._idle_status())
        self._append_log(f"Source de données : {'MT5 (lecture seule)' if new == 'mt5' else 'simulation'}")

    def run_analysis(self):
        self.run_btn.config(state="disabled", text="ANALYSE EN COURS…")
        self._refresh_status("ANALYSE EN COURS")
        threading.Thread(target=self._analysis_worker, args=(dict(self.settings),), daemon=True).start()
        self.after(50, self._poll_results)

    def _analysis_worker(self, settings):
        try:
            result = run_analysis(settings)
            Journal().write(build_journal_record(result, settings))
            self._queue.put(("ok", result))
        except Exception as exc:
            self._queue.put(("error", str(exc)))

    def _poll_results(self):
        try:
            kind, payload = self._queue.get_nowait()
        except queue.Empty:
            self.after(80, self._poll_results)
            return
        if kind == "ok":
            self._show_results(payload)
        else:
            self._show_error(payload)

    def _show_results(self, result):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for team in result.teams:
            self.tree.insert("", "end", tags=(team.direction,),
                             values=(team.team, f"{team.count:,}", team.direction, f"{team.confidence:.1%}"))

        market, consensus, risk = result.market, result.consensus, result.risk
        signal_bg, signal_fg = SIGNAL_COLORS[consensus.direction]
        self.metric_price[1].config(text=f"{market.price:.2f}")
        self.metric_price[2].config(text=f"Spread : {market.spread_points:.1f} points")
        self.metric_signal[1].config(text=consensus.direction, fg=signal_fg)
        self.metric_signal[2].config(text=f"Accord pondéré : {consensus.agreement:.1%}")
        self.metric_risk[1].config(text="AUTORISÉ" if risk.approved else "BLOQUÉ",
                                   fg="#74e0b6" if risk.approved else "#ff9aa8")
        if self.settings.get("simulation_only", True):
            self.metric_risk[2].config(text="Mode simulation — ordres réels désactivés")
        else:
            self.metric_risk[2].config(text=risk.reason)
        self.metric_agents[1].config(text=f"{consensus.participation:,}")

        self.decision.config(text=consensus.direction, bg=signal_bg, fg=signal_fg)
        self.detail.config(text=(
            f"Agents consultés : {consensus.participation:,}\n"
            f"Score BUY : {consensus.buy_score:.1%}\n"
            f"Score SELL : {consensus.sell_score:.1%}\n"
            f"Score HOLD : {consensus.hold_score:.1%}\n"
            f"Confiance moyenne du camp : {consensus.confidence:.1%}\n\n"
            f"Risk Manager : {risk.reason}\n"
            f"Risque théorique : {risk.max_risk_amount:.2f}"
        ))
        self._append_log(f"{market.symbol} {market.price:.2f} | {consensus.direction} | accord {consensus.agreement:.1%}")
        self._refresh_status("ANALYSE TERMINÉE")
        self.run_btn.config(state="normal", text="▶  RELANCER L'ANALYSE")

    def _show_error(self, error):
        self._append_log("ERREUR : " + error)
        self._refresh_status("ERREUR — VOIR JOURNAL")
        self.run_btn.config(state="normal", text="▶  RELANCER L'ANALYSE")
        messagebox.showerror("GOLD AI — Erreur", error)


def _self_test() -> int:
    """Vérification headless utilisée par la CI après packaging de l'EXE."""
    settings = load_settings()
    settings["data_source"] = "simulation"
    result = run_analysis(settings)
    expected = int(settings["agent_count"])
    return 0 if result.consensus.participation == expected and result.teams else 1


def main():
    if "--self-test" in sys.argv[1:]:
        raise SystemExit(_self_test())
    app = GoldAIApp()
    app.mainloop()


if __name__ == "__main__":
    main()
