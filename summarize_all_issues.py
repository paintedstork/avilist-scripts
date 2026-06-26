from pathlib import Path
import subprocess

for mdfile in sorted(Path("issues").glob("*.md")):

    print(mdfile.name)

    subprocess.run(
        [
            "python",
            "summarize_one_issue.py",
            str(mdfile)
        ],
        check=True
    )