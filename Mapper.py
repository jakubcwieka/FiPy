from rapidfuzz import fuzz, process, utils
import polars as pl

data = pl.read_csv(r"C:\Users\cwiek\Downloads\Lista_operacji_20261219_161001.csv", separator=";")

COLUMN_MAPPING = {
    "ID": ["Nr Referencyjny", "Numer Referencyjny",
           "Identyfikator Transakcji", "Identyfikator Operacji", "ID Transakcji", "ID Operacji",
           "Transaction ID", "Reference Number"],
    "Data": ["Data przelewu", "Data operacji", "Data księgowania", "Data transakcji",
             "Data wykonania", "Transaction Date"],
    "Kwota": ["Kwota Operacji", "Kwota", "Wartość", "Kwota Transakcji", "Amount"],
    "Nadawca_odbiorca": ["Nadawca/Odbiorca", "Dane nadawcy/odbiorcy", 
                         "Nazwa nadawcy/odbiorcy", "Adresat"],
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
            scorer=fuzz.WRatio, score_cutoff=85,
            processor=utils.default_process
        )
        matches[name] = flat_mapping[match[0]] if match else None

    # Cleans dictionary from all 'None' pairs
    return {x[0]: x[1] for x in matches.items() if x[1] is not None}    

def get_multiple_candidates(matches: dict[str, str]) -> tuple[dict[str, list], dict[str, str]]:
    '''
    Validates fuzzy match and finds multiple candidate fields for the same column. 
    '''
    # Empty mapping dict is appended with target columns as keys and candidate columns as values;
    # Target columns are unique and multiple candidates form a list;
    # Returns only a subset of target columns with multiple candidates.  
    mapping = {}
    for candidate, column in matches.items():
        if column not in mapping:
            mapping[column] = candidate
        elif type(mapping[column]) == list:
            mapping[column].append(candidate)
        else:
            mapping[column] = [mapping[column], candidate]
    multiple_candidates = {x[0]: x[1] for x in mapping.items() if type(x[1]) == list}
    single_candidates = {x[0]: x[1] for x in mapping.items() if type(x[1]) != list}
    return multiple_candidates, single_candidates

def choose_candidate(candidates: dict[str, list]):
    # For each target column a number of candidates is displayed;
    # User is prompted then for the index of correct column;
    # Returns list with appended values chosen by the user. 
    CORRECT_COLUMNS = {}
    for key in candidates.keys():
        print(f"There are {len(candidates[key])} candidates for '{key}' column:")
        INDEX = 1
        MAPPING = {}
        for value in candidates[key]:
            print(f"{INDEX}. {value}")
            MAPPING[INDEX] = value
            INDEX += 1
        correct_index = int(input("Choose the right column number: "))
        CORRECT_COLUMNS[key] = MAPPING[correct_index]

    return CORRECT_COLUMNS


def main():
    initial_matches = fuzzy_match(data=data)
    candidates, singles = get_multiple_candidates(matches=initial_matches)

    if not bool(candidates):
        candidates = {}
    else:
        candidates = choose_candidate(candidates=candidates) 

    return singles | candidates
    
if __name__ == "__main__":
    print(main())