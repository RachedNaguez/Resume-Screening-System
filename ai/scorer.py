import json
from ai.client import get_client, CHAT_MODEL

SCORE_PROMPT = """You are an expert HR evaluator. Score how well this resume matches the job description.

Resume:
{resume_text}

Job Description:
{jd_text}

Return ONLY a valid JSON object with this exact structure:
{{
    "score": <0-100>,
    "reasoning": "<2-3 sentence explanation of the score>",
    "strengths": ["strength1", "strength2"],
    "gaps": ["gap1", "gap2"],
    "required_match": <0-100>,
    "preferred_match": <0-100>,
    "experience_match": <0-100>
}}

Scoring guidelines:
- required_match: what % of required skills are met
- preferred_match: what % of preferred skills are met
- experience_match: how well experience years/level match
- score: weighted overall (required counts most)
- Be objective — base score only on what the resume explicitly shows"""


def score_resume_ai(resume_text: str, jd_text: str) -> dict:
    client = get_client()
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You evaluate resumes against job descriptions. Always return valid JSON.",
            },
            {
                "role": "user",
                "content": SCORE_PROMPT.format(
                    resume_text=resume_text[:6000], jd_text=jd_text[:3000]
                ),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    return json.loads(resp.choices[0].message.content)
