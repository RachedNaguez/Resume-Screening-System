import os
import streamlit as st
import tempfile
from pathlib import Path
from dotenv import load_dotenv
from parsers.resume_parser import ResumeParser
from parsers.jd_parser import JDParser
from extractors.keyword_extractor import KeywordExtractor
from matcher.scorer import Scorer

load_dotenv()

CONFIG_PATH = Path("data/config.json")
TAXONOMY_PATH = Path("data/skills_taxonomy.json")

st.set_page_config(
    page_title="Resume Screening System",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    * { font-family: 'Inter', -apple-system, sans-serif; }
    .stApp { background: #0a0a0b; }

    .main-header {
        font-size: 1.75rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #f0f0f0, #888);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.25rem;
    }
    .sub-header {
        color: #555;
        font-size: 0.9rem;
        font-weight: 400;
        margin-bottom: 2rem;
    }

    .stat-box {
        background: #111;
        border: 1px solid #1e1e1e;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        text-align: center;
    }
    .stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #fff;
        line-height: 1.2;
    }
    .stat-label {
        font-size: 0.75rem;
        color: #555;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.2rem;
    }

    .card {
        background: #111;
        border: 1px solid #1e1e1e;
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 0.75rem;
        transition: border-color 0.2s;
    }
    .card:hover { border-color: #333; }

    .rank-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 26px;
        height: 26px;
        background: #fff;
        color: #000;
        font-weight: 700;
        font-size: 0.75rem;
        border-radius: 8px;
        margin-right: 0.6rem;
        flex-shrink: 0;
    }
    .candidate-name {
        font-weight: 600;
        font-size: 0.95rem;
        color: #eee;
    }
    .score-big {
        font-size: 1.6rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        line-height: 1;
    }
    .score-label {
        font-size: 0.65rem;
        color: #555;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .tag {
        display: inline-block;
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        font-size: 0.75rem;
        color: #aaa;
        margin: 0.15rem 0.15rem 0.15rem 0;
    }
    .tag.highlight {
        background: #fff;
        border-color: #fff;
        color: #000;
        font-weight: 500;
    }

    .section-title {
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #555;
        margin-bottom: 0.75rem;
    }

    .stTextArea textarea {
        background: #111 !important;
        border: 1px solid #1e1e1e !important;
        border-radius: 12px !important;
        color: #e0e0e0 !important;
        font-size: 0.85rem !important;
    }
    .stTextArea textarea:focus {
        border-color: #444 !important;
    }

    .stFileUploader > div {
        background: #111 !important;
        border: 1px dashed #2a2a2a !important;
        border-radius: 12px !important;
        padding: 2rem 1rem !important;
    }
    .stFileUploader > div:hover {
        border-color: #444 !important;
    }

    div[data-testid="stForm"] { border: none !important; padding: 0 !important; }
    .stButton button {
        background: #fff !important;
        color: #000 !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        height: 44px !important;
        font-size: 0.9rem !important;
        border: none !important;
        transition: opacity 0.2s;
    }
    .stButton button:hover { opacity: 0.85; }

    .stProgress > div > div > div > div {
        background: #fff !important;
    }
    .stProgress > div > div {
        background: #1e1e1e !important;
        border-radius: 99px !important;
        height: 6px !important;
    }

    .stExpander details {
        background: #0d0d0d;
        border: 1px solid #1a1a1a;
        border-radius: 10px;
    }
    .stExpander summary {
        font-size: 0.8rem;
        font-weight: 500;
        color: #777;
    }

    hr { border-color: #1a1a1a !important; }

    .stAlert {
        background: #0d1a0d !important;
        border: 1px solid #1a3a1a !important;
        color: #8bc88b !important;
        border-radius: 10px !important;
    }
    .stAlert[data-baseweb="alert"] > div:first-child { display: none; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">Resume Screening</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Upload résumés and a job description to rank candidates.</div>', unsafe_allow_html=True)

has_api_key = bool(os.getenv("GROQ_API_KEY"))

stats_cols = st.columns(3)
with stats_cols[0]:
    st.markdown("<div class='stat-box'><div class='stat-value'>60+</div><div class='stat-label'>Skills Indexed</div></div>", unsafe_allow_html=True)
with stats_cols[1]:
    st.markdown("<div class='stat-box'><div class='stat-value'>PDF · DOCX · TXT</div><div class='stat-label'>Supported Formats</div></div>", unsafe_allow_html=True)
with stats_cols[2]:
    st.markdown("<div class='stat-box'><div class='stat-value'>4-Factor</div><div class='stat-label'>Scoring Model</div></div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

input_cols = st.columns([3, 2], gap="large")

with input_cols[0]:
    st.markdown('<div class="section-title">Job Description</div>', unsafe_allow_html=True)
    jd_text = st.text_area(
        label="Job Description",
        height=240,
        placeholder="Paste the job description here...",
        label_visibility="collapsed",
    )

with input_cols[1]:
    st.markdown('<div class="section-title">Résumés</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        label="Résumés",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

use_enhanced = st.toggle("Enhanced matching", value=False,
                         help="Uses AI for deeper semantic analysis.")

if use_enhanced and not has_api_key:
    st.text_input("API Key", type="password",
                  help="Set GROQ_API_KEY in .env file.",
                  label_visibility="collapsed")

run = st.button("Screen Candidates", type="primary", use_container_width=True)

if run:
    if not jd_text.strip():
        st.error("Paste a job description.")
    elif not uploaded_files:
        st.error("Upload at least one résumé.")
    elif use_enhanced and not has_api_key and not locals().get("api_key"):
        st.error("API key required for enhanced mode.")
    else:
        with st.spinner("Processing résumés..."):
            resume_parser = ResumeParser()
            scorer = Scorer(CONFIG_PATH)

            if use_enhanced:
                from ai.skill_extractor import extract_jd_requirements_ai
                from ai.scorer import score_resume_ai
                from ai.embedder import rank_resumes_by_semantic
                jd_data = extract_jd_requirements_ai(jd_text)
                required_skills = set(jd_data.get("required_skills", []))
                preferred_skills = set(jd_data.get("preferred_skills", []))
                experience_keywords = set()
                if jd_data.get("experience_years"):
                    experience_keywords.add(f"{jd_data['experience_years']}_years_experience")
            else:
                jd_parser = JDParser()
                required_skills, preferred_skills, experience_keywords = jd_parser.parse(jd_text)

            results = []
            resume_texts = {}
            with tempfile.TemporaryDirectory() as tmpdir:
                for uploaded_file in uploaded_files:
                    tmp_path = Path(tmpdir) / uploaded_file.name
                    tmp_path.write_bytes(uploaded_file.getvalue())
                    text = resume_parser.parse(tmp_path)
                    resume_texts[uploaded_file.name] = text

                if use_enhanced:
                    semantic_rankings = rank_resumes_by_semantic(resume_texts, jd_text)
                    for name, text in resume_texts.items():
                        ai_result = score_resume_ai(text, jd_text)
                        score = ai_result.get("score", 0)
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
                        }
                        sim_score = next(s for n, s in semantic_rankings if n == name)
                        breakdown["semantic_similarity"] = sim_score
                        results.append((name, score, breakdown))
                else:
                    extractor = KeywordExtractor(TAXONOMY_PATH)
                    for name, text in resume_texts.items():
                        extracted = extractor.extract_all(text)
                        score, breakdown = scorer.score(
                            resume_skills=extracted["skills"],
                            resume_experience=extracted["experience"],
                            required_skills=required_skills,
                            preferred_skills=preferred_skills,
                            experience_keywords=experience_keywords,
                        )
                        results.append((name, score, breakdown))

            ranked = scorer.rank_candidates(results)

        st.success(f"Screened {len(ranked)} candidate{'s' if len(ranked) != 1 else ''}.")
        st.divider()

        results_cols = st.columns([1, 1])

        with results_cols[0]:
            st.markdown('<div class="section-title">Requirements</div>', unsafe_allow_html=True)
            st.markdown(
                "<div class='card'>"
                + ("".join(f"<span class='tag highlight'>{s}</span>" for s in sorted(required_skills)) or "<span style='color:#555'>None identified</span>")
                + "</div>",
                unsafe_allow_html=True,
            )
            if preferred_skills:
                st.markdown('<div style="margin-top:-0.25rem"></div>', unsafe_allow_html=True)
                st.markdown(
                    "<div class='card' style='padding:0.75rem 1.25rem'>"
                    + "".join(f"<span class='tag'>{s}</span>" for s in sorted(preferred_skills))
                    + "</div>",
                    unsafe_allow_html=True,
                )
            if experience_keywords:
                st.markdown(
                    "<div class='card' style='padding:0.6rem 1.25rem'>"
                    + "".join(f"<span class='tag'>{s}</span>" for s in sorted(experience_keywords))
                    + "</div>",
                    unsafe_allow_html=True,
                )

        with results_cols[1]:
            st.markdown('<div class="section-title">Rankings</div>', unsafe_allow_html=True)
            for rank, name, score, breakdown in ranked:
                all_matched = (
                    breakdown.get("required_skills_matched", set())
                    | breakdown.get("preferred_skills_matched", set())
                    or breakdown.get("all_skills_matched", set())
                )
                matched_str = ", ".join(sorted(all_matched)) if all_matched else "none"

                st.markdown(f"""
                <div class='card'>
                    <div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:0.6rem'>
                        <div style='display:flex;align-items:center'>
                            <span class='rank-badge'>{rank}</span>
                            <span class='candidate-name'>{name}</span>
                        </div>
                        <div style='text-align:right'>
                            <div class='score-big'>{score:.0f}</div>
                            <div class='score-label'>/ 100</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

                st.progress(score / 100)

                if all_matched:
                    tags = "".join(f"<span class='tag'>{s}</span>" for s in sorted(all_matched)[:10])
                    if len(all_matched) > 10:
                        tags += f" <span class='tag'>+{len(all_matched) - 10}</span>"
                    st.markdown(f"<div style='margin-top:0.5rem'>{tags}</div>", unsafe_allow_html=True)

                if "semantic_similarity" in breakdown:
                    st.markdown(f"<div style='color:#555;font-size:0.75rem;margin-top:0.3rem'>Semantic match: {breakdown['semantic_similarity']:.0f}%</div>", unsafe_allow_html=True)

                with st.expander("Breakdown"):
                    st.markdown(f"""
                    <div style='font-size:0.85rem;color:#aaa;line-height:1.8'>
                        <div>Required skills — <strong>{breakdown.get('required_score', 0)}%</strong></div>
                        <div>Preferred skills — <strong>{breakdown.get('preferred_score', 0)}%</strong></div>
                        <div>Experience — <strong>{breakdown.get('experience_score', 0)}%</strong></div>
                        <div>Keywords — <strong>{breakdown.get('keyword_score', 0)}%</strong></div>
                    </div>
                    """, unsafe_allow_html=True)

                if breakdown.get("ai_reasoning"):
                    with st.expander("Assessment"):
                        st.markdown(f"<div style='color:#aaa;font-size:0.85rem;line-height:1.7'>{breakdown['ai_reasoning']}</div>", unsafe_allow_html=True)
                        if breakdown.get("ai_strengths"):
                            st.markdown("**Strengths**")
                            for s in breakdown["ai_strengths"]:
                                st.markdown(f"- {s}")
                        if breakdown.get("ai_gaps"):
                            st.markdown("**Gaps**")
                            for g in breakdown["ai_gaps"]:
                                st.markdown(f"- {g}")

                st.markdown("</div>", unsafe_allow_html=True)
