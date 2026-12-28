from rich.console import Console
from rich.prompt import Prompt
import Mapper as mp
import Database as db

def main():
    # First of all, establish connection the database. Creates table if it's missing. 
    database = db.Database()
    console = Console()

    # Two mappings for the interface, the first one describes functions, second executes them.
    # This way user input can be a number. 
    INTERFACE_MAPPING = {"1": "Show transactions count",
                         "2": "Print average weekly spending in main categories",
                         "3": "Add new data",
                         "4": "Check tables",
                         "0": "Save and Exit"} 
    FUNCTIONS_MAPPING = {"1": database.count_rows,
                         "2": database.monthly_amounts,
                         "3": database.add_new_data,
                         "4": ...,
                         "0": database.save_exit}

    # First run: if the database is empty, prompt for the path to the data file.
    # Each next run: prompt if there is any new file to be added.   
    if database.count_rows() == 0:
        database.append_data()

    # Interface, each loop displays available options, selected value gets executed from the mapping. 
    while True:
        for key, value in INTERFACE_MAPPING.items():
            console.print(f"{key}: {value}")

        action = Prompt.ask("Select action by typing it's name: ", 
                            choices=["1", "2", "3", "4", "0"])
        console.rule(f"[#1D08F7]{INTERFACE_MAPPING[action]}", style="white")
        console.print(FUNCTIONS_MAPPING[action]())
        console.rule("[#1D08F7]Choose the next action: ", style="white")

        

main()




