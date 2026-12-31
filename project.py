from rich.console import Console
from rich.prompt import Prompt
import Database as db
from rapidfuzz import fuzz, process, utils
import polars as pl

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
    # First of all, establish connection the database. Creates table if it's missing. 
    database = db.Database()
    console = Console()

    # Two mappings for the interface, the first one describes functions, second executes them.
    # This way user input can be a number. 
    INTERFACE_MAPPING = {"1": "Print monthly expenses and income",
                         "2": "Print average spending per category",
                         "3": "Add new data",
                         "0": "Save and Exit"} 
    FUNCTIONS_MAPPING = {"1": database.monthly_amounts,
                         "2": database.avg_per_category,
                         "3": database.add_new_data,
                         "0": database.save_exit}

    # Setting up colors for 'rich' library output
    # Muted colors are easier on the eyes than the default ones
    MENU_COLOR = "#8A9BA8"
    HEADING_COLOR = "#A8B5A2"
    MUTED_COLOR = "dim #6B7280"

    # First run: if the database is empty, prompt for the path to the data file.
    # Each next run: prompt if there is any new file to be added.   
    if database.count_rows() == 0:
        database.append_data()

    # Interface, each loop displays available options, selected value gets executed from the mapping. 
    while True:
        console.print() # empty prints create more space between objects in the terminal
        console.print("Main menu", style=f"bold {MENU_COLOR}")

        for key, description in INTERFACE_MAPPING.items():
            console.print(f"{key}: {description}",style = MUTED_COLOR if key == "0" else MENU_COLOR)

        action = Prompt.ask("Select an action", 
                            choices=list(INTERFACE_MAPPING),
                            console=console,
                            show_choices=False)

        console.print()
        console.print(INTERFACE_MAPPING[action], style=f"bold {HEADING_COLOR}")
        console.rule(style=MUTED_COLOR)
        console.print(FUNCTIONS_MAPPING[action]())

if __name__ == "__main__":
    main()




