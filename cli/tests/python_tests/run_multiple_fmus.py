"""Exercise multiple FMI2 instances using a packaged UniFMU CLI."""

import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fmpy import extract

from fmu_tests import instantiate_fmi2_instances


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path, help="Path to a UniFMU CLI release ZIP")
    parser.add_argument("--scenario", choices=("same", "distinct", "both"), default="both")
    args = parser.parse_args()

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        with ZipFile(args.archive) as archive:
            executable_name = "unifmu.exe" if os.name == "nt" else "unifmu"
            archive.extract(executable_name, root)
        executable = root / executable_name
        if os.name != "nt":
            executable.chmod(0o755)

        directories = []
        count = 1 if args.scenario == "same" else 2
        for index in range(count):
            fmu_archive = root / f"model_{index}.fmu"
            subprocess.run(
                [str(executable), "generate", "python", str(fmu_archive), "fmi2", "--zipped"],
                check=True,
            )
            directories.append(extract(str(fmu_archive), unzipdir=str(root / f"model_{index}")))

        if args.scenario in ("same", "both"):
            print("Instantiating three instances from one FMU", flush=True)
            instantiate_fmi2_instances([directories[0]] * 3)
        if args.scenario in ("distinct", "both"):
            print("Instantiating two separately generated FMUs", flush=True)
            instantiate_fmi2_instances(directories)


if __name__ == "__main__":
    main()
