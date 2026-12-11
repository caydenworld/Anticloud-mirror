import os

from tinydb import Query, TinyDB


def check_os():
    return os.name


def scan_files(folder):
    with os.scandir(folder) as items:
        for item in items:
            db.insert(
                {
                    "name": item.name,
                    "path": item.path,
                    "is_file": item.is_file(),
                    "is_dir": item.is_dir(),
                }
            )


def windows():
    pass


def posix():
    print(scan_files("/home"))
    print(os.getcwd())


def init_db():
    global db
    global file
    db = TinyDB("scan.json")
    file = Query()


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
