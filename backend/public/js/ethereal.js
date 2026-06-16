// ===== SmartHire — Unified Ethereal + Batch Scorer =====
(function() {
  'use strict';

  // ===== THEME TOGGLE =====
  (function initTheme() {
    const saved = localStorage.getItem('smarthire-theme');
    if (saved) {
      document.documentElement.setAttribute('data-theme', saved);
    } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      document.documentElement.setAttribute('data-theme', 'dark');
    }
  })();

  const themeToggle = document.getElementById('themeToggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme');
      const next = current === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('smarthire-theme', next);
    });
  }

  // ===== CURSOR =====
  const cursor = document.getElementById('cursor');
  const follower = document.getElementById('cursor-follower');
  let mouseX = 0, mouseY = 0, cursorX = 0, cursorY = 0, followerX = 0, followerY = 0;
  document.addEventListener('mousemove', e => { mouseX = e.clientX; mouseY = e.clientY; });
  function animateCursor() {
    cursorX += (mouseX - cursorX) * 0.2; cursorY += (mouseY - cursorY) * 0.2;
    followerX += (mouseX - followerX) * 0.08; followerY += (mouseY - followerY) * 0.08;
    if (cursor) { cursor.style.left = cursorX + 'px'; cursor.style.top = cursorY + 'px'; }
    if (follower) { follower.style.left = followerX + 'px'; follower.style.top = followerY + 'px'; }
    requestAnimationFrame(animateCursor);
  }
  animateCursor();
  document.querySelectorAll('a, button, .work-card, .magnetic').forEach(el => {
    el.addEventListener('mouseenter', () => { cursor && cursor.classList.add('active'); follower && follower.classList.add('active'); });
    el.addEventListener('mouseleave', () => { cursor && cursor.classList.remove('active'); follower && follower.classList.remove('active'); });
  });

  // ===== MAGNETIC =====
  document.querySelectorAll('.magnetic').forEach(el => {
    const s = parseInt(el.dataset.strength) || 20;
    el.addEventListener('mousemove', e => {
      const r = el.getBoundingClientRect();
      el.style.transform = `translate(${(e.clientX - r.left - r.width/2)/(100/s)}px, ${(e.clientY - r.top - r.height/2)/(100/s)}px)`;
    });
    el.addEventListener('mouseleave', () => { el.style.transform = 'translate(0,0)'; el.style.transition = 'transform 0.5s cubic-bezier(0.16,1,0.3,1)'; setTimeout(() => el.style.transition = '', 500); });
  });

  // ===== PRELOADER =====
  const preloader = document.getElementById('preloader');
  window.addEventListener('load', () => {
    setTimeout(() => { if (preloader) preloader.classList.add('hidden'); setTimeout(() => document.querySelectorAll('.hero .reveal-up, .hero-scroll-indicator.reveal-up').forEach(e => e.classList.add('visible')), 300); }, 2200);
  });

  // ===== NAVBAR =====
  const navbar = document.getElementById('navbar');
  window.addEventListener('scroll', () => { navbar && navbar.classList.toggle('scrolled', window.scrollY > 50); }, { passive: true });

  // ===== MOBILE MENU =====
  const menuToggle = document.getElementById('menu-toggle'), mobileMenu = document.getElementById('mobile-menu');
  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', () => { menuToggle.classList.toggle('active'); mobileMenu.classList.toggle('active'); document.body.style.overflow = mobileMenu.classList.contains('active') ? 'hidden' : ''; });
    mobileMenu.querySelectorAll('.mobile-link').forEach(l => l.addEventListener('click', () => { menuToggle.classList.remove('active'); mobileMenu.classList.remove('active'); document.body.style.overflow = ''; }));
  }

  // ===== SCROLL REVEAL =====
  const ro = new IntersectionObserver(entries => entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); ro.unobserve(e.target); } }), { threshold: 0.15, rootMargin: '0px 0px -50px 0px' });
  document.querySelectorAll('.reveal-up:not(.hero .reveal-up):not(.hero-scroll-indicator)').forEach(e => ro.observe(e));

  // ===== COUNTER =====
  const co = new IntersectionObserver(entries => entries.forEach(e => { if (e.isIntersecting) { animateCount(e.target, parseInt(e.target.dataset.target)); co.unobserve(e.target); } }), { threshold: 0.5 });
  document.querySelectorAll('.stat-number').forEach(e => co.observe(e));
  function animateCount(el, t) { const s = performance.now(); (function u(n) { const p = Math.min((n - s) / 2000, 1); el.textContent = Math.round((1 - Math.pow(1 - p, 3)) * t); if (p < 1) requestAnimationFrame(u); })(s); }

  // ===== BLOBS PARALLAX =====
  const blobs = document.querySelectorAll('.blob');
  window.addEventListener('scroll', () => { const y = window.scrollY; blobs.forEach((b, i) => b.style.transform = `translateY(${y * (i + 1) * 0.03}px)`); }, { passive: true });

  // ===== SMOOTH SCROLL =====
  document.querySelectorAll('a[href^="#"]').forEach(l => l.addEventListener('click', e => { const h = l.getAttribute('href'); if (h === '#') return; e.preventDefault(); const t = document.querySelector(h); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); }));

  // ===== TITLE HOVER =====
  document.querySelectorAll('.title-word').forEach(w => {
    w.addEventListener('mouseenter', function() { this.style.transition = 'color 0.3s, transform 0.5s cubic-bezier(0.16,1,0.3,1)'; this.style.transform = 'translateY(-5px)'; });
    w.addEventListener('mouseleave', function() { this.style.transform = 'translateY(0)'; });
  });

  // =============================
  // ===== BATCH SCORER LOGIC =====
  // =============================

  let selectedFiles = [];
  let leaderboardData = [];
  let sortField = 'match_score';
  let sortAsc = false;

  const $ = id => document.getElementById(id);
  const dropzone = $('dropzone'), fileInput = $('fileInput'), fileList = $('fileList');
  const fileActions = $('fileActions'), fileCount = $('fileCount'), clearBtn = $('clearFiles');
  const scoreBtn = $('scoreBtn'), scoreBtnText = $('scoreBtnText');
  const progressContainer = $('progressContainer'), progressText = $('progressText');
  const progressPercent = $('progressPercent'), progressFill = $('progressFill');
  const lbStats = $('lbStats'), lbTableWrap = $('lbTableWrap'), lbBody = $('lbBody'), lbEmpty = $('lbEmpty');
  const nlpDot = $('nlpDot'), nlpStatus = $('nlpStatus');
  const modalOverlay = $('modalOverlay'), modalTitle = $('modalTitle'), modalBody = $('modalBody'), modalClose = $('modalClose');
  const toastContainer = $('toastContainer');

  // Toast
  function toast(msg, type = 'info') {
    const t = document.createElement('div'); t.className = `toast ${type}`; t.textContent = msg;
    toastContainer.appendChild(t); setTimeout(() => { t.style.opacity = '0'; setTimeout(() => t.remove(), 300); }, 4000);
  }

  // NLP Health
  async function checkHealth() {
    try {
      const r = await fetch('/api/health'); const d = await r.json();
      const ok = d.nlp_service === 'healthy';
      nlpDot.className = 'nlp-dot ' + (ok ? 'online' : 'offline');
      nlpStatus.textContent = ok ? 'NLP Service Online' : 'NLP Service Offline';
    } catch { nlpDot.className = 'nlp-dot offline'; nlpStatus.textContent = 'NLP Service Offline'; }
  }
  checkHealth(); setInterval(checkHealth, 30000);

  // Dropzone
  if (dropzone) {
    dropzone.addEventListener('click', () => fileInput.click());
    dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
    dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
    dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragover'); addFiles(e.dataTransfer.files); });
    fileInput.addEventListener('change', () => { addFiles(fileInput.files); fileInput.value = ''; });
  }

  function addFiles(files) {
    Array.from(files).forEach(f => {
      if (f.type !== 'application/pdf') return toast(`${f.name} is not a PDF`, 'error');
      if (f.size > 10 * 1024 * 1024) return toast(`${f.name} exceeds 10MB`, 'error');
      if (selectedFiles.some(s => s.name === f.name && s.size === f.size)) return;
      selectedFiles.push(f);
    });
    renderFileList(); updateScoreBtn();
  }

  function renderFileList() {
    fileList.innerHTML = '';
    selectedFiles.forEach((f, i) => {
      const div = document.createElement('div'); div.className = 'file-item';
      div.innerHTML = `<span>📄</span><span class="file-item-name">${f.name}</span><span class="file-item-size">${(f.size/1024).toFixed(0)}KB</span><button class="file-item-remove" data-idx="${i}">✕</button>`;
      fileList.appendChild(div);
    });
    fileList.querySelectorAll('.file-item-remove').forEach(b => b.addEventListener('click', () => { selectedFiles.splice(parseInt(b.dataset.idx), 1); renderFileList(); updateScoreBtn(); }));
    fileActions.style.display = selectedFiles.length ? 'flex' : 'none';
    fileCount.textContent = `${selectedFiles.length} file${selectedFiles.length !== 1 ? 's' : ''} selected`;
  }

  if (clearBtn) clearBtn.addEventListener('click', () => { selectedFiles = []; renderFileList(); updateScoreBtn(); });

  function updateScoreBtn() {
    const hasJob = $('jobTitle').value.trim() && $('jobDescription').value.trim();
    scoreBtn.disabled = !(selectedFiles.length > 0 && hasJob);
  }
  ['jobTitle', 'jobDescription'].forEach(id => { const el = $(id); if (el) el.addEventListener('input', updateScoreBtn); });

  // Score All
  if (scoreBtn) scoreBtn.addEventListener('click', scoreAll);

  async function scoreAll() {
    const jobData = {
      title: $('jobTitle').value.trim(),
      description: $('jobDescription').value.trim(),
      required_skills: extractSkillsFromDesc($('jobDescription').value),
      years_required: parseInt($('expRequired').value) || 0,
      education_required: $('eduRequired').value
    };

    scoreBtn.disabled = true;
    scoreBtnText.textContent = '⏳ Processing...';
    progressContainer.style.display = 'block';
    leaderboardData = [];
    const startTime = performance.now();
    let done = 0;

    for (let i = 0; i < selectedFiles.length; i++) {
      const f = selectedFiles[i];
      progressText.textContent = `Parsing ${f.name} (${i+1}/${selectedFiles.length})`;
      progressPercent.textContent = Math.round((i / selectedFiles.length) * 100) + '%';
      progressFill.style.width = Math.round((i / selectedFiles.length) * 100) + '%';

      try {
        // Parse
        const fd = new FormData(); fd.append('file', f);
        const pr = await fetch('/api/parse-resume', { method: 'POST', body: fd });
        const pd = await pr.json();
        if (!pd.success) { toast(`Failed to parse ${f.name}`, 'error'); continue; }

        // Score
        const sr = await fetch('/api/score-match', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ resume_data: pd.data, job_data: jobData }) });
        const sd = await sr.json();
        if (!sd.success) { toast(`Failed to score ${f.name}`, 'error'); continue; }

        leaderboardData.push({
          file: f.name,
          name: pd.data.name || f.name.replace('.pdf', ''),
          email: pd.data.email || '',
          phone: pd.data.phone || '',
          skills: pd.data.skills || [],
          experience: pd.data.experience || [],
          education: pd.data.education || [],
          parsed: pd.data,
          score: sd.data
        });
        done++;
      } catch (err) { toast(`Error processing ${f.name}: ${err.message}`, 'error'); }
    }

    const elapsed = ((performance.now() - startTime) / 1000).toFixed(1);
    progressFill.style.width = '100%';
    progressPercent.textContent = '100%';
    progressText.textContent = `Done! ${done}/${selectedFiles.length} processed in ${elapsed}s`;
    scoreBtnText.textContent = '⚡ Score All Resumes';
    scoreBtn.disabled = false;
    updateScoreBtn();

    if (done > 0) {
      toast(`${done} resumes scored successfully!`, 'success');
      renderLeaderboard(elapsed);
      document.querySelector('#leaderboard').scrollIntoView({ behavior: 'smooth' });
    }
  }

  function extractSkillsFromDesc(desc) {
    const common = ['python','javascript','java','react','node','nodejs','node.js','angular','vue','typescript','sql','postgresql','mongodb','docker','kubernetes','aws','azure','gcp','git','flask','django','express','html','css','machine learning','deep learning','nlp','tensorflow','pytorch','rest','api','graphql','redis','linux','agile','scrum','c++','c#','ruby','go','rust','swift','kotlin','php','r','scala','spark','hadoop','tableau','power bi','figma','jira','ci/cd'];
    const lower = desc.toLowerCase();
    return common.filter(s => lower.includes(s));
  }

  // Leaderboard
  function renderLeaderboard(totalTime) {
    leaderboardData.sort((a, b) => {
      let va = sortField === 'name' ? a.name.toLowerCase() : (a.score[sortField] || a.score.match_score || 0);
      let vb = sortField === 'name' ? b.name.toLowerCase() : (b.score[sortField] || b.score.match_score || 0);
      if (sortField === 'name') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
      return sortAsc ? va - vb : vb - va;
    });

    // Stats
    const scores = leaderboardData.map(d => d.score.match_score || 0);
    const avg = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : 0;
    $('statTotal').textContent = leaderboardData.length;
    $('statAvg').textContent = avg;
    $('statTop').textContent = leaderboardData.length ? leaderboardData[0].name.split(' ')[0] : '—';
    $('statTime').textContent = (totalTime || '0') + 's';
    lbStats.style.display = 'flex';
    lbTableWrap.style.display = 'block';
    lbEmpty.style.display = 'none';

    // Table rows
    lbBody.innerHTML = '';
    leaderboardData.forEach((d, i) => {
      const s = d.score;
      const ms = s.match_score || 0;
      const rank = i + 1;
      const cls = ms >= 80 ? 'excellent' : ms >= 60 ? 'strong' : ms >= 40 ? 'moderate' : 'weak';
      const rankCls = rank <= 3 ? ` lb-rank-${rank}` : '';

      const tr = document.createElement('tr'); tr.className = 'lb-row';
      tr.innerHTML = `
        <td class="lb-td"><span class="lb-rank${rankCls}">${rank}</span></td>
        <td class="lb-td"><span class="lb-name">${esc(d.name)}</span>${d.email ? `<span class="lb-email">${esc(d.email)}</span>` : ''}</td>
        <td class="lb-td"><span class="lb-score-badge lb-score-${cls}">${ms.toFixed(1)}</span></td>
        <td class="lb-td">${miniBar(s.skills_match || s.skills || 0)}</td>
        <td class="lb-td">${miniBar(s.experience_match || s.experience || 0)}</td>
        <td class="lb-td">${miniBar(s.education_match || s.education || 0)}</td>
        <td class="lb-td">${miniBar(s.keyword_match || s.keywords || 0)}</td>
        <td class="lb-td"><button class="lb-btn-detail" data-idx="${i}">View</button></td>`;
      lbBody.appendChild(tr);
    });

    // Detail buttons
    lbBody.querySelectorAll('.lb-btn-detail').forEach(b => b.addEventListener('click', () => showDetail(parseInt(b.dataset.idx))));
  }

  function miniBar(v) {
    v = Math.min(100, Math.max(0, parseFloat(v) || 0));
    return `<span class="lb-mini-bar"><span class="lb-mini-fill" style="width:${v}%"></span></span><span class="lb-mini-val">${v.toFixed(0)}</span>`;
  }
  function esc(s) { const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }

  // Sorting
  document.querySelectorAll('.lb-th.sortable').forEach(th => {
    th.addEventListener('click', () => {
      const f = th.dataset.sort;
      if (sortField === f) { sortAsc = !sortAsc; } else { sortField = f; sortAsc = false; }
      document.querySelectorAll('.lb-th').forEach(t => { t.classList.remove('active', 'asc'); });
      th.classList.add('active'); if (sortAsc) th.classList.add('asc');
      if (leaderboardData.length) renderLeaderboard();
    });
  });

  // Detail Modal
  function showDetail(idx) {
    const d = leaderboardData[idx]; if (!d) return;
    modalTitle.textContent = d.name;
    const s = d.score, p = d.parsed;

    let html = `<div class="modal-section"><div class="modal-section-title">Contact</div><div class="modal-info">`;
    if (d.email) html += `<strong>Email:</strong> ${esc(d.email)}<br>`;
    if (d.phone) html += `<strong>Phone:</strong> ${esc(d.phone)}<br>`;
    html += `<strong>File:</strong> ${esc(d.file)}</div></div>`;

    html += `<div class="modal-section"><div class="modal-section-title">Score Breakdown</div><div class="modal-info">`;
    html += `<strong>Overall:</strong> ${(s.match_score||0).toFixed(1)}/100<br>`;
    html += `<strong>Skills:</strong> ${(s.skills_match||s.skills||0).toFixed(1)} · <strong>Experience:</strong> ${(s.experience_match||s.experience||0).toFixed(1)}<br>`;
    html += `<strong>Education:</strong> ${(s.education_match||s.education||0).toFixed(1)} · <strong>Keywords:</strong> ${(s.keyword_match||s.keywords||0).toFixed(1)}`;
    html += `</div></div>`;

    if (s.matched_skills && s.matched_skills.length) {
      html += `<div class="modal-section"><div class="modal-section-title">Matched Skills (${s.matched_skills.length})</div><div class="modal-pills">`;
      s.matched_skills.forEach(sk => html += `<span class="modal-pill matched">${esc(sk)}</span>`);
      html += `</div></div>`;
    }
    if (s.missing_skills && s.missing_skills.length) {
      html += `<div class="modal-section"><div class="modal-section-title">Missing Skills (${s.missing_skills.length})</div><div class="modal-pills">`;
      s.missing_skills.forEach(sk => html += `<span class="modal-pill missing">${esc(sk)}</span>`);
      html += `</div></div>`;
    }
    if (d.skills && d.skills.length) {
      const extra = d.skills.filter(sk => !(s.matched_skills||[]).includes(sk.toLowerCase()));
      if (extra.length) {
        html += `<div class="modal-section"><div class="modal-section-title">Other Skills</div><div class="modal-pills">`;
        extra.forEach(sk => html += `<span class="modal-pill extra">${esc(sk)}</span>`);
        html += `</div></div>`;
      }
    }

    modalBody.innerHTML = html;
    modalOverlay.classList.add('active');
  }

  if (modalClose) modalClose.addEventListener('click', () => modalOverlay.classList.remove('active'));
  if (modalOverlay) modalOverlay.addEventListener('click', e => { if (e.target === modalOverlay) modalOverlay.classList.remove('active'); });

})();
