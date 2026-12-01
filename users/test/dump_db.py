"""
Write the data in the real 'users' database to db_tables/<table>.json, for the tests to start from.
Run it from this folder with the venv's python.
"""
import os

from dbtext import MySQL_DBText

DB_NAME = "users"
TABLES_DIR = "db_tables"

connection = MySQL_DBText.make_connection(DB_NAME)
db = MySQL_DBText(DB_NAME, master_connection=connection)
db.iscreated = False  # this is the real database: never let dbtext drop it
os.makedirs(TABLES_DIR, exist_ok=True)
db.write_all_tables(os.path.join(TABLES_DIR, "${table_name}.json"), [], connection)
connection.close()
