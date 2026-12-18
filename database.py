import sqlite3 as sql
import logging


class Database:
    def __init__(self, data_instance, database_name, tables):
        # Gem Data instansen, så vi kan få adgang til vores 3 lister
        self.data = data_instance
        self.conn = sql.connect(database_name)
        self.cursor = self.conn.cursor()

        # Brug de tre datalister fra Data-instansen til at lave vores SQL querries
        for name, columns in tables:

            # Fjern timestamp fra de unikke kolonner, så gammel data med en nye timestamp ikke bliver skrevet
            unique_words = [col for col in columns if col != "timestamp"]

            # Generer en SQL querry ud fra tabellens navn og kolonner
            self.query = f"""
            CREATE TABLE IF NOT EXISTS {name} (
                {', '.join(f'{col} TEXT NOT NULL' for col in columns)},
                UNIQUE ({', '.join(unique_words)}))"""

            # Log oprettelsen af tabellen
            logging.info(f"Created table: {name}")

            # Udfør SQL-querries og gem ændringerne
            self.cursor.execute(self.query)
            self.conn.commit()

    def Write_Database(self):
        # Registrer antallet af alerts,incidents og IOC i logfilen
        logging.info(f"Alerts: {len(self.data.alertlist)}")
        logging.info(f"Incidents: {len(self.data.incidentlist)}")
        logging.info(f"IOC: {len(self.data.ioclist)}")

        # Forsøg at indsætte alle indsamlede data i de passende SQL tabeller
        try:
            # Indsæt incidents, og spring over hvis alle UNIQUES er dubletter
            self.cursor.executemany(
                "INSERT OR IGNORE INTO incidents (incidentId, incidentName, severity, status, createdtime, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                self.data.incidentlist
            )

            # Indsæt alerts, og spring over hvis alle UNIQUES er dubletter
            self.cursor.executemany(
                "INSERT OR IGNORE INTO alerts (alertId, incidentId, machineId, detectionSource, firstActivity, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                self.data.alertlist
            )

            # Indsæt IOCs, og spring over hvis alle UNIQUES er dubletter
            self.cursor.executemany(
                "INSERT OR IGNORE INTO ioc (incidentId, type, value, timestamp) VALUES (?, ?, ?, ?)",
                self.data.ioclist
            )

            # Gem alle ændringer i vores databasen
            self.conn.commit()

        except Exception as e:
            # Registrer fejl hvis da er en, og sæt alle ændringer tilbage
            logging.exception(f"UPS/ERROR: {e}")
            self.conn.rollback()

        finally:
            # Slut forbindelsen til databasen, uanset om det lykkedes
            self.conn.close()