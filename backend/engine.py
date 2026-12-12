import os
import platform
import sqlite3
import subprocess

from tqdm import tqdm


def check_os():
    return os.name


def error(error):
    print(
        "Oh noes! I screwed up... Maybe... Well, your obviously smart enough to be able to read this error log, now if you could just open an issue on the github and fix it for me...\n"
        + error
    )


def scan_files(folder):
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
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("PRAGMA synchronous = OFF")
            connection.executemany(insert_query, batch)
            connection.commit()

        except (sqlite3.OperationalError, sqlite3.IntegrityError) as e:
            error(e)


def search(term):

    with connection:
        cursor = connection.cursor()
        select_query = f"SELECT * FROM Files WHERE name LIKE '%{term}%' ORDER BY (name = '{term}') DESC, (name LIKE '{term}%') DESC, CASE WHEN (' ' || LOWER(name) || ' ') LIKE '% ' || LOWER('{term}') || ' %' THEN 0 ELSE 1 END, INSTR(name, '{term}'), LENGTH(name), name COLLATE NOCASE"  # ORDER BY...NOCASE was written by AI, as could not find exact order system I wanted online."
        cursor.execute(select_query)
        topten = cursor.fetchmany(10)

        return topten


def open_file_location(path):
    match platform.system():
        case "Darwin":
            subprocess.call(("open", path))
        case "Windows":
            os.startfile(path)
        case _:
            subprocess.call(("xdg-open", path))


def commands():
    help = {
        "search": "Command used to search your files and provide a path for it. Use -c or --changedir to auto change working directory to top result. Optionally add a path at the end of the command to only search that folder. USAGE: search [search term] [options] [path/to/folder]",
        "help": "Displays the help list you're seeing now!",
        "exit/q/leave/^C": "Exits the program.",
    }
    return help


def app():
    is_refresh = (
        input("Would you like to refresh your files? This could take a while. (y/n): ")
        .strip()
        .lower()
    )  # TODO Make it have time delay so it doesn't constantly popup.

    if is_refresh in ("y", "n"):
        if is_refresh == "y":
            if check_os() == "posix":
                scan_files("/home")
            elif check_os() == "nt":
                scan_files("C:/")
            else:
                print(
                    "Sorry! Anticloud doesn't support your operating system yet. Please post an issue on the repo with your os and the following log:\n"
                    + check_os()
                )

    else:
        print("Not a valid answer. Please try again.")
    while True:
        print("\nWelcome to Anticloud: Your all-in-one searching and sorting solution!")

        command = (
            input("\nWhat would you like to do? ('help' for list of commands): ")
            .strip()
            .lower()
        )
        if "search" in command:
            params = []
            string = ""
            for i in command:
                if i != " ":
                    string += i
                else:
                    params.append(string)
                    string = ""
            params.append(string)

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

        match command:
            case "help":
                for key, value in commands().items():
                    print(key + ": " + value)

            case "exit" | "leave" | "q":
                break
            case "scan":
                scan_files("/home")  # TODO Make parity with all OSs
            case _:
                print("That's not a real command.")


def init_db():
    global connection
    connection = sqlite3.connect("index.db")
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


def main():
    init_db()
    app()
    connection.close()


if __name__ == "__main__":
    main()
