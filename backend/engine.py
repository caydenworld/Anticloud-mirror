import os

from tinydb import Query, TinyDB


def check_os():
    return os.name


def scan_files(folder):
    for root, dirs, files in os.walk("/home"):
        for dir in dirs:
            with os.scandir(os.path.join(root, dir)) as items:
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
