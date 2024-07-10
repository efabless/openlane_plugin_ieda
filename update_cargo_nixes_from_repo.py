# Copyright 2024 Efabless Corporation
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import os
import sys
import glob
import shutil
import pathlib
import subprocess
from typing import Union


def rimraf(path: Union[str, os.PathLike]):
    try:
        shutil.rmtree(path)
    except NotADirectoryError:
        pathlib.Path(path).unlink(missing_ok=True)
    except FileNotFoundError:
        pass


repo = sys.argv[1]

cargos = glob.glob(os.path.join(repo, "**", "Cargo.toml"), recursive=True)
for cargo_toml in cargos:
    if "tests" in cargo_toml:
        continue
    print(f">> {cargo_toml}")
    workspace = os.path.dirname(cargo_toml)
    workspace_rel = os.path.relpath(workspace, repo)
    tool = os.path.basename(workspace)
    tool_path = os.path.join("nix", tool)

    rimraf(tool_path)
    pathlib.Path(tool_path).mkdir(parents=True, exist_ok=True)

    subprocess.check_call(
        [
            "nix",
            "run",
            "github:cargo2nix/cargo2nix",
            "--",
            "-o",
            "-l",
            "-f",
            f"{tool_path}/Cargo.nix",
            workspace,
        ]
    )

    subprocess.check_call(
        [
            "sed",
            "-e",
            f"s/@TOOL@/{tool}/",
            "-e",
            f"s#@WORKSPACE@#{workspace_rel}#",
            "nix/crate.nix.in",
        ],
        stdout=open(os.path.join(tool_path, "default.nix"), "w"),
    )
