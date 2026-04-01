import data_loader
from context import Context
from startegy import Strategy
import numpy as np

def run_test(csv_path):
    loader = data_loader.DataLoader(csv_path) #spúštanie načítania dat
    data = loader.get_data()

    context = Context(initial_cash=10000) #nastavenie počiatočného kapitálu
    strategy = Strategy()

    equity_curve = [] #pre portfólio -> value v čase
    returns = [] # percentualne zmeny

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

        # výpočet returnu
        if i > 0:
            ret = (equity / equity_curve[i-1]) - 1
            returns.append(ret)

        # "live log" - simulovanie
        print(f"{current_time} | Price: {context.current_price:.2f} | Equity: {equity:.2f}")

    print("=== SIMULATION END ===")


    # Výpočet winrate
    """
    wins = 0
    total_trades = 0
    i = 0
    while i < len(context.trades) - 1:
        if context.trades[i]['type'] == 'BUY' and context.trades[i+1]['type'] == 'SELL':
            buy_price = context.trades[i]['price']
            sell_price = context.trades[i+1]['price']
            if sell_price > buy_price:
                wins += 1
            total_trades += 1
            i += 2
        else:
            i += 1

    if total_trades > 0:
        winrate = (wins / total_trades) * 100
    else:
        winrate = 0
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


if __name__ == "__main__":
    run_test("HistoricalData.csv")