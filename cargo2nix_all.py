import os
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


repo = "/Users/donn/efabless/iEDA"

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

    # subprocess.check_call(
    #     [
    #         "sed",
    #         "-i",
    #         "",
    #         "-e",
    #         f's#workspaceSrc + /Cargo.lock#"${{workspaceSrc}}/Cargo.lock"#',
    #         f"{tool}/Cargo.nix",
    #     ]
    # )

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

    # shutil.copyfile(
    #     os.path.join(workspace, "Cargo.lock"), os.path.join(tool, "Cargo.lock")
    # )

    # shutil.copyfile(
    #     os.path.join(workspace, "Cargo.toml"), os.path.join(tool, "Cargo.toml")
    # )
