import importlib
import sys
import os

class StrategyLoader:
    @staticmethod
    def load(file_name):
        # Odstránime príponu .py, ak ju používateľ zadal (importlib potrebuje len názov modulu)
        if file_name.endswith('.py'):
            module_name = file_name[:-3]
        else:
            module_name = file_name

        # Zabezpečíme, aby Python hľadal súbory v aktuálnom priečinku
        if os.getcwd() not in sys.path:
            sys.path.insert(0, os.getcwd())

        try:
            # Dynamické načítanie modulu
            module = importlib.import_module(module_name)
            
            # Získanie triedy 'Strategy' z načítaného modulu
            strategy_class = getattr(module, 'Strategy')
            
            # Vráti priamo vytvorený objekt (inštanciu) stratégie
            return strategy_class() 
            
        except ModuleNotFoundError:
            print(f"[CHYBA] Súbor '{file_name}' (modul '{module_name}') nebol nájdený.")
            return None
        except AttributeError:
            print(f"[CHYBA] Súbor '{file_name}' neobsahuje triedu s názvom 'Strategy'.")
            return None
        except Exception as e:
            print(f"[CHYBA] Nastala chyba pri načítavaní stratégie: {e}")
            return None