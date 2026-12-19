"""Run fact1 on the bundled example files:  python examples/run_example.py"""
from pathlib import Path

from fact1 import check

here = Path(__file__).parent
source = (here / "article.txt").read_text()
for name in ("derived_headline.txt", "derived_social.txt"):
    report = check(source, (here / name).read_text(), fmt=name.split("_")[1].split(".")[0])
    print(f"=== {name} ===")
    print(report.to_text())
