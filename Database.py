import sqlite3
import polars as pl
from pathlib import Path
import Mapper as map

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

        

    @staticmethod
    def match_columns(data: pl.DataFrame):
        initial_matches = map.fuzzy_match(data=data)
        candidates, singles = map.get_multiple_candidates(matches=initial_matches)
        
        if not bool(candidates):
            candidates = {}
        else:
            candidates = map.choose_candidate(candidates=candidates) 
        
        return singles | candidates

    @staticmethod
    def adjust_data(data: pl.DataFrame):
        column_mapping = Database.match_columns(data=data)    
        
        # Selects only needed columns from mapping created before. 
        df = data.clone()
        df = df.select(
            column_mapping.values()
        )  

        # Since renaming takes old: new values, I flip the column mapping and proceed with pl.rename
        to_rename = {}
        for key, value in column_mapping.items():
            to_rename[value] = key

        return df.rename(to_rename)
    
    
    def append_data(self):
        data = self.import_data()
        data = self.adjust_data(data=data)

        data.write_database(
            table_name="transakcje",
            connection="sqlite:///Finanse.db",
            if_table_exists='append'
        )


    def count_rows(self):
    # Returns the total number of rows in the database.
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT COUNT(*) from transakcje
        """)
        
        return(cursor.fetchone())