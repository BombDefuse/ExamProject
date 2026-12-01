import sqlite3 as sql
import pprint
class Database:
    def __init__(self,database_name,data_instance,*tables):
        self.data = data_instance
        self.conn = sql.connect(database_name)
        self.cursor = self.conn.cursor()
        for name, columns in tables:
            self.query = f"""
            CREATE TABLE IF NOT EXISTS {name} (
                {', '.join(f'{col} TEXT NOT NULL' for col in columns)},
                UNIQUE ({', '.join(columns)}))"""
            print(f"Created table: {name}")
            self.cursor.execute(self.query)
            self.conn.commit()
    def Write_Database(self):
        pprint.pprint(len(self.data.alertlist))
        pprint.pprint(len(self.data.incidentlist))
        pprint.pprint(len(self.data.ioclist))
        try:
            self.cursor.executemany("INSERT OR IGNORE INTO incidents (incidentId, incidentName, severity, status, createdtime) VALUES (?, ?, ?, ?, ?)", self.data.incidentlist)
            self.cursor.executemany("INSERT OR IGNORE INTO alerts (alertId, incidentId, machineId, detectionSource, firstActivity) VALUES (?, ?, ?, ?, ?)", self.data.alertlist)
            self.cursor.executemany("INSERT OR IGNORE INTO ioc (incidentId, type, value) VALUES (?, ?, ?)", self.data.ioclist)
            self.conn.commit()
        except Exception as e:
            self.print(f"UPS/ERROR: {e}")
            self.conn.rollback()
        finally:
            self.conn.close()