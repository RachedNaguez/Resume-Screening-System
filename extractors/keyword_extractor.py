import json
import re
from pathlib import Path
from typing import Dict, Set


class KeywordExtractor:
    def __init__(self, taxonomy_path: Path):
        with open(taxonomy_path, "r") as f:
            self.skills_taxonomy: Dict = json.load(f)

    def extract_skills(self, text: str) -> Set[str]:
        text_lower = text.lower()
        found_skills = set()

        for category, skills_dict in self.skills_taxonomy.items():
            if category == "experience_indicators":
                continue
            for skill_name, variations in skills_dict.items():
                for variation in variations:
                    pattern = r"\b" + re.escape(variation) + r"\b"
                    if re.search(pattern, text_lower):
                        found_skills.add(skill_name.lower())
                        break

        return found_skills

    def extract_experience(self, text: str) -> Set[str]:
        text_lower = text.lower()
        found = set()
        for skill_name, variations in self.skills_taxonomy.get(
            "experience_indicators", {}
        ).items():
            for variation in variations:
                pattern = r"\b" + re.escape(variation) + r"\b"
                if re.search(pattern, text_lower):
                    found.add(skill_name)
                    break
        return found

    def extract_all(self, text: str) -> Dict[str, Set[str]]:
        return {
            "skills": self.extract_skills(text),
            "experience": self.extract_experience(text),
        }
