import sqlite3
import polars as pl
from pathlib import Path
import re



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

    def count_rows(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT COUNT(*) Transakcje
        """)
        
        return(cursor.fetchone())

def add_new_data():
    # Prompts for the file path, cleans it and reads the data. 
    while True:
        try:
            PATH = Path(
                input("Podaj ściężkę do pliku z transakcjami: ")
                .strip()
                .replace('"',""))
    
            if PATH.suffix not in [".csv", ".xlsx"]:
                raise ValueError
        except ValueError:
            print("Not a valid .csv or .xlsx file.")
        else: 
            if PATH.suffix == ".csv":
                return pl.read_csv(PATH, separator=";")
            else: 
                return pl.read_excel(PATH)
        
    

def main():
    # First of all, establish connection the database. Creates table if it's missing. 
    database = Database()

    # First run: if the database is empty, prompt for the path to the data file.
    # Each next run: prompt if there is any new file to be added.
    
    if database.count_rows()[0] == 1:
        print(add_new_data().head())

    '''
    last_user_input = []
    while int(last_user_input[0]):
        display_options()
        last_user_input = get_input()
        perform_user_action(last_user_input)
    else:
        database.close_and_save()
        sys.exit()
    '''

main()




