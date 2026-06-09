import sys
import argparse
from pathlib import Path
from parsers.resume_parser import ResumeParser
from parsers.jd_parser import JDParser
from extractors.keyword_extractor import KeywordExtractor
from matcher.scorer import Scorer
from ai.skill_extractor import extract_skills_ai, extract_jd_requirements_ai
from ai.scorer import score_resume_ai
from ai.embedder import rank_resumes_by_semantic

CONFIG_PATH = Path("data/config.json")
TAXONOMY_PATH = Path("data/skills_taxonomy.json")
INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")


def main():
    parser = argparse.ArgumentParser(description="Resume Screening System")
    parser.add_argument("--ai", action="store_true", help="Enable AI enhancement via Groq")
    args = parser.parse_args()

    jd_text = input("Paste the job description (press Enter twice to finish):\n")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    jd_text = jd_text + "\n" + "\n".join(lines)

    resume_parser = ResumeParser()
    scorer = Scorer(CONFIG_PATH)

    if args.ai:
        print("Using AI enhancement (Groq)...")
        jd_data = extract_jd_requirements_ai(jd_text)
        required_skills = set(jd_data.get("required_skills", []))
        preferred_skills = set(jd_data.get("preferred_skills", []))
        experience_keywords = set()
        if jd_data.get("experience_years"):
            experience_keywords.add(f"{jd_data['experience_years']}_years_experience")
        print(f"  JD Summary: {jd_data.get('summary', '')}")
    else:
        jd_parser = JDParser()
        extractor = KeywordExtractor(TAXONOMY_PATH)
        required_skills, preferred_skills, experience_keywords = jd_parser.parse(jd_text)

    if not INPUT_DIR.exists():
        print(f"Input directory '{INPUT_DIR}' not found. Creating it.")
        INPUT_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Place resume files in '{INPUT_DIR}/' and run again.")
        return

    resumes = resume_parser.parse_all(INPUT_DIR)
    if not resumes:
        print(f"No supported resume files found in '{INPUT_DIR}/'.")
        return

    results = []
    if args.ai:
        semantic_rankings = rank_resumes_by_semantic(resumes, jd_text)
        print("  Semantic similarity computed.\n")

        for filename, text in resumes.items():
            ai_result = score_resume_ai(text, jd_text)
            score = ai_result.get("score", 0)
            sim_score = next(s for n, s in semantic_rankings if n == filename)
            breakdown = {
                "required_skills_matched": set(),
                "preferred_skills_matched": set(),
                "experience_matched": set(),
                "all_skills_matched": set(ai_result.get("strengths", [])),
                "required_score": ai_result.get("required_match", 0),
                "preferred_score": ai_result.get("preferred_match", 0),
                "experience_score": ai_result.get("experience_match", 0),
                "keyword_score": 0,
                "final_score": score,
                "ai_reasoning": ai_result.get("reasoning", ""),
                "ai_strengths": ai_result.get("strengths", []),
                "ai_gaps": ai_result.get("gaps", []),
                "semantic_similarity": sim_score,
            }
            results.append((filename, score, breakdown))
    else:
        extractor = KeywordExtractor(TAXONOMY_PATH)
        for filename, text in resumes.items():
            extracted = extractor.extract_all(text)
            score, breakdown = scorer.score(
                resume_skills=extracted["skills"],
                resume_experience=extracted["experience"],
                required_skills=required_skills,
                preferred_skills=preferred_skills,
                experience_keywords=experience_keywords,
            )
            results.append((filename, score, breakdown))

    ranked = scorer.rank_candidates(results)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_lines = []
    output_lines.append("=" * 60)
    output_lines.append("SCREENING RESULTS")
    output_lines.append("=" * 60)
    for rank, name, score, breakdown in ranked:
        matched = ", ".join(
            sorted(
                breakdown.get("required_skills_matched", set())
                | breakdown.get("preferred_skills_matched", set())
                or breakdown.get("all_skills_matched", set())
            )
        ) or "none"
        line = f"Rank #{rank}: {name} | Score: {score}/100 | Matched: {matched}"
        output_lines.append(line)
        print(line)

        if "ai_reasoning" in breakdown and breakdown["ai_reasoning"]:
            print(f"  Reasoning: {breakdown['ai_reasoning']}")
        if "semantic_similarity" in breakdown:
            print(f"  Semantic Match: {breakdown['semantic_similarity']}%")
        print()

    output_path = OUTPUT_DIR / "results.txt"
    output_path.write_text("\n".join(output_lines), encoding="utf-8")
    print(f"Results saved to {output_path}")


if __name__ == "__main__":
    main()
