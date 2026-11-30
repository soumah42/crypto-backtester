import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf


def nettoyer_colonnes(df):
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df


def charger_donnees(ticker, periode, intervalle):
    df = yf.download(ticker, period=periode, interval=intervalle, progress=False)
    df = nettoyer_colonnes(df)
    df = df.dropna(subset=["Close"]).copy()
    return df


def calculer_signaux(df, fenetre_rapide, fenetre_lente):
    df["sma_rapide"] = df["Close"].rolling(window=fenetre_rapide).mean()
    df["sma_lente"] = df["Close"].rolling(window=fenetre_lente).mean()
    df = df.dropna().copy()
    df["signal"] = 0
    df.loc[df["sma_rapide"] > df["sma_lente"], "signal"] = 1
    return df


def simuler_backtest(df):
    df["rendement_marche"] = df["Close"].pct_change().fillna(0.0)
    signal_execute = df["signal"].shift(1).fillna(0)
    df["rendement_algo"] = df["rendement_marche"] * signal_execute
    df["capital_marche"] = (1.0 + df["rendement_marche"]).cumprod()
    df["capital_algo"] = (1.0 + df["rendement_algo"]).cumprod()
    perf_marche_pct = (df["capital_marche"].iloc[-1] - 1.0) * 100.0
    perf_algo_pct = (df["capital_algo"].iloc[-1] - 1.0) * 100.0
    return df, perf_marche_pct, perf_algo_pct


def afficher_graphique(df, ticker, fenetre_rapide, fenetre_lente):
    dates = df.index
    prix = df["Close"].to_numpy().flatten()
    rapide = df["sma_rapide"].to_numpy().flatten()
    lente = df["sma_lente"].to_numpy().flatten()
    en_position = (df["signal"] == 1).to_numpy().flatten()

    plt.figure(figsize=(13, 6))
    plt.plot(dates, prix, label=f"Prix de clôture ({ticker})", color="gray", alpha=0.6)
    plt.plot(dates, rapide, label=f"SMA {fenetre_rapide}j (rapide)", color="orange", linewidth=1.5)
    plt.plot(dates, lente, label=f"SMA {fenetre_lente}j (lente)", color="blue", linewidth=1.5)
    plt.fill_between(
        dates,
        prix,
        0,
        where=en_position,
        color="green",
        alpha=0.12,
        label="Signal actif (1)",
    )
    plt.title(f"Backtest SMA {fenetre_rapide}/{fenetre_lente} — {ticker}")
    plt.xlabel("Date")
    plt.ylabel("Prix (USD)")
    plt.legend(loc="upper left")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def main():
    ticker = "ETH-USD"
    periode = "5y"
    intervalle = "1d"
    fenetre_rapide = 20
    fenetre_lente = 50

    donnees = charger_donnees(ticker, periode, intervalle)
    if donnees.empty:
        print("Aucune donnée récupérée. Vérifie le ticker ou la connexion réseau.")
        return

    donnees = calculer_signaux(donnees, fenetre_rapide, fenetre_lente)
    donnees, perf_marche, perf_algo = simuler_backtest(donnees)

    print(f"Actif : {ticker} | Période : {periode} ({intervalle})")
    print(f"Buy & Hold : {perf_marche:.2f}%")
    print(f"SMA {fenetre_rapide}/{fenetre_lente}  : {perf_algo:.2f}%")
    print("\n5 derniers jours :")
    print(donnees[["Close", "sma_rapide", "sma_lente", "signal"]].tail(5))

    afficher_graphique(donnees, ticker, fenetre_rapide, fenetre_lente)


if __name__ == "__main__":
    main()