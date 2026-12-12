import os
import sqlite3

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






    pass


def commands():
    help = {
        "search": "Command used to search your files and provide a path for it. Use -c or --changedir to auto change working directory to top result."
    }

def app():
    while True:
        is_refresh = (
            input(
                "Would you like to refresh your files? This could take a while. (y/n): "
            )
            .strip()
            .lower()
        )

        if is_refresh in ("y", "n"):
            if is_refresh == "y":
                if check_os() is "posix"
                    scan_files("/home")
                elif check_os() is "nt":
                    scan_files("C:/")
                else:
                        print(
                            "Sorry! Anticloud doesn't support your operating system yet. Please post an issue on the repo with your os and the following log:\n"
                            + check_os()
                        )

                connection.close()
                print("Welcome to Anticloud: Your all-in-one searching and sorting solution!\n\n")

                command = input("What would you like to do? ('help' for list of commands): ")

                match command:
                    case "help":
                        for key, value in commands():
                            print(key + ": " + value)

        else:
            print("Not a valid answer. Please try again.")


def init_db():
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
    global connection
    connection = sqlite3.connect("index.db")
    init_db()
    app()


if __name__ == "__main__":
    main()
