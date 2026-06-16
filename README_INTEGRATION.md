# SmartHire - Unified Integration Guide

## Overview
SmartHire is a complete AI-powered recruitment platform with three integrated components:

1. **Frontend (Ethereal Studio)** - Beautiful, minimalist UI with custom cursors and animations
2. **Backend (Express.js)** - Node.js API server that proxies requests to the NLP service
3. **NLP Service (Python Flask)** - AI microservice for resume parsing and job matching

---

## Architecture

```
SmartHire Platform
├── Backend (Express) - Port 5000
│   ├── Serves Frontend (ethereal-studio)
│   ├── API Endpoints:
│   │   ├── POST /api/parse-resume
│   │   ├── POST /api/score-match
│   │   ├── POST /api/batch-score
│   │   └── GET /api/health
│   └── Proxies to NLP Service
│
├── NLP Service (Flask) - Port 5001
│   ├── Resume Parsing (SpaCy NER)
│   ├── Job Matching (TF-IDF)
│   ├── Entity Extraction
│   └── Skill Matching
│
└── Frontend Assets
    ├── HTML (ethereal.html)
    ├── CSS (ethereal.css) - Minimalist design with animations
    ├── JS (ethereal.js) - Custom cursor, scroll effects, interactions
    └── Images (optional)
```

---

## Quick Start

### Windows
```bash
# Run the unified startup script
RUN_SMARTHIRE.bat
```

### Mac/Linux
```bash
# Make the script executable
chmod +x run-smarthire.sh

# Run the startup script
./run-smarthire.sh
```

---

## Manual Startup (If Preferred)

### Terminal 1 - Backend Server
```bash
cd d:\NLP\backend
npm install        # First time only
npm start
```
✅ Backend running on http://localhost:5000

### Terminal 2 - NLP Service
```bash
cd d:\NLP\nlp-service
pip install -r requirements.txt   # First time only
python app.py
```
✅ NLP Service running on http://localhost:5001

---

## API Endpoints

### 1. Parse Resume
```
POST /api/parse-resume
Content-Type: multipart/form-data

Body: 
  file: <PDF resume file>

Response:
{
  "success": true,
  "data": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "skills": ["Python", "JavaScript", "React"],
    "experience": [...],
    "education": [...]
  }
}
```

### 2. Score Match
```
POST /api/score-match
Content-Type: application/json

Body:
{
  "resume_data": { /* parsed resume */ },
  "job_data": { 
    "title": "Senior Developer",
    "description": "We're looking for...",
    "required_skills": ["Python", "JavaScript"],
    "years_required": 5
  }
}

Response:
{
  "success": true,
  "data": {
    "match_score": 85.5,
    "skills_match": 92,
    "experience_match": 78,
    "keyword_match": 88
  }
}
```

### 3. Batch Score
```
POST /api/batch-score
Content-Type: application/json

Body:
{
  "resumes": [
    { "name": "Candidate 1", ... },
    { "name": "Candidate 2", ... }
  ],
  "job_data": { /* job description */ }
}

Response:
{
  "success": true,
  "data": [
    { "rank": 1, "name": "Candidate 1", "match_score": 92 },
    { "rank": 2, "name": "Candidate 2", "match_score": 78 }
  ]
}
```

### 4. Health Check
```
GET /api/health

Response:
{
  "status": "healthy",
  "service": "SmartHire - Backend",
  "nlp_service": "healthy",
  "nlp_url": "http://localhost:5001"
}
```

---

## Features

### Frontend Features
- **Custom Cursor** - Smooth, interactive cursor animation
- **Scroll Reveals** - Elements animate on scroll
- **Magnetic Effects** - Interactive buttons and links
- **Responsive Design** - Works on all devices
- **Minimalist UI** - Clean, modern aesthetics

### Backend Features
- **File Upload** - Multi-part form data handling
- **CORS Support** - Cross-origin requests enabled
- **Error Handling** - Comprehensive error responses
- **Health Monitoring** - Real-time service status

