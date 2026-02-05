def format_for_telegram(md: str) -> str:
    # Telegram Markdown doesn’t like some characters
    replacements = {
        "_": "\\_",
        "*": "\\*",
        "[": "\\[",
        "]": "\\]",
        "(": "\\(",
        ")": "\\)",
    }

    for k, v in replacements.items():
        md = md.replace(k, v)

    return md
