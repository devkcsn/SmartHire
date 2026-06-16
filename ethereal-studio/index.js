// ===== ETHEREAL — Living Minimalist Experience =====

(function() {
  'use strict';

  // ---- Custom Cursor ----
  const cursor = document.getElementById('cursor');
  const follower = document.getElementById('cursor-follower');
  let mouseX = 0, mouseY = 0, cursorX = 0, cursorY = 0, followerX = 0, followerY = 0;

  document.addEventListener('mousemove', e => {
    mouseX = e.clientX;
    mouseY = e.clientY;
  });

  function animateCursor() {
    cursorX += (mouseX - cursorX) * 0.2;
    cursorY += (mouseY - cursorY) * 0.2;
    followerX += (mouseX - followerX) * 0.08;
    followerY += (mouseY - followerY) * 0.08;
    if (cursor) {
      cursor.style.left = cursorX + 'px';
      cursor.style.top = cursorY + 'px';
    }
    if (follower) {
      follower.style.left = followerX + 'px';
      follower.style.top = followerY + 'px';
    }
    requestAnimationFrame(animateCursor);
  }
  animateCursor();

  // Cursor hover states
  const interactiveEls = document.querySelectorAll('a, button, .work-card, .magnetic');
  interactiveEls.forEach(el => {
    el.addEventListener('mouseenter', () => {
      cursor && cursor.classList.add('active');
      follower && follower.classList.add('active');
    });
    el.addEventListener('mouseleave', () => {
      cursor && cursor.classList.remove('active');
      follower && follower.classList.remove('active');
    });
  });

  // ---- Magnetic Effect ----
  document.querySelectorAll('.magnetic').forEach(el => {
    const strength = parseInt(el.dataset.strength) || 20;
    el.addEventListener('mousemove', e => {
      const rect = el.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = e.clientY - rect.top - rect.height / 2;
      el.style.transform = `translate(${x / (100 / strength)}px, ${y / (100 / strength)}px)`;
    });
    el.addEventListener('mouseleave', () => {
      el.style.transform = 'translate(0, 0)';
      el.style.transition = 'transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)';
      setTimeout(() => el.style.transition = '', 500);
    });
  });

  // ---- Preloader ----
  const preloader = document.getElementById('preloader');
  window.addEventListener('load', () => {
    setTimeout(() => {
      if (preloader) preloader.classList.add('hidden');
      // Trigger hero reveals after preloader
      setTimeout(() => triggerInitialReveals(), 300);
    }, 2200);
  });

  function triggerInitialReveals() {
    document.querySelectorAll('.hero .reveal-up, .hero-scroll-indicator.reveal-up').forEach(el => {
      el.classList.add('visible');
    });
  }

  // ---- Navbar Scroll ----
  const navbar = document.getElementById('navbar');
  let lastScrollY = 0;
  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    if (navbar) {
      navbar.classList.toggle('scrolled', y > 50);
    }
    lastScrollY = y;
  }, { passive: true });

  // ---- Mobile Menu ----
  const menuToggle = document.getElementById('menu-toggle');
  const mobileMenu = document.getElementById('mobile-menu');
  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', () => {
      menuToggle.classList.toggle('active');
      mobileMenu.classList.toggle('active');
      document.body.style.overflow = mobileMenu.classList.contains('active') ? 'hidden' : '';
    });
    mobileMenu.querySelectorAll('.mobile-link').forEach(link => {
      link.addEventListener('click', () => {
        menuToggle.classList.remove('active');
        mobileMenu.classList.remove('active');
        document.body.style.overflow = '';
      });
    });
  }

  // ---- Scroll Reveal ----
  const observerOptions = { threshold: 0.15, rootMargin: '0px 0px -50px 0px' };
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        revealObserver.unobserve(entry.target);
      }
    });
  }, observerOptions);

  // Observe all reveal elements except hero (those are triggered by preloader)
  document.querySelectorAll('.reveal-up:not(.hero .reveal-up):not(.hero-scroll-indicator)').forEach(el => {
    revealObserver.observe(el);
  });

  // ---- Counter Animation ----
  const counterObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const target = parseInt(el.dataset.target);
        animateCounter(el, target);
        counterObserver.unobserve(el);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('.stat-number').forEach(el => counterObserver.observe(el));

  function animateCounter(el, target) {
    const duration = 2000;
    const start = performance.now();
    function update(now) {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      // Ease out cubic
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = Math.round(eased * target);
      if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
  }

  // ---- Parallax Blobs on Scroll ----
  const blobs = document.querySelectorAll('.blob');
  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    blobs.forEach((blob, i) => {
      const speed = (i + 1) * 0.03;
      blob.style.transform = `translateY(${y * speed}px)`;
    });
  }, { passive: true });

  // ---- Smooth Scroll for Anchor Links ----
  document.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener('click', e => {
      const href = link.getAttribute('href');
      if (href === '#') return;
      e.preventDefault();
      const target = document.querySelector(href);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // ---- Title Word Hover Ripple ----
  document.querySelectorAll('.title-word').forEach(word => {
    word.addEventListener('mouseenter', function() {
      this.style.transition = 'color 0.3s, transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)';
      this.style.transform = 'translateY(-5px)';
    });
    word.addEventListener('mouseleave', function() {
      this.style.transform = 'translateY(0)';
    });
  });

})();
