import json
import re


def _escape_html(s: str) -> str:
    """Escape <, >, & so Telegram HTML doesn't break on entity errors."""
    if not s:
        return ""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _extract_bullets_from_dict(item: dict) -> list[str]:
    """Extract bullet text from a dict item with various key shapes."""
    bullets = []
    # Keys that hold main text
    text = None
    for k in ("text", "description", "skill", "bullet", "bullet1", "bullet2", "bullet3"):
        v = item.get(k)
        if isinstance(v, str) and v.strip():
            text = v.strip()
            bullets.append(text)
    # Keys that hold secondary/context text
    for k in ("value", "matter"):
        v = item.get(k)
        if isinstance(v, str) and v.strip():
            bullets.append(v.strip())
    # Label + value combo
    label = item.get("label")
    if isinstance(label, str) and label.strip():
        val = item.get("value")
        if isinstance(val, str) and val.strip():
            bullets.append(f"{label.strip()}: {val.strip()}")
        elif not text:
            bullets.append(label.strip())
    # Why it matters inline
    for k in ("why_it_matters", "importance", "matter"):
        v = item.get(k)
        if isinstance(v, str) and v.strip() and v not in bullets:
            bullets.append(v.strip())
    return bullets


def _extract_bullets_from_list(arr: list) -> list[str]:
    """Extract bullets from a list of dicts or strings."""
    bullets = []
    for item in arr:
        if isinstance(item, dict):
            bullets.extend(_extract_bullets_from_dict(item))
            # Nested body inside list item
            nested = item.get("body")
            if isinstance(nested, list):
                bullets.extend(_extract_bullets_from_list(nested))
        elif isinstance(item, str) and item.strip():
            bullets.append(item.strip())
    return bullets


# Audience emoji mapping
_AUDIENCE_EMOJI = {
    "developer": "👨‍💻",
    "architect": "🏗️",
    "manager": "📊",
    "researcher": "🔬",
}


def _extract_json_from_text(raw: str) -> str:
    """Extract JSON object from text that may have preamble like 'Here is the JSON:...'"""
    raw = (raw or "").strip()
    if not raw:
        return ""
    
    # Find the start of JSON
    idx = raw.find("{")
    if idx == -1:
        return ""
    
    # Find matching closing brace
    depth = 0
    end_idx = -1
    for i, c in enumerate(raw[idx:], start=idx):
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                end_idx = i
                break
    
    if end_idx != -1:
        return raw[idx : end_idx + 1]
    
    # If no matching close, the JSON is incomplete - add missing braces
    json_str = raw[idx:]
    # Count how many closing braces are missing
    open_count = json_str.count("{")
    close_count = json_str.count("}")
    missing = open_count - close_count
    if missing > 0:
        json_str = json_str + ("}" * missing)
    return json_str


def _parse_structured_summary(raw: str) -> dict | None:
    """
    Try to parse the new structured JSON format:
    { "bullets": [...], "why_it_matters": "...", "target_audience": "..." }
    Returns dict with keys: bullets, why_it_matters, target_audience or None if not in that format.
    """
    json_str = _extract_json_from_text(raw)
    if not json_str:
        return None
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    # Check for new structured format
    bullets = data.get("bullets")
    if isinstance(bullets, list) and all(isinstance(b, str) for b in bullets):
        return {
            "bullets": [b.strip() for b in bullets if b.strip()],
            "why_it_matters": (data.get("why_it_matters") or "").strip(),
            "target_audience": (data.get("target_audience") or "").strip().lower(),
        }
    return None


