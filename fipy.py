from rich.console import Console
from rich.prompt import Prompt
import database as db
from rapidfuzz import fuzz, process, utils
import polars as pl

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




