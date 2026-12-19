from rich.console import Console
from rich.prompt import Prompt
import Mapper as mp
import Database as db

def main():
    # First of all, establish connection the database. Creates table if it's missing. 
    database = db.Database()
    console = Console()

    INTERFACE_MAPPING = {"1": "Show transactions count",
                         "2": "Print average weekly spending in main categories",
                         "3": "Add new data",
                         "0": "Save and Exit"} 
    FUNCTIONS_MAPPING = {"1": database.count_rows,
                         "2": ...,
                         "3": database.append_data,
                         "0": ...}

    # First run: if the database is empty, prompt for the path to the data file.
    # Each next run: prompt if there is any new file to be added.
    
    if database.count_rows()[0] == 0:
        database.append_data()
 
    while True:
        for key, value in INTERFACE_MAPPING.items():
            console.print(f"{key}: {value}")

        action = Prompt.ask("Select action by typing it's name: ", 
                            choices=["1", "2", "3", "0"])
        print(FUNCTIONS_MAPPING[action]())

        

main()




