import os

from tinydb import TinyDB


def check_os():
    return os.name


def scan_files(folder):
    os.listdir(folder)


def windows():
    pass


def posix():
    print(scan_files("/home"))


def init_db():
    if "scan.json" not in os.listdir():
        with TinyDB("scan.json", indent=4) as index:
            scan_table = index.table(name="scan")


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
