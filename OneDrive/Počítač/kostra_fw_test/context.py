class Context:
    def __init__(self, initial_cash):  
        self.cash = initial_cash    # počiatočný kapitál
        self.position = 0           # počet držených akcií na začiatku
        self.current_price = 0      # aktuálna cena akcie
        self.history = []           # záznam cien
        self.trades = []            # záznam obchodov
        self.fee_rate = 0.001       # poplatok za obchod

    def Buy(self, quantity=None):
        if quantity is None:                #ak nie je zadane množstvo
            # default: použi všetok cash
            quantity = self.cash / self.current_price

        cost = quantity * self.current_price # náklady (počet akcií * cena)
        fee = cost * self.fee_rate 

        # kontrola, či je dosť kapitálu
        if cost + fee > self.cash:
            quantity = self.cash / (self.current_price * (1 + self.fee_rate)) #počet akcií, ktoré si môžeme kúpiť
            cost = quantity * self.current_price 
            fee = cost * self.fee_rate

        # vykonanie nákupu
        self.cash -= (cost + fee)
        self.position += quantity

        # log
        self.trades.append({
            "type": "BUY",
            "price": self.current_price,
            "quantity": quantity,
            "fee": fee
        })
        
        print(f"BUY | Price: {self.current_price:.2f} | Qty: {quantity:.4f} | Fee: {fee:.2f} | Cash: {self.cash:.2f}")

    def Sell(self, quantity=None):
        if quantity is None:
            # default: predaj všetko
            quantity = self.position

        # kontrola či máme dostatok akcií na predaj
        if quantity > self.position:
            quantity = self.position

        proceeds = quantity * self.current_price
        fee = proceeds * self.fee_rate

        # vykonanie
        self.cash += (proceeds - fee)
        self.position -= quantity

        # log
        self.trades.append({
            "type": "SELL",
            "price": self.current_price,
            "quantity": quantity,
            "fee": fee
        })
        
        print(f"SELL | Price: {self.current_price:.2f} | Qty: {quantity:.4f} | Fee: {fee:.2f} | Cash: {self.cash:.2f}")

    def PortfolioValue(self):
        return self.cash + self.position * self.current_price