### NLP Service Features
- **Resume Parsing** - Extract structured data from PDFs
- **Named Entity Recognition (NER)** - Identify names, emails, phones
- **Skill Extraction** - Detect and categorize skills
- **Job Matching** - TF-IDF based scoring algorithm
- **Entity Extraction** - Education, experience, certifications

---

## Technology Stack

**Frontend:**
- HTML5, CSS3, Vanilla JavaScript
- Responsive design
- Custom animations and interactions

**Backend:**
- Node.js, Express.js
- CORS middleware
- Multer for file uploads
- Node-fetch for HTTP requests

**NLP Service:**
- Python 3
- Flask (API framework)
- SpaCy (NLP library)
- NLTK (Natural Language Toolkit)
- TF-IDF (Text matching)
- PyPDF2 or pdfplumber (PDF parsing)

---

## File Structure

```
d:\NLP\
├── backend/
│   ├── package.json
│   ├── server.js
│   └── public/
│       ├── index.html          (Ethereal Frontend)
│       ├── css/
│       │   └── ethereal.css    (Styling)
│       └── js/
│           └── ethereal.js     (Interactions)
│
├── nlp-service/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── models/
│   ├── services/
│   │   ├── ner_extractor.py
│   │   ├── pdf_parser.py
│   │   ├── skill_matcher.py
│   │   └── tfidf_scorer.py
│   └── utils/
│
├── ethereal-studio/            (Original Frontend - Archived)
│   ├── index.html
│   ├── index.css
│   ├── index.js
│   └── images/
│
├── RUN_SMARTHIRE.bat           (Windows Startup)
├── run-smarthire.sh            (Unix/Mac Startup)
└── README_INTEGRATION.md       (This file)
```

---

## Troubleshooting

### Backend won't start
```bash
cd backend
npm install                    # Reinstall dependencies
npm start
```

### NLP Service won't start
```bash
cd nlp-service
pip install -r requirements.txt  # Reinstall dependencies
python app.py
```

### Port already in use
- Backend: Kill process on port 5000
- NLP Service: Kill process on port 5001

**Windows:**
```bash
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Mac/Linux:**
```bash
lsof -i :5000
kill -9 <PID>
```

### PDF Upload fails
- Ensure file is a valid PDF
- Check file size (max 10MB)
- Verify NLP Service is running on port 5001

---

## Development Notes

### Adding new features
1. **Backend changes** - Update `backend/server.js`
2. **Frontend changes** - Update `backend/public/index.html`, `css/ethereal.css`, `js/ethereal.js`
3. **NLP changes** - Update services in `nlp-service/services/`

### Testing API endpoints
Use Postman, curl, or any HTTP client:
```bash
curl -X POST http://localhost:5000/api/health
```

### Monitoring
Check the console output for:
- ✅ Services starting
- ⚠️  Warnings or deprecations
- ❌ Errors or connection issues

---

## Performance Optimization

- Resume PDFs: Optimize file sizes
- Batch processing: Use /api/batch-score for multiple resumes
- Caching: NLP service caches models on startup
- Parallelization: Backend processes multiple requests concurrently

---

## Security Considerations

- File uploads validated (PDF only)
- CORS configured for localhost
- 10MB file size limit
- Input validation on all endpoints
- Error messages don't expose system details

---

## Future Enhancements

- [ ] Database integration (PostgreSQL)
- [ ] User authentication
- [ ] Resume storage and history
- [ ] Real-time notifications
- [ ] WebSocket support for live chat
- [ ] Advanced filtering and sorting
- [ ] Export reports (PDF, Excel)
- [ ] Multi-language support

---

## Support & Contribution

For issues or feature requests, please:
1. Check this documentation
2. Review error messages in console
3. Check the API endpoints are responding
4. Ensure both services are running

---

**SmartHire Platform © 2024**  
Powered by Intelligence • Built for the Future of Hiring
