from rich.console import Console
from rich.prompt import Prompt
import Mapper as mp
import Database as db


INTERFACE_MAPPING = {"1": "Prints revenues and expenditures",
                     "2": "Prints average daily spending in main categories",
                     "3": "Save and Exit"}        

def main():
    # First of all, establish connection the database. Creates table if it's missing. 
    database = db.Database()
    console = Console()

    # First run: if the database is empty, prompt for the path to the data file.
    # Each next run: prompt if there is any new file to be added.
    
    if database.count_rows()[0] == 1:
        df = database.import_data()
        print(database.match_columns(data=df))


    while True:
        for key, value in INTERFACE_MAPPING.items():
            console.print(f"{key}: {value}")

        action = Prompt.ask("Select action by typing it's number: ", 
                            choices=["1", "2", "3"])
        print(f"{INTERFACE_MAPPING[action]}")
        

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




