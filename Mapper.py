from rapidfuzz import fuzz, process, utils
import polars as pl

data = pl.read_csv(r"C:\Users\cwiek\Downloads\Lista_operacji_20261213_134848.csv", separator=";")
print(data.head(10))
print(data.columns)

COLUMN_MAPPING = {
    "ID": ["Nr Referencyjny", "Numer Referencyjny", "Numer Transakcji", "Numer Operacji",
           "Identyfikator Transakcji", "Identyfikator Operacji", "ID Transakcji", "ID Operacji",
           "Transaction ID", "Reference Number"],
    "Data": ["Data przelewu", "Data operacji", "Data księgowania", "Data transakcji",
             "Data wykonania", "Transaction Date"],
    "Kwota": ["Kwota Operacji", "Kwota", "Wartość", "Kwota Transakcji", "Amount"],
    "Nadawca_odbiorca": ["Nadawca/Odbiorca", "Dane nadawcy/odbiorcy", 
                         "Nazwa nadawcy/odbiorcy"],
    "Kategoria": ["Kategoria", "Kategoria transakcji", "kategoria operacji", "Category"]
}

def fuzzy_match(data: pl.DataFrame):
    column_names = data.columns


    for name in column_names:
        for column, synonym in COLUMN_MAPPING.items():
            ...

if __name__ == "__main__":
    fuzzy_match(data=data)