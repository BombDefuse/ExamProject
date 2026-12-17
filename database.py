import sqlite3 as sql
import pprint
import logging
class Database:
    def __init__(self,data_instance,database_name,tables):
        self.data = data_instance
        self.conn = sql.connect(database_name)
        self.cursor = self.conn.cursor()
        #Bruger vores 3 lister som bliv givet fra vores arguments og laver SQL querries fra dem
        for name, columns in tables:
            unique_words = [col for col in columns if col != "timestamp"]
            self.query = f"""
            CREATE TABLE IF NOT EXISTS {name} (
                {', '.join(f'{col} TEXT NOT NULL' for col in columns)},
                UNIQUE ({', '.join(unique_words)}))"""
            logging.info(f"Created table: {name}")
            self.cursor.execute(self.query)
            self.conn.commit()
    
    def Write_Database(self):
        logging.info(f"Alerts: {len(self.data.alertlist)}")
        logging.info(f"Incidents: {len(self.data.incidentlist)}")
        logging.info(f"IOC: {len(self.data.ioclist)}")
        #Prøver at skrive alt data i vores SQL tables
        try:
            self.cursor.executemany("INSERT OR IGNORE INTO incidents (incidentId, incidentName, severity, status, createdtime, timestamp) VALUES (?,?, ?, ?, ?, ?)", self.data.incidentlist)
            self.cursor.executemany("INSERT OR IGNORE INTO alerts (alertId, incidentId, machineId, detectionSource, firstActivity, timestamp) VALUES (?, ?, ?, ?,?, ?)", self.data.alertlist)
            self.cursor.executemany("INSERT OR IGNORE INTO ioc (incidentId, type, value, timestamp) VALUES (?, ?, ?,?)", self.data.ioclist)
            self.conn.commit()
        except Exception as e:
            logging.exception(f"UPS/ERROR: {e}")
            self.conn.rollback()
        finally:
            self.conn.close()