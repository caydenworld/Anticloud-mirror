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
    for root, dirs, files in tqdm(os.walk(".", onerror=error)):
        with sqlite3.connect("index.db") as connection:
            cursor = connection.cursor()
            insert_query = """
    INSERT INTO Files (name, path, isfile, isdir) 
    VALUES (?, ?, ?, ?);
    """
            for name in dirs + files:
                path = os.path.join(root, name)

                batch = (
                    {
                        "name": name,
                        "path": path,
                        "isfile": os.path.isfile(path),
                        "isdir": os.path.isdir(path),
                    },
                )
        cursor.execute(insert_query, batch)
        connection.commit()


def windows():
    pass


def posix():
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
                scan_files("/home")
        else:
            print("Not a valid answer. Please try again.")


def init_db():
    with sqlite3.connect("index.db") as connection:
        cursor = connection.cursor()

        create_table_query = """
        CREATE TABLE IF NOT EXISTS Files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            path NVARCHAR,
            isfile TEXT NOT NULL,
            isdir TEXT NOT NULL
            
        );
        """

        cursor.execute(create_table_query)

        connection.commit()


def main():
    init_db()
    if check_os() == "nt":
        windows()
    elif check_os() == "posix":
        posix()
    else:
        print(
            "Sorry! Anticloud doesn't support your operating system yet. Please post an issue on the repo with your os and the following log:\n"
            + check_os()
        )


if __name__ == "__main__":
    main()
