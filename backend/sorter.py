import os
import shutil
from pathlib import Path


def upload(command: str):
    path1 = Path(command.strip().removeprefix("upload "))
    if path1.exists():
        shutil.move(
            path1, f"{Path.home()}/Anticloud-Auto-Sort/{os.path.basename(path1)}"
        )
    else:
        print("That files doesn't exist.")


def sort():
    pass
