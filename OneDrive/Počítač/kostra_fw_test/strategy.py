#SMA - simple moving average
class Strategy:
    def __init__(self):
        self.window = 5  # výpočet SMA z posledných piatich cien

    def OnData(self, context): #volanie pri každom novom bare -> prístup ku context
        if len(context.history) < self.window: #pokračujeme len ak mame dostatok dat -> predošlé ceny
            return

        sma = sum(context.history[-self.window:]) / self.window #súčet posledných "x" cien / "x"
        price = context.current_price

        if price > sma and context.position == 0: #ak je cena nad SMA, kupujeme
            context.Buy()
        elif price < sma and context.position > 0: #ak je cena pod SMA, predávame
            context.Sell()

#aby sa zbytočne nevolali buy a sell: context.position == 0, context.position > 0