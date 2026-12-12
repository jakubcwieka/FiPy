import sqlite3
import polars as pl



class Database:
    # Init method should connect to DB and read or create the table
    def __init__(self) -> None:
        self.conn = self.connect_with_db()
        self.read_or_create_table()

    @classmethod
    def connect_with_db(cls):
        conn = sqlite3.connect("Finanse.db")
        return conn

    def read_or_create_table(self):
        DB_SCHEMA = """
            CREATE TABLE IF NOT EXISTS transakcje (
                ID TEXT, 
                Data TEXT, 
                Kwota REAL, 
                Nadawca_Odbiorca TEXT, 
                Kategoria TEXT
                )
        """

        cursor = self.conn.cursor()
        cursor.execute(DB_SCHEMA)

    def read_all_data(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT * FROM Transakcje
        """)
        rows = cursor.fetchall()
        for row in rows:
            print(row)

        cursor.close()


def main():
    data = []
    database = Database()

main()