def _extract_bullets_from_summary(raw: str) -> list[str]:
    """
    Parse summary content into a list of plain-text bullet lines.
    Handles many JSON shapes returned by LLMs: body[], bullet_points[], points[], summary[], etc.
    """
    raw = (raw or "").strip()
    if not raw:
        return []

    bullets: list[str] = []

    # Extract JSON from text (handles preamble like "Here is the JSON:...")
    json_str = _extract_json_from_text(raw)
    if json_str:
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError:
            return _plain_text_to_bullets(raw)

        # Normalize: if top-level is a list, wrap it
        if isinstance(data, list):
            data = {"items": data}
        if not isinstance(data, dict):
            return _plain_text_to_bullets(raw)

        # Unwrap common top-level keys: "summary", "digest", "Agent Skills", or first dict value
        obj = (
            data.get("summary")
            or data.get("digest")
            or data.get("Agent Skills")
        )
        if obj is None and len(data) == 1:
            first = next(iter(data.values()), None)
            if isinstance(first, (dict, list)):
                obj = first
        obj = obj if obj is not None else data

        # If obj is a list, extract from it directly
        if isinstance(obj, list):
            bullets.extend(_extract_bullets_from_list(obj))
        elif isinstance(obj, dict):
            # Try known array keys
            for key in ("body", "bullet_points", "points", "items", "summary", "bullets"):
                arr = obj.get(key)
                if isinstance(arr, list):
                    bullets.extend(_extract_bullets_from_list(arr))
            # Top-level why_it_matters
            for wk in ("why_it_matters", "whyItMatters", "why-it-matters"):
                why = obj.get(wk)
                if isinstance(why, str) and why.strip():
                    bullets.append(why.strip())
                elif isinstance(why, dict):
                    wt = why.get("text") or why.get("value")
                    if isinstance(wt, str) and wt.strip():
                        bullets.append(wt.strip())

        if bullets:
            return bullets
        # Parsed but no known shape
        return []

    return _plain_text_to_bullets(raw)


def _is_json_junk(line: str) -> bool:
    """True if line is only JSON punctuation/structure and should never be shown as a bullet."""
    s = line.strip()
    if not s:
        return True
    # Single or combined JSON tokens
    if s in ("{", "}", "[", "]", ",", "},", "],"):
        return True
    # Only braces, brackets, commas, whitespace
    if re.match(r"^[\s\[\]{},]*$", s):
        return True
    # Looks like a JSON key line: "key": or "key": value
    if re.match(r'^\s*"[^"]*"\s*:\s*', s):
        return True
    # Starts with { or [
    if s.startswith("{") or s.startswith("["):
        return True
    return False


def _plain_text_to_bullets(text: str) -> list[str]:
    """Turn plain text into bullet lines; skip JSON structure and junk."""
    bullets = []
    for line in text.split("\n"):
        line = line.strip("• \t").strip()
        if not line or _is_json_junk(line):
            continue
        # Unquote JSON string values
        if line.startswith('"') and line.endswith('"'):
            line = line[1:-1].replace('\\"', '"')
        if line and not _is_json_junk(line):
            bullets.append(line)
    return bullets


def build_telegram_message(digest: dict) -> str:
    """
    Build a clean, human-readable Telegram message. Parses JSON summaries
    into structured format with bullets, why it matters, and target audience.
    Entries with no extracted content are skipped entirely.
    """
    sep = "────────────────────"
    parts = []

    parts.append(f"<b>🧠 GENAI Daily Digest</b> — {digest.get('date', '')}")
    parts.append(sep)
    parts.append("")

    seen_titles: set[str] = set()
    count = 0

    for entry in digest.get("entries", []):
        title = str(entry.get("title") or "").strip()
        title_key = title.lower()

        # Dedupe by title (in case digest has duplicates)
        if title_key in seen_titles:
            continue
        seen_titles.add(title_key)

        summary_raw = entry.get("summary") or ""

        # Try new structured format first
        structured = _parse_structured_summary(summary_raw)

        if structured and structured.get("bullets"):
            # New structured format with bullets, why_it_matters, target_audience
            audience = structured.get("target_audience", "")
            audience_emoji = _AUDIENCE_EMOJI.get(audience, "")
            audience_label = audience.capitalize() if audience else ""

            parts.append(f"<b>🔹 {_escape_html(title)}</b>")
            if audience_label:
                parts.append(f"<i>{audience_emoji} For {audience_label}s</i>")
            parts.append("")

            # Technical bullets
            for b in structured["bullets"]:
                if b:
                    parts.append(f"• {_escape_html(b)}")

            # Why it matters
            why = structured.get("why_it_matters", "").strip()
            if why:
                parts.append("")
                parts.append(f"<b>💡 Why it matters:</b> {_escape_html(why)}")

        else:
            # Fallback to legacy extraction
            bullets = _extract_bullets_from_summary(summary_raw)
            if not bullets:
                continue

            parts.append(f"<b>🔹 {_escape_html(title)}</b>")
            for b in bullets:
                if b:
                    parts.append(f"• {_escape_html(b)}")

        url = (entry.get("url") or "").strip()
        if url:
            parts.append("")
            parts.append(f'<a href="{url}">🔗 Read more</a>')

        parts.append("")
        parts.append(sep)
        parts.append("")
        count += 1

    if count == 0:
        parts.append("No items in today's digest.")

    return "\n".join(parts).strip()
