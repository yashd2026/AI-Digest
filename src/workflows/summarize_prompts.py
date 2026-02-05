GENAI_SUMMARY_PROMPT = """You are a JSON generator. Output ONLY raw JSON, no explanation, no markdown, no preamble.

Generate a structured technical summary for this news item.

JSON schema (output EXACTLY this structure):
{{
  "bullets": ["point1", "point2", "point3"],
  "why_it_matters": "significance explanation",
  "target_audience": "developer"
}}

Rules:
- bullets: 3-5 concise technical points (1 sentence each)
- why_it_matters: 1-2 sentences on practical impact
- target_audience: ONE of: developer, architect, manager, researcher
- No emojis, no markdown, plain text only
- Start your response with {{ and end with }}

Title: {title}

Body:
{content}"""
