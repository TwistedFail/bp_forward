from decimal import Decimal, getcontext

getcontext().prec = 15 # nastavenie presnosti na 15 desatinných miest 

class Context:
    def __init__(self, initial_cash,fee_rate=0.001, slippage_rate=0.0005):  
        self.cash = Decimal(str(initial_cash))  # počiatočný kapitál
        self.position = Decimal('0')            # počet držaných akcií na začiatku
        self.current_price = Decimal('0')       # aktuálna cena akcie
        self.history = []                       # záznam cien
        self.trades = []                        # záznam obchodov
        self.fee_rate = Decimal(str(fee_rate))   # poplatok za obchod
        self.slippage_rate = Decimal(str(slippage_rate)) # sklz ceny
        
    @property
    def current_price(self):
        """Getter pre aktuálnu cenu"""
        return self._current_price

    @current_price.setter
    def current_price(self, value):
        """Setter: Keď main.py pošle novú cenu (float), okamžite ju zmení na Decimal"""
        self._current_price = Decimal(str(value))

    def Buy(self, quantity=None):
        execution_price = self.current_price * (Decimal('1') + self.slippage_rate)
        
        if quantity is None:                #ak nie je zadane množstvo
            # default: použi všetok cash
            quantity = self.cash / execution_price
        else:
            quantity = Decimal(str(quantity))

        cost = quantity * execution_price # náklady (počet akcií * cena)
        fee = cost * self.fee_rate 

        ## kontrola, či je dosť kapitálu
        if cost + fee > self.cash:
            quantity = self.cash / (execution_price * (Decimal('1') + self.fee_rate)) 
            cost = quantity * execution_price
            fee = cost * self.fee_rate

        # vykonanie nákupu
        self.cash -= (cost + fee)
        self.position += quantity

        # log
        self.trades.append({
            "type": "BUY",
            "price": execution_price,
            "quantity": quantity,
            "fee": fee
        })
        
        print(f"BUY | Mkt Price: {self.current_price:.2f} | Exec Price: {execution_price:.2f} | Qty: {quantity:.4f} | Fee: {fee:.2f} | Cash: {self.cash:.2f}")

    def Sell(self, quantity=None):
        execution_price = self.current_price * (Decimal('1') - self.slippage_rate)
        
        if quantity is None:
            # default: predaj všetko
            quantity = self.position
        else:
            quantity = Decimal(str(quantity))

        # kontrola či máme dostatok akcií na predaj
        if quantity > self.position:
            quantity = self.position

        proceeds = quantity * execution_price
        fee = proceeds * self.fee_rate

        # vykonanie
        self.cash += (proceeds - fee)
        self.position -= quantity

        # log
        self.trades.append({
            "type": "SELL",
            "price": execution_price,
            "quantity": quantity,
            "fee": fee
        })
        
        print(f"SELL | Mkt Price: {self.current_price:.2f} | Exec Price: {execution_price:.2f} | Qty: {quantity:.4f} | Fee: {fee:.2f} | Cash: {self.cash:.2f}")

    def PortfolioValue(self):
        return float(self.cash + self.position * self.current_price) # posielame float späť do main.py, aby sme mohli používat quantstats a pandas