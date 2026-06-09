import re
from typing import Set, Tuple


class JDParser:
    def parse(self, jd_text: str) -> Tuple[Set[str], Set[str], Set[str]]:
        required_skills = self._extract_section(jd_text, "required skills", "preferred skills")
        preferred_skills = self._extract_section(jd_text, "preferred skills", "experience")
        experience_keywords = self._extract_experience(jd_text)
        return required_skills, preferred_skills, experience_keywords

    def _extract_section(self, text: str, start_marker: str, end_marker: str) -> Set[str]:
        text_lower = text.lower()
        start_idx = text_lower.find(start_marker)
        if start_idx == -1:
            return set()
        end_idx = text_lower.find(end_marker, start_idx + len(start_marker))
        if end_idx == -1:
            section = text_lower[start_idx:]
        else:
            section = text_lower[start_idx:end_idx]
        items = set()
        for line in section.split("\n"):
            line = line.strip().strip("-").strip("*").strip()
            if not line:
                continue
            if any(x in line for x in [start_marker, end_marker, ":"]):
                continue
            items.add(line)
        return items

    def _extract_experience(self, text: str) -> Set[str]:
        years_pattern = r"(\d+)\+?\s*years?\s*(?:of\s+)?experience"
        matches = re.findall(years_pattern, text.lower())
        keywords = set()
        for years in matches:
            keywords.add(f"{years}_years_experience")
        if re.search(r"experience\s+(building|developing|working|with)", text.lower()):
            keywords.add("experience_indicator")
        return keywords
