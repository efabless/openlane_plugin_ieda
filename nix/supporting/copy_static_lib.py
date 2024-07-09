import os
import sys
import shutil
import pathlib
import subprocess

_, src, dst = sys.argv

dst_dir = os.path.dirname(dst)

pathlib.Path(dst_dir).mkdir(parents=True, exist_ok=True)

shutil.copyfile(src, dst)

subprocess.check_call([
    "ls",
    "-lah",
    dst_dir
])
