from rapidfuzz import fuzz, process, utils
import polars as pl

data = pl.read_csv(r"C:\Users\cwiek\Downloads\Lista_operacji_20261213_134848.csv", separator=";")

COLUMN_MAPPING = {
    "ID": ["Nr Referencyjny", "Numer Referencyjny",
           "Identyfikator Transakcji", "Identyfikator Operacji", "ID Transakcji", "ID Operacji",
           "Transaction ID", "Reference Number"],
    "Data": ["Data przelewu", "Data operacji", "Data księgowania", "Data transakcji",
             "Data wykonania", "Transaction Date"],
    "Kwota": ["Kwota Operacji", "Kwota", "Wartość", "Kwota Transakcji", "Amount"],
    "Nadawca_odbiorca": ["Nadawca/Odbiorca", "Dane nadawcy/odbiorcy", 
                         "Nazwa nadawcy/odbiorcy"],
    "Kategoria": ["Kategoria", "Kategoria transakcji", "Category"]
}

def fuzzy_match(data: pl.DataFrame) -> dict[str, str]:
    '''
    Dynamically maps column names from transaction data with predefined column names in the database. 
    '''
    column_names = data.columns

    # Flatten the original dictionary to allow for rapidfuzz matching.
    # For each pair of items, assign key to itself and aliases to according key. 
    flat_mapping = {}
    for key, aliases in COLUMN_MAPPING.items():
        flat_mapping[key] = key
        for alias in aliases:
           flat_mapping[alias] = key

    # For matching itself, empty dictionary gets appended with data.
    # Every column name gets compared with all of the aliases from flat_mapping;
    # Then the appropriate value (predefined definition) gets assigned to it. 
    matches = {}
    for name in column_names:
        match = process.extractOne(
            name, flat_mapping.keys(),
            scorer=fuzz.WRatio, score_cutoff=90,
            processor=utils.default_process
        )
        matches[name] = flat_mapping[match[0]] if match else None

    # Cleans dictionary from all 'None' pairs
    return {x[0]: x[1] for x in matches.items() if x[1] is not None}    

def validate_fuzzy_match(match: dict[str, str]) -> dict[str, str]:
    '''
    Checks if there is more than one column mapped to the predefined column names and lets users choose the right one.
    '''
    ...
 
if __name__ == "__main__":
    print(fuzzy_match(data=data))