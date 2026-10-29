"""Check a lesson card against the reading budget.

    lab py LearningProgress/_shared/lesson_stats.py 03-actuators-pd-and-bam/lessons/L01-step-response/LESSON.md
    lab py LearningProgress/_shared/lesson_stats.py --all   # every LESSON.md, including examples/

Counts the words a learner must read: prose outside code blocks, <details> blocks,
images and HTML comments. Budget: 200 words per lesson card (TEACHING_RULES.md).
Exit code 1 if any card is over budget.
"""

import re
import sys
from pathlib import Path

BUDGET = 200
ROOT = Path(__file__).resolve().parents[1]  # LearningProgress; paths are relative to it
EXAMPLES = ROOT.parent / "examples"


def reading_words(text: str) -> int:
    text = re.sub(r"<details>.*?</details>", " ", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"[#>*|`_\-]+", " ", text)
    return len(re.findall(r"[A-Za-z0-9][\w'’.,%°/+=-]*", text))


def main() -> int:
    args = sys.argv[1:]
    paths = sorted([*ROOT.glob("*/lessons/*/LESSON.md"), *EXAMPLES.glob("*/lessons/*/LESSON.md")]) if args == ["--all"] else [ROOT / a for a in args]
    if not paths:
        print(__doc__)
        return 2
    over = 0
    for path in paths:
        n = reading_words(path.read_text(encoding="utf-8"))
        flag = "OK  " if n <= BUDGET else "OVER"
        over += n > BUDGET
        print(f"{flag} {n:5d} words  {path.relative_to(ROOT.parent).as_posix()}")
    print(f"\nBudget {BUDGET} words of prose per card (code, <details>, images excluded).")
    return 1 if over else 0


if __name__ == "__main__":
    raise SystemExit(main())
