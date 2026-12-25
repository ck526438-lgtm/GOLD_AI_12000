# GOLD AI 12,000 AGENTS

[![CI / Build Windows EXE](https://github.com/ck526438-lgtm/GOLD_AI_12000/actions/workflows/build-windows.yml/badge.svg)](https://github.com/ck526438-lgtm/GOLD_AI_12000/actions/workflows/build-windows.yml)
[![Dernière release](https://img.shields.io/github/v/release/ck526438-lgtm/GOLD_AI_12000)](https://github.com/ck526438-lgtm/GOLD_AI_12000/releases/latest)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](https://www.python.org/)

Laboratoire de recherche multi-agents pour l'analyse de l'or (**XAUUSD**).
12 000 agents logiques répartis en 13 équipes confrontent leurs lectures du marché ;
un moteur de consensus pondéré en tire une orientation **BUY / SELL / HOLD**, puis un
**Risk Manager indépendant** évalue si le contexte autoriserait une opération.

> **Sécurité par défaut — mode simulation uniquement.** Aucun ordre réel n'est envoyé.
> Le projet ne contient aucun module d'exécution d'ordres. Les signaux sont expérimentaux
> et ne constituent pas un conseil financier.

---

## Télécharger l'application Windows

1. Ouvrir la page [Releases](https://github.com/ck526438-lgtm/GOLD_AI_12000/releases/latest).
2. Télécharger `GOLD_AI_12000-Windows.zip` et l'extraire dans un dossier.
3. Lancer `GOLD_AI_12000.exe` (garder tout le dossier ensemble).

L'archive est compilée automatiquement par GitHub Actions (tests, PyInstaller, self-test,
compression) à chaque nouvelle version. Le dossier complet est nécessaire : il s'agit d'un
build `--onedir`, plus fiable et plus rapide au démarrage qu'un exécutable unique.

---

## Fonctionnalités

- **12 000 agents logiques / 13 équipes** exécutés par lots en quelques millisecondes.
- **Consensus pondéré** par la confiance, avec seuil d'accord (55 %) et participation minimale (100 agents).
- **Risk Manager indépendant** : risque par trade, perte journalière, drawdown, spread maximal, nombre de positions.
- **Application desktop Windows** (Tkinter) : tableau de bord sombre, résultats par équipe, décision, journal local.
- **CLI** pour les analyses ponctuelles et l'automatisation.
- **Source MT5 en lecture seule** (facultative) : lit les bougies et le spread, ne passe aucun ordre.
- **Zéro dépendance d'exécution** : bibliothèque standard Python uniquement (fichiers ~5× plus léger que pandas/numpy).
- **Journal JSONL** horodaté de chaque décision.
- **CI/CD complet** : tests Linux + Windows, build EXE, self-test de l'exécutable, Release automatique.

---

## Démarrage rapide (depuis les sources)

Prérequis : Python 3.11 ou 3.12.

```powershell
git clone https://github.com/ck526438-lgtm/GOLD_AI_12000.git
cd GOLD_AI_12000
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements-dev.txt

# Application desktop
python desktop_app.py

# Ou analyse en console
python main.py
```

Aucune dépendance n'est nécessaire pour exécuter l'application : `requirements-dev.txt`
n'ajoute que `pytest` et `pyinstaller` pour les tests et la compilation.

### CLI

```powershell
python main.py                        # simulation XAUUSD M1, 12 000 agents
python main.py --agents 5000          # nombre d'agents personnalisé
python main.py --source mt5           # lecture MetaTrader 5 (lecture seule)
python main.py --version
```

### Lire les données de MT5 (facultatif)

1. Ouvrir MetaTrader 5 sur le même PC et se connecter au compte.
2. `pip install MetaTrader5` (non nécessaire pour la simulation).
3. Utiliser `--source mt5` ou le bouton `SOURCE` dans l'application desktop.
4. Le symbole et l'unité de temps se règlent dans `config/settings.json` (`symbol`, `timeframe`).

Ce mode lit uniquement les bougies et le spread. Il ne passe aucun ordre et ne modifie rien dans MT5.

---

## Comment fonctionne l'analyse

```
Données de marché ──► AgentPool ──► ConsensusEngine ──► RiskManager ──► Journal JSONL
(simulation ou MT5)   12 000 agents   BUY / SELL / HOLD   autorisation    logs/decisions.jsonl
                       / 13 équipes     pondéré            théorique
```

Chaque équipe produit un signal déterministe à partir des mêmes features de marché
(EMA 9/21, momentum, RSI 14, volatilité, spread). Les agents d'une même équipe partagent
ce signal ; les 12 000 profils sont donc des **agents logiques**, pas 12 000 modèles IA
indépendants.

| Équipe | Rôle dans le MVP |
|---|---|
| `TECHNICAL`, `INDICATORS`, `MULTI_TIMEFRAME` | Tendance EMA 9/21 avec filtre RSI 14 (retournement si RSI > 72 ou < 28) |
| `PRICE_ACTION`, `SCALPING`, `SMC` | Momentum court terme (proxy pédagogique) |
| `STATISTICS` | Concordance momentum × tendance |
| `VOLATILITY`, `ANOMALY` | HOLD de vigilance si volatilité > 0,15 % ou spread > 35 points |
| `NEWS_GUARD`, `RISK_ANALYSIS` | HOLD — calendrier et risque macro non intégrés |
| `MACHINE_LEARNING` | HOLD — modèle non entraîné dans le MVP |
| `POSITION_MONITOR` | HOLD — aucune position réelle surveillée |

Le **Risk Manager** est volontairement indépendant du consensus :

- en mode simulation (`simulation_only: true`), il bloque systématiquement toute transaction ;
- sinon, il refuse HOLD, spread excessif, perte journalière, drawdown et nombre de positions
  au-delà des limites configurées ;
- il ne calcule que le risque théorique maximal (`solde × max_risk_per_trade_pct`).

---

## Configuration

Valeurs par défaut embarquées dans [`config/settings.json`](config/settings.json).
Les modifications faites dans l'application sont enregistrées dans
`%APPDATA%\GOLD_AI_12000\settings.json` (dossier inscriptible, compatible installation
en lecture seule). Chaque valeur est validée et bornée au chargement.

| Clé | Défaut | Description |
|---|---|---|
| `symbol` | `XAUUSD` | Symbole analysé |
| `timeframe` | `M1` | Unité de temps MT5 (`M1`, `M5`, `M15`, `H1`…) |
| `agent_count` | `12000` | Nombre d'agents logiques consultés (1 à 100 000) |
| `data_source` | `simulation` | `simulation` ou `mt5` (lecture seule) |
| `max_spread_points` | `40` | Spread maximal toléré par le Risk Manager |
| `max_risk_per_trade_pct` | `0.5` | Risque théorique maximal par trade (% du solde) |
| `max_daily_loss_pct` | `2.0` | Perte journalière maximale (%) |
| `max_drawdown_pct` | `5.0` | Drawdown maximal (%) |
| `max_open_positions` | `2` | Nombre maximal de positions simultanées |
| `starting_balance` | `1000.0` | Solde de référence pour les calculs de risque |
| `simulation_only` | `true` | Verrou de sécurité : ordres réels désactivés |

### Données utilisateur

| Élément | Emplacement par défaut |
|---|---|
| Réglages utilisateur | `%APPDATA%\GOLD_AI_12000\settings.json` |
| Journal des décisions | `%APPDATA%\GOLD_AI_12000\logs\decisions.jsonl` |
| Surcharge du dossier | variable d'environnement `GOLD_AI_DATA_DIR` |

---

## Tests et qualité

```powershell
pip install -r requirements-dev.txt
python -m pytest
```

La suite couvre le marché simulé, les 13 équipes et la déterminisme des agents, le consensus
(pondération, seuils, tie), les six règles du Risk Manager, la configuration (fusion,
assainissement, persistance), le journal JSONL et le pipeline complet. La CI exécute les
tests sous Linux et Windows avant chaque build.

---

## Construire l'EXE Windows

### En local

Double-cliquer sur `build_windows.bat` : le script crée l'environnement, installe les
dépendances de build, lance les tests, génère l'icône, compile puis produit :

```
dist\GOLD_AI_12000\GOLD_AI_12000.exe
```

Ou manuellement :

```powershell
pip install -r requirements-dev.txt
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/make_icon.ps1
pyinstaller --noconfirm --clean GOLD_AI_12000.spec
dist\GOLD_AI_12000\GOLD_AI_12000.exe --self-test
```

La configuration PyInstaller est centralisée dans [`GOLD_AI_12000.spec`](GOLD_AI_12000.spec)
(données embarquées, icône, informations de version Windows). Distribuer le dossier complet
ou son ZIP, pas le seul fichier EXE.

### Automatique sur GitHub Actions

Le workflow [`.github/workflows/build-windows.yml`](.github/workflows/build-windows.yml) :

1. exécute les tests (Ubuntu puis Windows) ;
2. génère l'icône et compile l'application avec PyInstaller ;
3. lance un **self-test headless** de l'exécutable (`GOLD_AI_12000.exe --self-test`) ;
4. publie l'artefact `GOLD-AI-12000-Windows` (ZIP) ;
5. crée une **Release GitHub** `v<version>` avec le ZIP joint si elle n'existe pas encore.

Déclencheurs : push sur `main`, pull request, tag `v*`, ou lancement manuel depuis l'onglet
**Actions**. Pour publier une nouvelle version : incrémenter `__version__` dans
[`gold_ai/__init__.py`](gold_ai/__init__.py) et pousser sur `main` — la release est créée
automatiquement.

---

## Structure du projet

```
GOLD_AI_12000/
├── .github/workflows/build-windows.yml   # CI : tests, build EXE, Release
├── assets/                               # icône générée au build (non versionnée)
├── config/settings.json                  # réglages par défaut
├── gold_ai/
│   ├── __init__.py                       # version de l'application
│   ├── agents.py                         # 13 équipes, 12 000 agents logiques
│   ├── config.py                         # chargement / validation / sauvegarde
│   ├── consensus.py                      # consensus pondéré BUY / SELL / HOLD
│   ├── engine.py                         # pipeline d'analyse partagé
│   ├── journal.py                        # journal JSONL
│   ├── market.py                         # simulation et lecture MT5
│   ├── models.py                         # dataclasses (Candle, Consensus, Risk…)
│   ├── paths.py                          # chemins ressources / données utilisateur
│   └── risk.py                           # Risk Manager indépendant
├── scripts/make_icon.ps1                 # génération de assets/icon.ico
├── tests/                                # suite pytest (29 tests)
├── desktop_app.py                        # application desktop Tkinter
├── main.py                               # CLI
├── GOLD_AI_12000.spec                    # configuration PyInstaller
├── version_info.txt                      # métadonnées de version Windows
├── build_windows.bat                     # build local en un clic
├── requirements.txt                      # aucune dépendance d'exécution
├── requirements-dev.txt                  # pytest + pyinstaller
├── pyproject.toml                        # métadonnées projet et configuration pytest
└── LICENSE                               # licence MIT
```

---

## Limites et avertissements

Cette version est un **prototype de recherche**, pas un robot de trading :

- les 12 000 agents sont des profils logiques déterministes, pas 12 000 modèles IA indépendants ;
- aucune promesse de rentabilité ; les signaux ne sont pas validés statistiquement ;
- aucun backtest tick par tick, frais, slippage ou rejet d'ordre n'est modélisé ;
- pas de connexion réelle, pas d'exécuteur d'ordres, pas de kill switch ;
- les équipes `NEWS_GUARD`, `MACHINE_LEARNING` et `POSITION_MONITOR` sont volontairement neutres.

Ne jamais désactiver le Risk Manager pour autoriser une transaction. Avant tout usage réel :
backtests hors échantillon, coûts réels, limites calibrées au courtier, validation démo
prolongée, puis exécuteur MQL5 séparé avec kill switch et contrôle des doublons.

### Feuille de route

- backtests tick par tick et tests hors échantillon ;
- commissions, spread variable, slippage et rejets d'ordres ;
- modèles ML entraînés et intégration calendrier économique ;
- calibration des limites de risque au compte et au courtier ;
- exécuteur MQL5 séparé, kill switch et contrôle des doublons.

---

## Licence

[MIT](LICENSE) — projet fourni à des fins éducatives et de recherche.
