/**
 * ATS Resume Scorer - Node.js Backend
 * Serves the web UI and proxies requests to the Flask NLP service.
 */

const express = require('express');
const cors = require('cors');
const multer = require('multer');
const fetch = require('node-fetch');
const FormData = require('form-data');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 5000;
const NLP_SERVICE = process.env.NLP_SERVICE_URL || 'http://localhost:5001';

// Middleware
app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.static(path.join(__dirname, 'public')));

// Multer for file uploads (memory storage)
const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 10 * 1024 * 1024 }, // 10MB
  fileFilter: (req, file, cb) => {
    if (file.mimetype === 'application/pdf') {
      cb(null, true);
    } else {
      cb(new Error('Only PDF files are allowed'), false);
    }
  },
});

// ─────────────────────────────────────────────────
// API Routes
// ─────────────────────────────────────────────────

/**
 * POST /api/parse-resume
 * Upload a PDF resume → proxy to Flask → return parsed data
 */
app.post('/api/parse-resume', upload.single('file'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ success: false, error: 'No PDF file uploaded' });
    }

    // Forward to Flask NLP service
    const formData = new FormData();
    formData.append('file', req.file.buffer, {
      filename: req.file.originalname,
      contentType: 'application/pdf',
    });

    const response = await fetch(`${NLP_SERVICE}/parse-pdf`, {
      method: 'POST',
      body: formData,
      headers: formData.getHeaders(),
    });

    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    console.error('Parse resume error:', error.message);
    res.status(502).json({
      success: false,
      error: 'NLP service unavailable. Make sure the Flask service is running on port 5001.',
    });
  }
});

/**
 * POST /api/score-match
 * Score resume against job description
 */
app.post('/api/score-match', async (req, res) => {
  try {
    const response = await fetch(`${NLP_SERVICE}/score-match`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req.body),
    });

    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    console.error('Score match error:', error.message);
    res.status(502).json({
      success: false,
      error: 'NLP service unavailable. Make sure the Flask service is running on port 5001.',
    });
  }
});

/**
 * POST /api/batch-score
 * Score multiple resumes against one job description
 * Body: { resumes: [{...}], job_data: {...} }
 */
app.post('/api/batch-score', async (req, res) => {
  try {
    const { resumes, job_data } = req.body;

    if (!resumes || !Array.isArray(resumes) || resumes.length === 0) {
      return res.status(400).json({ success: false, error: 'No resumes provided' });
    }

    // Score each resume
    const results = await Promise.all(
      resumes.map(async (resume_data, index) => {
        try {
          const response = await fetch(`${NLP_SERVICE}/score-match`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ resume_data, job_data }),
          });
          const data = await response.json();
          return {
            index,
            name: resume_data.name || `Resume ${index + 1}`,
            ...data.data,
          };
        } catch (err) {
          return { index, name: resume_data.name || `Resume ${index + 1}`, error: err.message };
        }
      })
    );

    // Sort by match_score descending
    results.sort((a, b) => (b.match_score || 0) - (a.match_score || 0));

    // Add rank
    results.forEach((r, i) => (r.rank = i + 1));

    res.json({ success: true, data: results, total: results.length });
  } catch (error) {
    console.error('Batch score error:', error.message);
    res.status(500).json({ success: false, error: error.message });
  }
});

/**
 * GET /api/health
 * Aggregated health check (backend + NLP service)
 */
app.get('/api/health', async (req, res) => {
  let nlpStatus = 'unavailable';

  try {
    const response = await fetch(`${NLP_SERVICE}/health`, { timeout: 3000 });
    if (response.ok) nlpStatus = 'healthy';
  } catch (e) {
    nlpStatus = 'unavailable';
  }

  res.json({
    status: 'healthy',
    service: 'SmartHire - Backend',
    nlp_service: nlpStatus,
    nlp_url: NLP_SERVICE,
  });
});

// Serve frontend
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// Error handler
app.use((err, req, res, next) => {
  if (err instanceof multer.MulterError) {
    return res.status(400).json({ success: false, error: `Upload error: ${err.message}` });
  }
  res.status(500).json({ success: false, error: err.message });
});

// Start server
app.listen(PORT, () => {
  console.log(`\n🚀 SmartHire Backend running on http://localhost:${PORT}`);
  console.log(`📡 NLP Service expected at ${NLP_SERVICE}`);
  console.log(`🌐 Open http://localhost:${PORT} in your browser\n`);
});
