# imports
import os
import platform
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

from tqdm import tqdm

from sorter import upload

# region Search


# called on error
def error(error):
    print(
        "Oh noes! I screwed up... Maybe... Well, your obviously smart enough to be able to read this error log, now if you could just open an issue on the github and fix it for me...\n"
        + error
    )


# scans files
def scan_files(folder):
    # connect to the db, delete existing data
    with connection:
        delete_query = "DELETE FROM Files;"
        connection.execute(delete_query)
        connection.commit()
    # iterate over all files in directory, then adds name, path and file/folder metadata into the database.
    for root, dirs, files in tqdm(os.walk(folder, onerror=error)):
        files = [f for f in files if f[0] != "."]
        dirs[:] = [d for d in dirs if d[0] != "."]
        try:
            with connection:
                insert_query = """
        INSERT INTO Files (name, path, isfile, isdir) 
        VALUES (?, ?, ?, ?);
        """
                batch = []
                for name in dirs + files:
                    path = os.path.join(root, name)

                    batch.append(
                        (name, path, os.path.isfile(path), os.path.isdir(path)),
                    )
            connection.executemany(insert_query, batch)
            connection.commit()

        except (sqlite3.OperationalError, sqlite3.IntegrityError) as e:
            error(e)


# Looks up user input in the database, then returns top 10 results. AI DISCLOSURE: ORDER BY...NOCASE was written by AI, as could not find exact order system I wanted online.
def search(term):

    with connection:
        cursor = connection.cursor()
        select_query = f"SELECT * FROM Files WHERE name LIKE '%{term}%' ORDER BY (name = '{term}') DESC, (name LIKE '{term}%') DESC, CASE WHEN (' ' || LOWER(name) || ' ') LIKE '% ' || LOWER('{term}') || ' %' THEN 0 ELSE 1 END, INSTR(name, '{term}'), LENGTH(name), name COLLATE NOCASE"  # ORDER BY...NOCASE was written by AI, as could not find exact order system I wanted online."
        cursor.execute(select_query)
        topten = cursor.fetchmany(10)

        return topten


# Detects user's OS and asks OS to open the file in default app
def open_file_location(path):
    match platform.system():
        case "Darwin":
            subprocess.call(("open", path))
        case "Windows":
            os.startfile(path)
        case _:
            subprocess.call(("xdg-open", path))


# List of commands and descriptions for the help command
def help_commands():
    help = {
        "search": "Command used to search your files and provide a path for it. Use -c or --changedir to auto change working directory to top result. Optionally add a path at the end of the command to only search that folder. USAGE: search [search term] [options] [path/to/folder]",
        "help": "Displays the help list you're seeing now!",
        "exit/q/leave/^C": "Exits the program.",
        "scan": "Scans your computer's files for fast search. WARNING: Depending on the number of files, this could take a while.",
        "upload": "Uploads a file to the auto-sort folder and rescans your pc. USAGE: upload [path/to/file]",
    }
    return help


# initialises the connection to the db and creates it if it doesn't exist.
def init_db():
    global connection
    os.makedirs(f"{Path.home()}/.Anticloud-Data/", exist_ok=True)
    connection = sqlite3.connect(f"{Path.home()}/.Anticloud-Data/index.db")
    with connection:
        create_table_query = """
        CREATE TABLE IF NOT EXISTS Files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            path NVARCHAR,
            isfile TEXT NOT NULL,
            isdir TEXT NOT NULL
            
        );
        """

        connection.execute(create_table_query)
        connection.commit()
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = OFF")
        connection.commit()


# splits the command into parts, then detects what the command contains, and executes appropriate functions.
def search_command_handeler(command):
    # Splits the user input into components at the " " seperator.
    params = []
    string = ""
    for i in command:
        if i != " ":
            string += i
        else:
            params.append(string)
            string = ""
    params.append(string)
    # Command Handeling logic based on components
    if "-c" in params or "-changedir" in params:
        change_dir = True
    else:
        change_dir = False

    if change_dir and len(params) == 4:
        for item in search(params[1]):
            if params[3] in item[2]:
                open_file_location(item[2])
                break

    elif not change_dir and len(params) == 3:
        print("Name        Path")
        for item in search(params[1]):
            if params[2] in item[2]:
                print(item[1] + "       " + item[2])

    elif change_dir and len(params) == 3:
        path = search(params[1])[0][2]
        open_file_location(path)

    elif len(params) > 4:
        print("Too many expressions. Try 'help' for command usage ;) ")
    else:
        print("Name        Path")
        for item in search(params[1]):
            print(item[1] + "       " + item[2])


# endregion


# Takes user input and calls appropriate function
def command_handeler(command):
    # handles commands with extra options
    if "search" in command:
        search_command_handeler(command)
        return
    if "upload" in command:
        upload(command)
        scan_files(Path.home())
        return
    # handles commands with no options
    match command:
        case "help":
            for key, value in help_commands().items():
                print(key + ": " + value + "\n")
            return

        case "exit" | "leave" | "q":
            sys.exit()
            return
        case "scan":
            scan_files(Path.home())
            return

        case _:
            print("That's not a real command.")
            return


# Asks the user for scan on timeout, contains the main loop of asking for user input
def app():
    # reads last_request.txt to see time difference to current time.
    with open(f"{Path.home()}/.Anticloud-Data/last_request.txt", "r") as f:
        if (time.time() - float(f.read())) / 3600 > 2:
            is_refresh = (
                input(
                    "Would you like to refresh your files? This could take a while. (y/n): "
                )
                .strip()
                .lower()
            )

            if is_refresh == "y":
                scan_files(Path.home())
            with open(f"{Path.home()}/.Anticloud-Data/last_request.txt", "w") as f:
                f.write(str(time.time()))
    # main loop logic
    while True:
        print("\nWelcome to Anticloud: Your all-in-one searching and sorting solution!")

        command = input(
            "\nWhat would you like to do? ('help' for list of commands): "
        ).strip()
        command_handeler(command)


# initialises the auto sort folder and last_request.txt file
def init_folder():
    directory = Path.home() / "Anticloud-Auto-Sort"
    directory.mkdir(exist_ok=True)
    if not Path(f"{Path.home()}/.Anticloud-Data/last_request.txt").exists():
        with open(f"{Path.home()}/.Anticloud-Data/last_request.txt", "w") as f:
            f.write(str(time.time()))


# Entry point. Initialises everything and starts main loop
def main():
    init_db()
    init_folder()
    app()
    connection.close()


if __name__ == "__main__":
    main()
