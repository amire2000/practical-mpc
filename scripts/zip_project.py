"""Package development files using the root .gitignore rules."""

import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    """Create outputs/practical-mpc-source.zip from the project files."""
    root = Path(__file__).resolve().parents[1]
    output = root / "outputs"
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output) as temporary:
        temp = Path(temporary)
        git_dir = temp / "git"
        subprocess.run(["git", "init", "--quiet", str(git_dir)], check=True)
        paths = subprocess.check_output(
            [
                "git", f"--git-dir={git_dir / '.git'}", f"--work-tree={root}",
                "ls-files", "--others", f"--exclude-from={root / '.gitignore'}", "-z",
            ],
            cwd=root,
        )
        archive = temp / "practical-mpc-source.zip"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
            for name in paths.split(b"\0"):
                if name:
                    path = Path(os.fsdecode(name))
                    zipped.write(root / path, path.as_posix())
        archive.replace(output / "practical-mpc-source.zip")
    print("Created outputs/practical-mpc-source.zip")


if __name__ == "__main__":
    main()
