# Finance Tracker in Python (FiPy)
### _Finance analysis tool built in Python_
### Video demo:
<URL>

## Overview
FiPy is a local tool that uses monthly spending data from your bank account to visualize and analyze your finances. It uses SQLite backend to create, maintain and utilize a local database. All the data stays on your computer. 

### Structure
- **`Database.py`** contains the `Database` class. It manages the SQLite connection, creates the database table, imports and cleans transaction data, and produces reports.
- **`project.py`** contains the column-matching functions and the command-line interface.

### How it works
When the program starts, it creates `Finanse.db` if necessary and ensures that the `transakcje` table exists. The table stores the transaction ID, date, amount, sender or receiver, and category.
If the table is empty, the user is asked to provide a CSV or XLSX file. Imported column names are matched to the database’s expected column names using predefined aliases and fuzzy matching. If several imported columns could represent the same database column, the user chooses the correct one.
The data is then cleaned. Amounts are converted to numbers, dates are formatted, sender or receiver names are normalized, and selected names are assigned to spending categories using regular expressions. Imported rows are appended to SQLite. When adding new data later, transactions whose IDs already exist are skipped.
The menu provides monthly income and expense totals, category spending summaries, data importing, and saving and exiting.
## Design choices
SQLite keeps the project simple because it requires no database server and stores everything in one local file. Polars provides convenient tabular cleaning and filtering, while RapidFuzz reduces dependence on exact source-column names. Rich tables, rounded borders, and muted colors make the terminal interface easier to read.
The category-spending report currently uses **2026** as its reporting year and includes only categories with more than two spending transactions. The monthly report groups transactions by year and month.
