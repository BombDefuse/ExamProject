import sqlite3 as sql
import pprint
class Database:
    def __init__(self,database_name,data_instance,*tables):
        self.data = data_instance
        self.conn = sql.connect(database_name)
        self.cursor = self.conn.cursor()

        for name, columns in tables:
            if name == "ioc":
                self.query = f"""
                CREATE TABLE IF NOT EXISTS {name} (
                    {', '.join(f'{col} TEXT NOT NULL' for col in columns)})"""
                print(f"Created table: {name}")
                print(self.query)
                self.cursor.execute(self.query)
            else:
                self.query = f"""
                CREATE TABLE IF NOT EXISTS {name} (
                    {', '.join(f'{col} TEXT NOT NULL' for col in columns)},
                    UNIQUE ({', '.join(columns)}))"""
                print(f"Created table: {name}")
                print(self.query)
                self.cursor.execute(self.query)
        self.conn.commit()
    def Write_Database(self):
        pprint.pprint(len(self.data.alertlist))
        pprint.pprint(len(self.data.incidentlist))
        pprint.pprint(len(self.data.ioclist))