import json
from datetime import date
from pathlib import Path

def build_digest(entries):
    today = date.today().isoformat()

    digest = {
        "date": today,
        "persona": "GENAI_NEWS",
        "entries": entries
    }

    Path("data").mkdir(exist_ok=True)

    # JSON
    with open(f"data/digest_{today}.json", "w", encoding="utf-8") as f:
        json.dump(digest, f, indent=2)

    # Markdown
    md_lines = [f"# GENAI Daily Digest – {today}\n"]

    for entry in entries:
        md_lines.append(f"## {entry['title']}")
        md_lines.append(entry["summary"])
        md_lines.append(f"[Read more]({entry['url']})\n")

    with open(f"data/digest_{today}.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
