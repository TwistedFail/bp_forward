class Strategy:
    def __init__(self):
        pass

    def OnData(self, context): 
        # Zistíme, či už držíme nejaké akcie. 
        # Ak nie (sme na úplnom začiatku), nakúpime za všetok kapitál.
        if context.position == 0: 
            context.Buy()
            
