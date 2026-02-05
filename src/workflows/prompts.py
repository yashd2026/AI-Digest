GENAI_NEWS_PROMPT = """You are a JSON generator. Output ONLY raw JSON, no explanation.

Evaluate this tech news for a GENAI digest. Output this exact JSON structure:

{{"relevance_score": 0.8, "topic": "AI/ML", "why_it_matters": "reason", "target_audience": "developer", "decision": "keep"}}

Rules:
- relevance_score: 0.0 to 1.0 (0.5+ = relevant to AI/tech)
- topic: short category (AI, ML, LLM, DevTools, Cloud, etc.)
- decision: "keep" if about AI, ML, tech tools, programming. "drop" only if purely marketing/hiring/spam
- Be lenient - if in doubt, keep it
- Start with {{ end with }}

Title: {title}

Body:
{content}"""
