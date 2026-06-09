import json
from typing import Set
from ai.client import get_client, CHAT_MODEL

EXTRACT_SKILLS_PROMPT = """You are a resume parser. Extract all technical and professional skills from the resume text below.

Return ONLY a valid JSON object with this exact structure:
{{"skills": ["skill1", "skill2", ...], "experience_years": <number or null>}}

Rules:
- Include programming languages, frameworks, tools, databases, cloud platforms
- Include soft skills only if explicitly mentioned
- Infer years of experience if mentioned, otherwise null
- Use lowercase for skill names
- Deduplicate similar skills

Resume:
{resume_text}"""


def extract_skills_ai(resume_text: str) -> Set[str]:
    client = get_client()
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You extract structured skill data from resumes. Always return valid JSON.",
            },
            {
                "role": "user",
                "content": EXTRACT_SKILLS_PROMPT.format(
                    resume_text=resume_text[:8000]
                ),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.1,
    )
    data = json.loads(resp.choices[0].message.content)
    return set(data.get("skills", []))


EXTRACT_JD_PROMPT = """Analyze this job description and extract structured requirements.

Return ONLY a valid JSON object with this exact structure:
{{{{
    "required_skills": ["skill1", "skill2", ...],
    "preferred_skills": ["skill3", ...],
    "experience_years": <minimum years or null>,
    "summary": "<one-sentence summary of the role>"
}}}}

Job Description:
{jd_text}"""


def extract_jd_requirements_ai(jd_text: str) -> dict:
    client = get_client()
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You extract structured requirements from job descriptions. Always return valid JSON.",
            },
            {
                "role": "user",
                "content": EXTRACT_JD_PROMPT.format(jd_text=jd_text[:4000]),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.1,
    )
    return json.loads(resp.choices[0].message.content)
