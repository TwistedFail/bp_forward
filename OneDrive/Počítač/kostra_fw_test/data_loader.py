import pandas as pd

class DataLoader:
    def __init__(self, path): # konštruktor 
        self.data = pd.read_csv(path) #načítanie pomocou pandas

        #premenovanie stĺpcov
        self.data.rename(columns={
            "Date": "datetime",
            "Close/Last": "close",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Volume": "volume"
        }, inplace=True)

        # odstránenie $ ak existuje + pretypovanie na float
        self.data["close"] = self.data["close"].replace('[\$,]', '', regex=True).astype(float)

        #pretypovanie datetime na datetime objekt kvoli triedeniu
        self.data["datetime"] = pd.to_datetime(self.data["datetime"])

        #zoradenie podľa času (od najstaršieho po najnovší)
        self.data = self.data.sort_values("datetime").reset_index(drop=True)

    def get_data(self): #getter
        return self.data