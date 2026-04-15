import pandas as pd
import time
from datetime import datetime

try:
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockLatestTradeRequest
except ImportError:
    pass

#lokálny dátový feed z CSV súboru
class CSVDataFeed:  
    def __init__(self, path):
        self.data = pd.read_csv(path)
        self.data.rename(columns={
            "Date": "datetime", "Close/Last": "close",
            "Open": "open", "High": "high", "Low": "low", "Volume": "volume"
        }, inplace=True)
        self.data["close"] = self.data["close"].replace(r'[\$,]', '', regex=True).astype(float)
        self.data["datetime"] = pd.to_datetime(self.data["datetime"])
        self.data = self.data.sort_values("datetime").reset_index(drop=True)
        
        self.current_index = 0
        self.total_rows = len(self.data)

    def get_next_bar(self):
        # Ak sme ešte nedošli na koniec súboru, vráti aktuálny riadok a posunie sa ďalej
        if self.current_index < self.total_rows:
            row = self.data.iloc[self.current_index]
            self.current_index += 1
            return {"datetime": row["datetime"], "close": row["close"]}
        return None  # Koniec súboru

#napojenie na živý dátový feed z Alpacy (REST API Polling)
class AlpacaLiveFeed:
    def __init__(self, api_key, secret_key, symbol, interval):
        # Vytvoríme klienta (na sťahovanie najnovšej aktuálnej ceny nám stačí Historical Client)
        self.client = StockHistoricalDataClient(api_key, secret_key)
        self.symbol = symbol
        self.interval = interval
        self.is_first_call = True

    def get_next_bar(self):
        # Pri prvom volaní nečakáme, inak program uspíme na stanovený interval (napr. 60s)
        if not self.is_first_call:
            time.sleep(self.interval)
        self.is_first_call = False

        try:
            # Opýtame sa Alpacy na úplne posledný zrealizovaný obchod
            request_params = StockLatestTradeRequest(symbol_or_symbols=self.symbol)
            latest_trade = self.client.get_stock_latest_trade(request_params)
            
            price = latest_trade[self.symbol].price
            timestamp = pd.to_datetime(latest_trade[self.symbol].timestamp)
            
            return {"datetime": timestamp, "close": float(price)}
        except Exception as e:
            print(f"\n[CHYBA API] Nepodarilo sa stiahnuť dáta z Alpacy: {e}")
            # Vrátime prázdny bar, aby sa aplikácia nezrútila a v ďalšom cykle to skúsila znova
            return None