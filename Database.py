import sqlite3
import polars as pl
from pathlib import Path
import Mapper as map
import sys
from sqlalchemy import create_engine
from rich.console import Console
from rich.table import Table
from rich import box  

class Database:
    HEADING_COLOR = "#A8B5A2"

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
        cursor = self.conn.cursor()

        DB_SCHEMA = """
            CREATE TABLE IF NOT EXISTS transakcje (
                ID TEXT, 
                Data TEXT, 
                Kwota REAL, 
                Nadawca_Odbiorca TEXT, 
                Kategoria TEXT
                )
        """
        
        cursor.execute(DB_SCHEMA)
        
        self.conn.commit()
        cursor.close()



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
                        return pl.read_csv(PATH, separator=",", try_parse_dates=True)
                    except pl.exceptions.ComputeError:
                        return pl.read_csv(PATH, separator=";", try_parse_dates=True)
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
            
        df = df.rename(to_rename)
        df = df.with_columns((pl.col("Kwota")
                          .str.replace(",",".")
                          .str.replace(" ", "")
                          .cast(pl.Float16)),
                          (pl.col("Data")
                           .dt.strftime("%Y-%m-%d")),
                           (pl.col("Nadawca_odbiorca")
                            .str.to_uppercase()
                            .str.replace_all(r"\bSP\.?\s*Z\s*O\.?\s*O\.?\b", " ") #removing entity suffixes
                            .str.replace_all(r"\bS\.?\s*A\.?\b", " ") #removing entity suffixes
                            .str.replace_all(r"[^A-Z0-9ĄĆĘŁŃÓŚŹŻ ]", " ") #removing unwanted characters
                            .str.replace_all(r"\s+", " ") 
                            .str.strip_chars().alias("normalized_name")),
                           )

# Custom categories: add new categories as Keys and regex patterns as Values below;
# First query to enable Polars Expression chaining, ITER_MAPPING skips the first MAPPING entry;
# Uncategorized take original values, columns are dropped and renamed to match DB schema 
        MAPPING = {"Allegro": r"ALLEGRO",
           "Żabka": r"ZABKA",
           "Zakupy spożywcze": r"BIEDRONKA|LIDL|PAWLAK",
           "Paliwo": r"STACJA PALIW|SHELL|ORLEN|BP|REG BENZ",
           "Inwestycje": r"XTB|MAKLER",
           "Rachunki": r"REVOLUT|NICOL|NETIA|TAURON|APPLE|DOLADOWANIA",
           "Komunikacja miejska": r"JAKDOJADE|GMINA MIEJSKA"}

        query = pl.when(pl.col("normalized_name").str.contains(r"ALLEGRO")).then(pl.lit("Allegro"))
        ITER_MAPPING = dict(list(MAPPING.items())[1:])

        for category, regex in ITER_MAPPING.items():
            query = query.when(pl.col("normalized_name").str.contains(regex)).then(pl.lit(category))

        query = query.otherwise(pl.col("Kategoria")).alias("Category")
        df = df.with_columns(query)

        return df.drop(["Kategoria", "normalized_name"]).rename({"Category": "Kategoria"})
    
    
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

        count = cursor.fetchone()
        cursor.close()

        return(count[0])

    @staticmethod
    def add_new_data():
        # extract all existing data into 'db'
        conn = create_engine(f"sqlite:///Finanse.db")
        db_data = pl.read_database(
            query="SELECT * from transakcje",
            connection = conn.connect()
        )
        # bring new data from the user
        data = Database.import_data()
        data = Database.adjust_data(data=data)

        new_data = data.filter(
            ~(pl.col("ID").is_in(db_data.select("ID").to_series()))
        )

        new_data.write_database(
                    table_name="transakcje",
                    connection="sqlite:///Finanse.db",
                    if_table_exists='append'
                )

        new_rows = new_data.select(pl.col("ID").n_unique())

        return(f"Written {new_rows.row(0)[0]} into the transactions database!")

    def monthly_amounts(self):
        cursor = self.conn.cursor()

# Simple monthly query, returns rows in a formatted table from 'rich' library
        query = '''
        SELECT strftime("%Y-%m", Data) AS 'month-year',
        SUM(CASE WHEN Kwota > 0 THEN Kwota ELSE 0 END) AS income,
        SUM(CASE WHEN Kwota < 0 THEN Kwota ELSE 0 END) AS expense
        FROM Transakcje
        GROUP BY strftime("%Y-%m", Data)
        '''

        cursor.execute(query)
        rows = cursor.fetchall()

        table = Table('Date', 'Income', "Expense", title="Monthly Transactions",
                      title_style=f"bold italic {self.HEADING_COLOR}", box=box.ROUNDED)
        for row in rows:
            table.add_row(row[0], str(round(row[1], 2)), str(round(row[2], 2)))

        cursor.close()
        return table

    def avg_per_category(self):
        cursor = self.conn.cursor()

        query = '''
        WITH monthly AS (
            SELECT
            Kategoria,
            strftime('%Y-%m', Data) AS month,
            SUM(-Kwota) AS monthly_spending,
            COUNT(*) AS transactions
            FROM Transakcje
            WHERE Kwota < 0
            AND strftime('%Y', Data) = '2026'
            GROUP BY Kategoria, month
        )
        SELECT
        Kategoria,
        SUM(monthly_spending) AS yearly_spending,
        SUM(monthly_spending) / 12.0 AS average_monthly_spending,
        COUNT(*) AS active_months,
        SUM(transactions) AS transaction_count
        FROM monthly
        GROUP BY Kategoria
        HAVING SUM(transactions) > 2
        ORDER BY yearly_spending DESC;
        '''

        cursor.execute(query)
        rows = cursor.fetchall()

        table = Table("Category", "Yearly spending", "Avg monthly spending", "Active months", "No. Transactins",
                    title="Spending summary",
                    title_style=f"bold italic {self.HEADING_COLOR}", box=box.ROUNDED)
        for row in rows:
            table.add_row(row[0], str(round(row[1], 2)), str(round(row[2], 2)), str(row[3]), str(row[4]))

        cursor.close()
        return table

    def save_exit(self):
    # Commits any changes, closes DB connection and exits the app. 
        self.conn.commit()
        self.conn.close()
        return sys.exit("See you next time!")
