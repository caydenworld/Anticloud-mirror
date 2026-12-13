import os
import shutil
from pathlib import Path


def upload(command: str):
    path1, ext = os.path.splitext(command.strip().removeprefix("upload "))
    path1 = Path(path1 + ext)
    ext = ext.removeprefix(".")
    if path1.exists():
        os.makedirs(f"{Path.home()}/Anticloud-Auto-Sort/{ext}", exist_ok=True)
        shutil.move(
            path1, f"{Path.home()}/Anticloud-Auto-Sort/{ext}/{os.path.basename(path1)}"
        )
    else:
        print("That files doesn't exist.")
