import data_loader
from context import Context
from strategy_loader import StrategyLoader

import numpy as np
import pandas as pd
import quantstats as qs
import json
import os
import argparse

#Načítanie konfiguračného súboru
def load_config(config_file="config.json"):
    #predvolený
    defaults = {
        "initial_cash": 10000,
        "csv_file": "HistoricalData.csv",
        "strategy_file": "strategy.py",
        "fee_rate": 0.001,
        "slippage_rate": 0.0005,
        "start_date": None,  
        "end_date": None     
    }
    
    if os.path.exists(config_file):
        with open(config_file, "r") as f:
            try:
                user_config = json.load(f)
                defaults.update(user_config) # Aktualizuje predvolené hodnoty tými zo súboru
            except json.JSONDecodeError:
                print(f"[VAROVANIE] Súbor {config_file} je poškodený. Použijú sa predvolené hodnoty.")
    else:
        # Ak súbor neexistuje, pre istotu ho vytvoríme
        with open(config_file, "w") as f:
            json.dump(defaults, f, indent=4)
            
    return defaults

def run_test(csv_path, initial_cash, strategy_file, fee_rate,start_date=None, end_date=None, slippage_rate=0.0005):
    # Načítavanie dát zo súboru CSV
    print(f"\nNačítavam dáta zo súboru {csv_path}...")
    
    try:
        loader = data_loader.DataLoader(csv_path) 
        data = loader.get_data()
    except FileNotFoundError:
        print(f"[CHYBA] Súbor '{csv_path}' nebol nájdený.")
        return
    
    if start_date is not None:
        data = data[data["datetime"] >= pd.to_datetime(start_date)]
    if end_date is not None:
        data = data[data["datetime"] <= pd.to_datetime(end_date)]
        
    # Reset indexov je nutný po filtrovaní
    data = data.reset_index(drop=True)
    if data.empty:
        print("[CHYBA] Zvolené časové okno neobsahuje žiadne dáta. Skontrolujte dátumy.")
        return
    
    print(f"Načítavam stratégiu zo súboru '{strategy_file}'...")
    strategy = StrategyLoader.load(strategy_file)
    
    if strategy is None:
        return
    
    # Inicializácia kontextu aj s poplatkom (fee_rate)
    print(f"Počiatočný kapitál: {initial_cash}$ | Poplatok: {fee_rate*100}% | Sklz: {slippage_rate*100}%")
    context = Context(initial_cash=initial_cash, fee_rate=fee_rate, slippage_rate=slippage_rate)

    equity_curve = [] #pre portfólio -> value v čase
    dates = [] #časové body

    print("=== SIMULATION START ===")

    for i in range(len(data)): #krok
        row = data.iloc[i] #aktualny časový bod

        # simulácia "nového baru"
        current_time = row["datetime"]
        context.current_price = row["close"]

        # pridavanie do histórie
        context.history.append(context.current_price)

        # volanie stratégie (event-driven)
        strategy.OnData(context) 

        # výpočet portfólia
        equity = context.PortfolioValue()
        
        equity_curve.append(equity) #ukladanie hodnoty portfólia do krivky
        dates.append(current_time) #ukladanie času


        # "live log" - simulovanie
        # print(f"{current_time} | Price: {context.current_price:.2f} | Equity: {equity:.2f}")

    print("=== SIMULATION END ===")

    
    # 1. Vytvorenie Pandas Series z hodnôt portfólia s dátumovým indexom
    equity_series = pd.Series(equity_curve, index=dates)
    
    # 2. Výpočet denných percentuálnych zmien (returns) a odstránenie prázdnych hodnôt (NaN na začiatku)
    returns = equity_series.pct_change().dropna()
    
    print("\n=== METRICS ===")
    
    # Zabezpečí, že výstup sa zobrazí správne v konzole
    qs.extend_pandas()
    
    # Vypíše kompletný textový report priamo do konzoly (Sharpe, Sortino, Winrate, Volatilita, atď.)
    qs.reports.metrics(returns, mode='basic') # 'full' pre ešte viac detailov 
    
    """
    # html
    report_filename = 'strategy_report.html'
    qs.reports.html(returns, output=report_filename, title='SMA Strategy Backtest')
    print(f"\n[INFO] Detailný HTML report bol uložený do súboru: {report_filename}")
    """

    total_return = (equity_curve[-1] / equity_curve[0] - 1) * 100 #celkový zisk v percentách

    # Sharpe ratio (zjednodušený)
    if len(returns) > 1 and np.std(returns) != 0:
        sharpe = (np.mean(returns) / np.std(returns)) * np.sqrt(252)
    else:
        sharpe = 0

    # Max Drawdown 
    peak = equity_curve[0]
    max_dd = 0

    for value in equity_curve:
        if value > peak:
            peak = value
        drawdown = (peak - value) / peak
        if drawdown > max_dd:
            max_dd = drawdown

    max_dd *= 100

    # Počet obchodov (jednoduchý odhad)
    trades = len(context.trades)

   
    print("\n=== RESULTS ===")
    print(f"Final Portfolio Value: {equity_curve[-1]:.2f}")
    print(f"Total Return: {total_return:.2f} %")
    print(f"Sharpe Ratio: {sharpe:.2f}")
    print(f"Max Drawdown: {max_dd:.2f} %")
    print(f"Trades (approx): {trades}")
    #print(f"Winrate: {winrate:.2f} %")

    return equity_curve


def main():
    # načitanie z config.json
    config = load_config()

    # Nastavenie parsera pre argumenty príkazového riadku
    parser = argparse.ArgumentParser(description="Forward Testing Framework pre algoritmické obchodovanie.")
    
    # Príprava základných prepínačov (ďalšie môžeme pridávať sem)
    parser.add_argument('--cash', type=float, help='Počiatočný kapitál (napr. 10000)')
    parser.add_argument('--data', type=str, help='Cesta k CSV súboru s dátami')
    parser.add_argument('--strategy', type=str, help='Názov Python súboru so stratégiou')
    parser.add_argument('--fee', type=float, help='Poplatok za obchod v desatinnom tvare (napr. 0.001 pre 0.1%)')
    parser.add_argument('--start', type=str, help='Začiatok testu vo formáte YYYY-MM-DD (napr. 2020-01-01)')
    parser.add_argument('--end', type=str, help='Koniec testu vo formáte YYYY-MM-DD (napr. 2022-12-31)')
    parser.add_argument('--slippage', type=float, help='Sklz ceny v desatinnom tvare (napr. 0.0005)')
    

    args = parser.parse_args()

    # Zlúčenie hodnôt z configu a z terminálu (terminál má prednosť)
    final_cash = args.cash if args.cash is not None else config["initial_cash"]
    final_data = args.data if args.data is not None else config["csv_file"]
    final_strategy = args.strategy if args.strategy is not None else config["strategy_file"]
    final_fee = args.fee if args.fee is not None else config["fee_rate"]
    final_start = args.start if args.start is not None else config.get("start_date")
    final_end = args.end if args.end is not None else config.get("end_date")
    final_slippage = args.slippage if args.slippage is not None else config.get("slippage_rate", 0.0005)

    # Ošetrenie prípony pre stratégiu (ak ju používateľ zabudne napísať)
    if not final_strategy.endswith(".py"):
        final_strategy += ".py"

    # Spustenie testu s finálnymi parametrami
    run_test(final_data, final_cash, final_strategy, final_fee,final_start, final_end,final_slippage)

if __name__ == "__main__":
    main()