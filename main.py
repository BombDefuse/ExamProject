from data import DataGrab as Data
from database import Database
import logging

#DEBUG -> INFO -> WARNING -> ERROR -> CRITICAL
#Generisk log-fil | level = logging.DEBUG -> alle levels af logging bliver indsamlet
logging.basicConfig(filename="Main.log", level=logging.DEBUG, 
                    format="%(levelname)s | %(asctime)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
#Laver en Data og Database Instance
data = Data()
db = Database(
    data,"mandatory.db",
     (("incidents", ["incidentId","incidentName","severity","status","createdtime","timestamp"]),
     ("alerts", ["alertId","incidentId","machineId","detectionSource","firstActivity","timestamp"]),
     ("ioc", ["incidentId","type","value","timestamp"]))
)
def execute():
    """
    Kører alle vores Functioner i hvert Class instance
    """
    if __name__ == "__main__":
        data.get_token()
        data.get_incidents()
        db.Write_Database()
    else:
        print("Not Running on main instance")
    
execute()