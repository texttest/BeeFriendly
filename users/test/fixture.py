"""
TextTest rig for the users service.

Each test gets a private database, created from empty_db.sql and the data in db_tables.
The users service is started on a free port against that database, asked for the person
named on the command line (the test's options file), and the database changes are dumped
to db_users_*.users files for TextTest to compare.
"""
import os
import subprocess
import sys
import time
from urllib.parse import quote

import requests
from dbtext import MySQL_DBText, PipeReaderThread

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_SOURCE = os.path.join(os.path.dirname(TEST_DIR), "src", "users.py")
STARTUP_TIMEOUT_SECONDS = 30


def start_users_service(db_name):
    env = os.environ.copy()
    env["DYNAMIC_PORTS"] = "1"
    env["USERS_DB_NAME"] = db_name
    env["OTEL_TRACES_EXPORTER"] = "none"
    env["PYTHONUNBUFFERED"] = "1"  # so Flask's "Running on" line arrives straight away
    process = subprocess.Popen([sys.executable, USERS_SOURCE], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, env=env)
    pipe_thread = PipeReaderThread(process, "Running on", filename="users_log.users")
    pipe_thread.start()
    return pipe_thread


def wait_for_url(pipe_thread):
    # PipeReaderThread.wait_for_text waits forever if the service dies, so time out here instead
    deadline = time.time() + STARTUP_TIMEOUT_SECONDS
    while pipe_thread.ready_line is None:
        if pipe_thread.proc.poll() is not None:
            raise RuntimeError("users service exited before it was ready, see users_log")
        if time.time() > deadline:
            raise RuntimeError("users service did not start, see users_log")
        time.sleep(0.1)
    return pipe_thread.ready_line.split()[-1]


def run_test(name):
    db = MySQL_DBText("usersdb_" + str(os.getpid()))
    pipe_thread = None
    try:
        db.create(sqlfile=os.path.join(TEST_DIR, "empty_db.sql"), tables_dir="db_tables")
        pipe_thread = start_users_service(db.database_name)
        url = wait_for_url(pipe_thread)
        response = requests.get(f"{url}/getPerson/{quote(name)}")
        print("Status:", response.status_code)
        print(response.text)
        db.dumpchanges(table_fn_pattern="db_users_{type}.users", tables_dir="db_tables")
    finally:
        if pipe_thread:
            pipe_thread.terminate()
        db.drop()


if __name__ == "__main__":
    run_test(" ".join(sys.argv[1:]))
