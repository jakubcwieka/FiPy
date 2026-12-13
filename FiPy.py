import sqlite3
import polars as pl
from pathlib import Path
import re
import csv

class Database:
    # Init method should connect to DB and read or create the table
    def __init__(self) -> None:
        self.conn = self.connect_with_db()
        self.create_table()

    @classmethod
    # Establishes connection with the database file. If not existing, creates one. 
    def connect_with_db(cls):
        conn = sqlite3.connect("Finanse.db")
        return conn

    def create_table(self):
    # Creates table in the database file, if needed. 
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

    @staticmethod
    def import_data():
    # Prompts for the file path, cleans it and reads the data. 
        while True:
            try:
                PATH = Path(
                    input("Enter path to transaction data file: ")
                    .strip()
                    .replace('"',""))
    
                if PATH.suffix not in [".csv", ".xlsx"]:

                    raise ValueError
            except ValueError:
                print("Not a valid .csv or .xlsx file.")
            else: 
                if PATH.suffix == ".csv":
                    # simple way to read files with both separator types.
                    try: 
                        return pl.read_csv(PATH, separator=",")
                    except pl.exceptions.ComputeError:
                        return pl.read_csv(PATH, separator=";")
                else: 
                    return pl.read_excel(PATH)

    def append_data(self, dataframe: pl.DataFrame):
        ...    
        return
        

    def count_rows(self):
    # Returns the total number of rows in the database.
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT COUNT(*) Transakcje
        """)
        
        return(cursor.fetchone())
        

def main():
    # First of all, establish connection the database. Creates table if it's missing. 
    database = Database()

    # First run: if the database is empty, prompt for the path to the data file.
    # Each next run: prompt if there is any new file to be added.
    
    if database.count_rows()[0] == 1:
        data = database.import_data()
        print(data)
        #database.append_data(data)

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




