from pathlib import Path
import json

from backend.app.analysis import compare
from backend.app.corpus import sample


def snapshot():
    documents = iter(sample())
    _, _, policy = next(documents)

    def rows(lines):
        return [{"section": i, "text": line} for i, line in enumerate(lines, 1)]

    return {title: list(compare(rows(policy), rows(lines))) for title, _, lines in documents}


if __name__ == "__main__":
    data = json.dumps(snapshot(), ensure_ascii=True, indent=2)
    Path("docs/data.js").write_text("const reviews = " + data + ";\n", encoding="utf-8")
