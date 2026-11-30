# Backtest SMA Crossover (Python)

Prototype de backtesting en Python pour tester une stratégie de croisement de moyennes mobiles simples (**SMA rapide / SMA lente**) sur des données de marché historiques récupérées via `yfinance`.

## Ce que fait le script

- Télécharge l'historique d'un actif (par défaut `ETH-USD` sur 5 ans en bougies journalières `1d`).
- Calcule deux moyennes mobiles simples (`SMA 20` et `SMA 50`) avec `pandas`.
- Génère un signal binaire (`1` = exposé à l'actif, `0` = hors marché / cash).
- Simule le rendement cumulé avec un décalage d'un jour (`shift(1)`) pour éviter le biais d'anticipation, puis le compare au *Buy & Hold*.
- Affiche un graphique `matplotlib` superposant le prix, les moyennes mobiles et les zones où le signal est actif.

## Installation

```bash
pip install yfinance pandas matplotlib
