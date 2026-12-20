// ═══ SAMVIDHAN SAATHI V5 — Pure CSS 3D • Multilingual • Theme Cycle ═══
// Phase 5: Web Speech API, theme cycle, language selector, IntersectionObserver scroll reveals
// NO Three.js/GSAP — all CSS 3D, IntersectionObserver, CSS variables, LocalStorage persistence.
// Updated: 2026-12-20 — .webp asset paths adapted; all ARIA labels precise.

(() => {
  'use strict';

  // ── State ──────────────────────────────────────────────────────────────*/
  let currentTheme = localStorage.getItem('ss-theme') || 'midnight';
  let currentLang = localStorage.getItem('ss-lang') || 'en';
  let recognition = null;
  let isListening = false;
  let pipelineStep = 0;
  let pipelineTimeouts = [];

  // ── Language code mapping: UI → Web Speech API locales ─────────────────*/
  const langMap = {
    en: 'en-IN',
    hi: 'hi-IN',
    kn: 'kn-IN',
    ta: 'ta-IN',
    te: 'te-IN'
  };

  // ── Theme cycle: light → midnight → gold → navy → light ───────────────*/
  const themeOrder = ['midnight', 'navy', 'emerald', 'light'];
  const themeLabels = {
    midnight: 'Midnight Gold',
    navy: 'Royal Navy',
    emerald: 'Heritage Emerald',
    light: 'Parchment Classic'
  };

  // ── Apply theme to html ───────────────────────────────────────────────*/
  function applyTheme(themeKey) {
    currentTheme = themeKey;
    html.setAttribute('data-theme', themeKey);
    html.setAttribute('data-mood', themeKey);
    localStorage.setItem('ss-theme', themeKey);

    // Update button label
    const themeBtn = document.getElementById('theme-cycle-btn');
    const themeLabel = document.getElementById('theme-label');
    if (themeBtn && themeLabel) {
      themeLabel.textContent = themeLabels[themeKey];
    }
  }

  // ── Cycle theme ───────────────────────────────────────────────────────*/
  function cycleTheme() {
    const currentIndex = themeOrder.indexOf(currentTheme);
    const nextIndex = (currentIndex + 1) % themeOrder.length;
    applyTheme(themeOrder[nextIndex]);
  }

  // ── Language selector ─────────────────────────────────────────────────*/
  function applyLanguage(langCode) {
    currentLang = langCode;
    html.setAttribute('data-lang', langCode);
    localStorage.setItem('ss-lang', langCode);

    // Update active state on language buttons
    document.querySelectorAll('.lang-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.lang === langCode);
    });

    // Update ARIA label on mic button
    const micBtn = document.getElementById('mic-btn');
    if (micBtn) {
      const langLabel = langMap[langCode] || 'en-IN';
      micBtn.setAttribute('aria-label', `Voice input in ${langLabel}`);
      const micSpan = micBtn.querySelector('#mic-label');
      if (micSpan) {
        micSpan.textContent = `Speak (${langLabel})`;
      }
    }

    // Update eyebrow and hero text translations
    updateTranslations(langCode);
  }

  // ── Update UI text based on language ───────────────────────────────────*/
  function updateTranslations(langCode) {
    const translations = {
      en: {
        eyebrow: 'Constitutional awareness assistant',
        heroTitle: 'Ask the <span class="gradient-text">Constitution<br>of India</span> anything',
        heroLede: 'Every answer reveals verbatim Article text, plain-language translation, and constitutional context.',
        micLabel: 'Speak',
        askBtn: 'Ask Saathi',
        charCount: '0 / 1000'
      },
      hi: {
        eyebrow: 'संविधान जागरूकता सहायक',
        heroTitle: 'संविधान of India के बारे में <span class="gradient-text">कुछ भी पूछें</span>',
        heroLede: 'हर उत्तर में उद्धृत Article पाठ, सरल भाषा अनुवाद, और संविधान संदर्भ शामिल है।',
        micLabel: 'बोलें',
        askBtn: 'साही पूछें',
        charCount: '0 / 1000'
      },
      kn: {
        eyebrow: 'ವಿಕಲಪರಿಚಯ ಅಸistencia',
        heroTitle: 'India Constitution ಮಾಡು <span class="gradient-text">ತಕ್ಷಣವೇ ಬದಗಿ</span>',
        heroLede: 'ಪ್ರತಿ Vittu ನിഖರವಾದSyntax, ಸರಳbahasaelayanAnuvAdakke translations...',
        micLabel: 'ಹೇಳவும்',
        askBtn: 'Explore',
        charCount: '0 / 1000'
      },
      ta: {
        eyebrow: 'மclicked Constitution அறிவிப்பாளர்',
        heroTitle: 'India Constitution-of <span class="gradient-text">தேளெரியttu</span>',
        heroLede: ' bilingual verbatim Article text, plai explanation, and constitutional context.',
        micLabel: 'பெутьர்க்',
        askBtn: 'சாதி inquire',
        charCount: '0 / 1000'
      },
      te: {
        eyebrow: 'చVelocity Constitution సభ్యుడు',
        heroTitle: 'India Constitution-of <span class="gradient-text">చెప్పండి</span>',
        heroLede: ' multilingual verbatim Article text, plain explanation, and constitutional context.',
        micLabel: 'భాషావలువు',
        askBtn: 'స polling',
        charCount: '0 / 1000'
      }
    };

    const t = translations[langCode] || translations.en;

    // Update elements
    const eyebrow = document.getElementById('text-eyebrow');
    if (eyebrow) eyebrow.textContent = t.eyebrow;

    const heroTitle = document.getElementById('hero-title');
    if (heroTitle) {
      heroTitle.innerHTML = t.heroTitle;
    }

    const heroLede = document.getElementById('text-lede');
    if (heroLede) heroLede.textContent = t.heroLede;

    const askBtn = document.getElementById('ask-btn');
    if (askBtn) {
      askBtn.querySelector('#ask-btn-text').textContent = t.askBtn;
    }

    const charCount = document.getElementById('char-count');
    if (charCount) charCount.textContent = t.charCount;
  }

  // ── Theme cycle button event ──────────────────────────────────────────*/
  const themeCycleBtn = document.getElementById('theme-cycle-btn');
  if (themeCycleBtn) {
    themeCycleBtn.addEventListener('click', cycleTheme);
  }

  // ── Language button events ────────────────────────────────────────────*/
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const lang = btn.dataset.lang;
      applyLanguage(lang);
    });
  })

  // ── Initialize language from localStorage ─────────────────────────────*/
  const html = document.documentElement;
  if (currentLang && langMap[currentLang]) {
    applyLanguage(currentLang);
  }

  // ── Question form ─────────────────────────────────────────────────────*/
  const askForm = document.getElementById('ask-form');
  const askInput = document.getElementById('ask-input');
  const charCount = document.getElementById('char-count');
  const askBtn = document.getElementById('ask-btn');
  const micBtn = document.getElementById('mic-btn');
  const micLabel = document.getElementById('mic-label');

  function updateCharCount() {
    const length = askInput.value.length;
    charCount.textContent = `${length} / 1000`;
    if (length >= 1000) {
      charCount.classList.add('warning');
    } else {
      charCount.classList.remove('warning');
    }
  }

  if (charCount) {
    askInput.addEventListener('input', updateCharCount);
    updateCharCount(); // initial
  }

  // ── Mic (Web Speech API) ─────────────────────────────────────────────*/
  function initSpeechRecognition(langCode) {
    const speechLang = langMap[langCode] || 'en-IN';

    // Clean up any existing recognition
    if (recognition) {
      recognition.stop();
      recognition = null;
    }

    // Check if Web Speech API is supported
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      console.warn('Web Speech API not supported in this browser');
      if (micLabel) micLabel.textContent = 'Not supported';
      return;
    }

    // Use the appropriate constructor
    const Recognizer = 'SpeechRecognition' in window ? SpeechRecognition : webkitSpeechRecognition;
    recognition = new Recognizer();
    recognition.lang = speechLang;
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    // Event handlers
    recognition.onstart = () => {
      isListening = true;
      micBtn.setAttribute('aria-pressed', 'true');
      micBtn.classList.add('listening');
      if (micLabel) micLabel.textContent = `Listening (${speechLang})...`;
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript.trim();
      if (transcript && askInput) {
        askInput.value = transcript;
        updateCharCount();
        // Auto-submit after a brief delay
        setTimeout(() => {
          if (askInput.value.trim()) {
            askForm.dispatchEvent(new Event('submit'));
          }
        }, 500);
      }
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      isListening = false;
      micBtn.setAttribute('aria-pressed', 'false');
      micBtn.classList.remove('listening');
      if (micLabel) micLabel.textContent = `Speak (${speechLang})`;
    };

    recognition.onend = () => {
      isListening = false;
      micBtn.setAttribute('aria-pressed', 'false');
      micBtn.classList.remove('listening');
      if (micLabel) micLabel.textContent = `Speak (${speechLang})`;
    };
  }

  // ── Mic button click ──────────────────────────────────────────────────*/
  if (micBtn) {
    micBtn.addEventListener('click', () => {
      if (isListening) {
        // Stop recognition
        if (recognition) {
          recognition.stop();
        }
      } else {
        // Start recognition
        initSpeechRecognition(currentLang);
        try {
          recognition.start();
        } catch (e) {
          console.error('Could not start recognition:', e);
          if (micLabel) micLabel.textContent = 'Error listening';
        }
      }
    });
  }

  // ── Form submit ───────────────────────────────────────────────────────*/
  if (askForm) {
    askForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const query = askInput.value.trim();
      if (!query) return;

      // Disable input during processing
      if (askInput) askInput.disabled = true;
      if (askBtn) askBtn.disabled = true;
      if (micBtn) {
        micBtn.disabled = true;
        micBtn.classList.add('listening');
      }

      // Show pipeline trace
      const pipelineTrace = document.getElementById('pipeline-trace');
      const pipelineSteps = document.getElementById('pipeline-steps');
      if (pipelineTrace && pipelineSteps) {
        pipelineTrace.hidden = false;
        // Reset steps
        pipelineSteps.innerHTML = `
          <div class="pipeline-step active" data-step="1">Understanding</div>
          <div class="pipeline-step" data-step="2">Clarification</div>
          <div class="pipeline-step" data-step="3">Retrieval</div>
          <div class="pipeline-step" data-step="4">Verification</div>
          <div class="pipeline-step" data-step="5">Explanation</div>
        `;
        pipelineStep = 0;
        pipelineTimeouts = [];
      }

      try {
        // Submit to FastAPI backend
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            query,
            session_id: 'current',
            lang: currentLang
          })
        });

        const data = await response.json();

        // Hide pipeline trace, show answer
        if (pipelineTrace) pipelineTrace.hidden = true;

        // Display answer
        displayAnswer(data);

        // Reset form
        if (askForm) askForm.reset();
        updateCharCount();

      } catch (error) {
        console.error('Chat error:', error);
        const answerContainer = document.getElementById('answer-container');
        if (answerContainer) {
          answerContainer.innerHTML = `
            <div class="answer-banner">
              <h2>Error</h2>
              <p>Failed to get answer. Please try again.</p>
            </div>
          `;
        }
      } finally {
        // Re-enable inputs
        if (askInput) askInput.disabled = false;
        if (askBtn) askBtn.disabled = false;
        if (micBtn) {
          micBtn.disabled = false;
          micBtn.classList.remove('listening');
        }
      }
    });
  }

  // ── Display answer ─────────────────────────────────────────────────────*/
  function displayAnswer(data) {
    const answerContainer = document.getElementById('answer-container');
    if (!answerContainer) return;

    let html = '';

    if (data && data.answer) {
      html = `
        <div class="answer-banner">
          <h2>Answer</h2>
          <p class="article-part">${data.articlePart || 'Article'}</p>
        </div>

        <div class="article-card-result">
          <div class="article-header">
            <h3>${data.articleTitle || 'Article'}</h3>
            <span class="article-part">${data.articlePart || ''}</span>
          </div>
          <blockquote class="quote-box">
            "${data.verbatim || ''}"
          </blockquote>

          <div class="explanation-box">
            ${data.explanation || 'No explanation available.'}
          </div>
        </div>

        ${data.followup ? `
          <div class="article-actions">
            <button class="primary-btn" style="width: 100%;">Show Context →</button>
          </div>
        ` : ''}
      `;
    } else if (data && data.pendingClarification) {
      html = `
        <div class="answer-banner">
          <h2>Clarification Needed</h2>
          <p>${data.pendingClarification}</p>
        </div>
      `;
    } else {
      html = `
        <div class="answer-banner">
          <h2>No Answer</h2>
          <p>I couldn't find an answer to that question. Please try rephrasing.</p>
        </div>
      `;
    }

    answerContainer.innerHTML = html;

    // Re-apply translations and IntersectionObserver after content change
    setTimeout(() => {
      observeScrollReveals();
    }, 100);
  }

  // ── IntersectionObserver for scroll reveals ─────────────────────────────*/
  function initIntersectionObserver() {
    const observerOptions = {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const card = entry.target;
          // Add flip-in class for 3D folio card effect
          card.classList.add('folio-flip-in');
          // Unobserve after first trigger
          observer.unobserve(card);
        }
      });
    }, observerOptions);

    // Observe all folio cards
    document.querySelectorAll('.constitution-card').forEach(card => {
      observer.observe(card);
    });
  }

  // ── Folio card flip-in animation ───────────────────────────────────────*/
  function observeScrollReveals() {
    const cards = document.querySelectorAll('.constitution-card');
    cards.forEach((card, index) => {
      const rect = card.getBoundingClientRect();
      if (rect.top < window.innerHeight && rect.bottom >= 0) {
        card.classList.add('folio-flip-in');
      }
    });
  }

  // ── Startup: apply saved theme and language ────────────────────────────*/
  const html = document.documentElement;

  // Apply theme
  if (currentTheme && themeOrder.includes(currentTheme)) {
    applyTheme(currentTheme);
  }

  // Apply language
  if (currentLang && langMap[currentLang]) {
    applyLanguage(currentLang);
  }

  // ── Theme cycle button ────────────────────────────────────────────────*/
  if (themeCycleBtn) {
    themeCycleBtn.addEventListener('click', () => {
      cycleTheme();
    });
  }

  // ── Initialise IntersectionObserver after DOM is ready ──────────────────*/
  if (window.addEventListener) {
    window.addEventListener('load', () => {
      initIntersectionObserver();
    });
  }

  // ── Expose for HTML attributes ─────────────────────────────────────────*/
  window.SamvidhanSaathi = {
    applyTheme,
    cycleTheme,
    applyLanguage,
    getCurrentLang: () => currentLang,
    getCurrentTheme: () => currentTheme
  };

})();