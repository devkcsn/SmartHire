# ATS Resume Scorer — Real-Time NLP Resume Ranking

AI-powered ATS (Applicant Tracking System) resume scoring using TF-IDF, spaCy NER, and scikit-learn. Upload a resume and paste a job description to get an instant match score with detailed skill analysis.

## 🏗️ Architecture

```
Node.js Backend (:5000) ──→ Flask NLP Service (:5001)
         │                          │
    Serves Web UI            ├── PDF Parser (PyMuPDF)
    Proxies API calls        ├── NER Engine (spaCy)
                             ├── TF-IDF Scorer (scikit-learn)
                             └── Skill Matcher (500+ skills)
```

## 🚀 Quick Start

### 1. Start the NLP Service (Terminal 1)
```bash
cd nlp-service
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python app.py
```

### 2. Start the Web Backend (Terminal 2)
```bash
cd backend
npm install
node server.js
```

### 3. Open the App
Open **http://localhost:5000** in your browser.

## 📊 Scoring Algorithm

| Factor | Weight | Method |
|--------|--------|--------|
| Skills Match | 40% | Jaccard + taxonomy-aware overlap |
| TF-IDF Similarity | 25% | Cosine similarity (scikit-learn) |
| Experience Match | 20% | Gaussian penalty scoring |
| Education Match | 10% | Degree level hierarchy |
| Keyword Bonus | 5% | Job title/role exact matches |

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/parse-resume` | POST | Upload PDF → parsed resume data |
| `/api/score-match` | POST | Resume + job data → ATS score |
| `/api/batch-score` | POST | Multiple resumes → ranked list |
| `/api/health` | GET | Health check (backend + NLP) |

## 🛠️ Tech Stack

- **Frontend**: Vanilla HTML/CSS/JS with glassmorphism dark UI
- **Backend**: Node.js + Express
- **NLP Service**: Python Flask + spaCy + scikit-learn
- **PDF Parsing**: PyMuPDF + pdfplumber (dual engine)
- **Scoring**: TF-IDF vectorization + cosine similarity
