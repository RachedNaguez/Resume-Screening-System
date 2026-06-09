import json
from pathlib import Path
from typing import Dict, Set, List, Tuple


class Scorer:
    def __init__(self, config_path: Path):
        with open(config_path, "r") as f:
            self.config = json.load(f)
        self.weights = self.config["weights"]

    def score(
        self,
        resume_skills: Set[str],
        resume_experience: Set[str],
        required_skills: Set[str],
        preferred_skills: Set[str],
        experience_keywords: Set[str],
    ) -> Tuple[float, Dict]:
        skills_matched = resume_skills

        req_matched = required_skills & skills_matched
        pref_matched = preferred_skills & skills_matched
        exp_matched = resume_experience & experience_keywords

        total_req = len(required_skills) if required_skills else 1
        total_pref = len(preferred_skills) if preferred_skills else 1
        total_exp = len(experience_keywords) if experience_keywords else 1

        req_score = (len(req_matched) / total_req) * 100
        pref_score = (len(pref_matched) / total_pref) * 100
        exp_score = (len(exp_matched) / total_exp) * 100
        kw_score = min(len(skills_matched) * 10, 100)

        final = (
            req_score * self.weights["required_skills"]
            + pref_score * self.weights["preferred_skills"]
            + exp_score * self.weights["experience"]
            + kw_score * self.weights["keywords"]
        )

        breakdown = {
            "required_skills_matched": req_matched,
            "preferred_skills_matched": pref_matched,
            "experience_matched": exp_matched,
            "all_skills_matched": skills_matched,
            "required_score": round(req_score, 2),
            "preferred_score": round(pref_score, 2),
            "experience_score": round(exp_score, 2),
            "keyword_score": round(kw_score, 2),
            "final_score": round(final, 2),
        }

        return round(final, 2), breakdown

    def rank_candidates(
        self,
        results: List[Tuple[str, float, Dict]],
    ) -> List[Tuple[int, str, float, Dict]]:
        sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
        return [
            (rank + 1, name, score, breakdown)
            for rank, (name, score, breakdown) in enumerate(sorted_results)
        ]
