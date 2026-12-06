import sqlite3

# Establishes a connection, or builds a database if not present.
connection = sqlite3.connect("finances.db")
cursor = connection.cursor()

# Creates a table and inserts data
cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
    id )

""")
