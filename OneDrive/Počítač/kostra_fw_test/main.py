import data_loader
from context import Context
from strategy_loader import StrategyLoader
import numpy as np
import pandas as pd
import quantstats as qs
import os

def run_test(csv_path, initial_cash, strategy_file):
    # Načítavanie dát zo súboru CSV
    print(f"\nNačítavam dáta zo súboru {csv_path}...")
    try:
        loader = data_loader.DataLoader(csv_path) 
        data = loader.get_data()
    except FileNotFoundError:
        print(f"[CHYBA] Súbor '{csv_path}' nebol nájdený.")
        return
    
    print(f"Načítavam stratégiu zo súboru '{strategy_file}'...")
    strategy = StrategyLoader.load(strategy_file)
    
    if strategy is None:
        return
    
    context = Context(initial_cash=initial_cash)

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


def main_menu():
    print("========================================")
    print("          FORWARD TESTING APP           ")
    print("========================================")
    
    # Predvolené hodnoty
    cash = 10000
    csv_file = "HistoricalData.csv"
    strategy_file = "strategy.py"
    
    while True:
        print("\n--- HLAVNÉ MENU ---")
        print(f"1. Spustiť test")
        print(f"   (Dáta: '{csv_file}' | Stratégia: '{strategy_file}' | Kapitál: {cash}$)")
        print("2. Nastaviť počiatočný kapitál")
        print("3. Zmeniť dátový CSV súbor")
        print("4. Zmeniť súbor so stratégiou (.py)")
        print("5. Ukončiť aplikáciu")
        
        choice = input("\nVyberte možnosť (1-5): ")            
        
        if choice == '1':
            run_test(csv_file, cash, strategy_file)
        elif choice == '2':
            new_cash = input("Zadajte nový počiatočný kapitál (napr. 5000): ")
            if new_cash.isdigit():
                cash = int(new_cash)
                print(f"[OK] Kapitál nastavený na {cash}$.\n")
            else:
                print("[CHYBA] Prosím zadajte platné celé číslo.\n")
        elif choice == '3':
            new_file = input("Zadajte názov CSV súboru (napr. data.csv): ")
            if new_file.strip() != "":
                csv_file = new_file.strip()
                print(f"[OK] Súbor nastavený na '{csv_file}'.\n")
        elif choice == '4':
            new_strat = input("Zadajte názov Python súboru so stratégiou (napr. moja_strategia.py): ")
            if new_strat.strip() != "":
                strategy_file = new_strat.strip()
                # Pridanie prípony .py ak ju používateľ zabudol zadať
                if not strategy_file.endswith(".py"):
                    strategy_file += ".py"
                print(f"[OK] Stratégia nastavená na '{strategy_file}'.\n")
        elif choice == '5':
            print("Ukončujem aplikáciu. Dovidenia!")
            break
        else:
            print("[CHYBA] Neplatná voľba, skúste to znova.\n")

if __name__ == "__main__":
    main_menu()