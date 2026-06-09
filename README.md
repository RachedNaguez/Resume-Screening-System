# Resume Screening System

Automate the evaluation of résumés using a pure Python pipeline. Parses PDF, DOCX, and TXT files, extracts skills against a predefined taxonomy, and ranks candidates with a weighted scoring algorithm.

## Scoring Formula

| Component          | Weight | Rationale                      |
|--------------------|--------|--------------------------------|
| Required Skills    | 50%    | Essential technical needs      |
| Preferred Skills   | 25%    | Competitive differentiators    |
| Experience         | 15%    | Professional depth             |
| Keywords           | 10%    | Domain familiarity             |

**Total Score = (Required × 0.50) + (Preferred × 0.25) + (Experience × 0.15) + (Keywords × 0.10)**

## Project Structure

```
resume_screening_system/
├── app.py                          # Streamlit web interface
├── main.py                         # Command-line interface
├── ai/                             # AI-enhanced modules (optional)
│   ├── client.py                   # Groq LLM client setup
│   ├── skill_extractor.py          # LLM-based skill extraction
│   ├── scorer.py                   # AI scoring with explanations
│   └── embedder.py                 # Semantic similarity matching
├── parsers/
│   ├── resume_parser.py            # PDF / DOCX / TXT text extraction
│   └── jd_parser.py                # Job description parsing
├── extractors/
│   └── keyword_extractor.py        # Skills and experience extraction
├── matcher/
│   └── scorer.py                   # Weighted scoring algorithm
├── data/
│   ├── config.json                 # Scoring weights
│   └── skills_taxonomy.json        # Skills database (60+ skills, 6 categories)
├── input/                          # Place résumés here for CLI mode
├── output/                         # Screening results (git-ignored)
├── .env.example                    # API key template
├── .streamlit/config.toml          # Streamlit config (file watcher disabled)
└── README.md
```

## Setup

```bash
uv sync
```

## Usage

### Web interface (Streamlit)

```bash
uv run streamlit run app.py
```

Or directly:

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. Paste a job description, upload résumé files (PDF/DOCX/TXT), and click **Screen Resumes**.

Toggle **Enable AI enhancement** and enter your Groq API key to use LLM-powered extraction and scoring.

### Command-line interface

```bash
uv run python main.py
```

Or directly:

```bash
python main.py
```

1. Paste the job description and press Enter twice.
2. Place résumé files in the `input/` folder before running.
3. Results are printed to the console and saved to `output/results.txt`.

For AI-enhanced mode:

```bash
uv run python main.py --ai
```

### Sample job description

```
We are hiring a Data Scientist with strong machine learning expertise.

Required Skills:
- Python
- Machine Learning
- SQL
- Pandas

Preferred Skills:
- TensorFlow
- PyTorch
- AWS

Experience:
- 2+ years of experience in data science
- Experience with NLP or computer vision
```

### Sample output

```
============================================================
SCREENING RESULTS
============================================================
Rank #1: carol_davis.txt   | Score: 72.5/100 | Matched: aws, pandas, python, sql
Rank #2: alice_johnson.txt | Score: 37.5/100 | Matched: aws, python, sql
Rank #3: bob_smith.txt     | Score: 10.0/100 | Matched: none
```

## How It Works

### Standard mode (rule-based)

1. **Resume Parser** — extracts raw text from PDF, DOCX, and TXT files.
2. **JD Parser** — identifies required skills, preferred skills, and experience indicators from the job description.
3. **Keyword Extractor** — matches résumé text against a skills taxonomy using word-boundary regex to avoid partial matches (e.g. "Java" won't match "JavaScript").
4. **Scorer** — applies the weighted formula and ranks candidates by total score.

### AI-enhanced mode (Groq + embeddings)

When `--ai` flag or toggle is enabled, the system upgrades to:

1. **LLM Skill Extraction** — uses Groq (`llama-3.3-70b-versatile`) to extract skills and JD requirements with structured JSON output, catching synonyms and implicit qualifications that regex misses.
2. **Semantic Matching** — uses `sentence-transformers` (`all-MiniLM-L6-v2`) to compute cosine similarity between resume text and job description, capturing topical relevance beyond keyword overlap.
3. **AI Scoring + Explanation** — the LLM evaluates each resume against the JD and returns:
   - A 0-100 score with component breakdowns
   - Written reasoning explaining the score
   - Identified strengths and gaps
   - Semantic similarity percentage

## Setup (AI mode)

1. Copy `.env.example` to `.env` and add your Groq API key:
   ```bash
   cp .env.example .env
   # Edit .env with your key: GROQ_API_KEY=gsk_your_key
   ```
2. Get a free API key at [console.groq.com/keys](https://console.groq.com/keys) (Groq offers free credits).

## Dependencies

Base:
- PyPDF2 — PDF text extraction
- python-docx — DOCX text extraction
- streamlit — web interface
- pandas — data handling

AI:
- groq — Groq API client (LLM inference)
- sentence-transformers — local embeddings for semantic similarity
- python-dotenv — environment variable loading
- numpy — numerical operations
