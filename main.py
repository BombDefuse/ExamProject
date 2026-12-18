from data import DataGrab as Data
from database import Database
import logging

# DEBUG -> INFO -> WARNING -> ERROR -> CRITICAL
# Opsætning af en general logfil
# Level = logging.DEBUG betyder, at alle niveauer af logging bliver registreret
logging.basicConfig(
    filename="Main.log",
    level=logging.DEBUG,
    format="%(levelname)s | %(asctime)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Opret instanser af Data og Database-klasserne
data = Data()
db = Database(
    data,
    "mandatory.db",
    (
        ("incidents", ["incidentId", "incidentName", "severity", "status", "createdtime", "timestamp"]),
        ("alerts", ["alertId", "incidentId", "machineId", "detectionSource", "firstActivity", "timestamp"]),
        ("ioc", ["incidentId", "type", "value", "timestamp"])
    )
)


def execute():
    """
    Udfører programmets funktioner i den korrekte rækkefølge.
    Henter data fra API'et og gemmer dem derefter i databasen.
    """
    # Kontroller, at programmet køres fra denne fil og ikke er importeret
    if __name__ == "__main__":

        # Hent en token fra API
        data.get_token()

        # Hent alle incidents og tilhørende data fra API
        data.get_incidents()

        # Skriv de indsamlede data til databasen
        db.Write_Database()

    else:
        # Giv besked, hvis filen importeres i stedet for at blive kørt direkte.
        print("Not Running on main instance")


# Start programmets main loop
execute()