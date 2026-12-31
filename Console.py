from rich.console import Console
from rich.terminal_theme import MONOKAI

console = Console(style="blue on white")
console.rule("[bold italic red]Finance Tracker", align="left")
with console.status("Waiting for the data...", spinner='arc'):
    path = console.input("Provide [i]data path[/i]: ")

console.print(path)
