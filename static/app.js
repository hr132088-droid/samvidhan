(() => {
  'use strict';

  /* ═══════════════════════════════════════════════
     CONSTANTS
     ═══════════════════════════════════════════════ */
  const DEFAULT_DISCLAIMER =
    'This is for general constitutional awareness only and is not legal advice. For legal matters, consult a qualified advocate.';

  /* ═══════════════════════════════════════════════
     MULTILINGUAL SUPPORT
     ═══════════════════════════════════════════════ */
  const i18n = {
    // Language codes: en, hi, kn, ta, te
    codes: ['en', 'hi', 'kn', 'ta', 'te'],
    // Current language from localStorage or default to 'en'
    lang: (() => {
      const saved = localStorage.getItem('ss-lang');
      return codes.includes(saved) ? saved : 'en';
    })(),
    // Translations for UI elements
    translations: {
      en: {
        langLabel: 'Language',
        selectorAria: 'Select language',
        skipLink: 'Skip to main content',
        hearMore: 'Hear more',
        copy: 'Copy',
        save: 'Save',
        askPlaceholder: 'Ask a question about the Constitution...',
        charLimit: ' / 1000',
        charWarn: 'Warning',
        charLimit1000: ' / 1000',
        loading: 'Loading…',
        error: 'Error',
        retry: 'Retry',
        skipToMain: 'Skip to main content',
        greetingIntro: 'Welcome to Samvidhan Saathi',
        greetingSubtitle: 'I\'m your constitutional assistant. I can help you explore Articles, understand fundamental rights, and learn about the Constitution of India.',
        greetingChip1: 'What is Article 14?',
        greetingChip2: 'Tell me about Article 21',
        greetingChip3: 'What are my fundamental duties?',
        greetingChip4: 'Explain Article 32',
        greetingChip5: 'What does Article 19 cover?',
        listenLabel: 'Listen',
        stopLabel: 'Stop',
        micListen: 'Listening…',
        micSpeak: 'Speak',
        theme: 'Theme',
        mood: 'Mood',
        skipLinkAria: 'Skip to main content',
        copy: 'Copy',
        bookmarkSaved: 'Saved',
        bookmarkThis: 'Bookmark this Article',
      },
      hi: {
        langLabel: 'भाषा',
        selectorAria: 'भाषा चुनें',
        skipLink: 'मुख्य सामग्री पर जाएं',
        hearMore: 'और जानें',
        copy: 'कॉपी करें',
        save: 'बचाएं',
        askPlaceholder: 'संविधान के बारे में प्रश्न पूछें...',
        charLimit: ' / 1000',
        charWarn: 'चेतावनी',
        charLimit1000: ' / 1000',
        loading: 'लोड हो रहा है…',
        error: 'त्रुटि',
        retry: 'फिर कोशिश करें',
        skipToMain: 'मुख्य सामग्री पर जाएं',
        greetingIntro: 'स्वागत है समविधान सैथी में',
        greetingSubtitle: 'मैं तुम्हारा संविधान सहायक हूँ। मैं तुम्हें अनुच्छेदों का पता लगाने, मौलिक अधिकारों को समझने और भारत के संविधान के बारे में जानने में मदद कर सकता हूँ।',
        greetingChip1: 'अनुच्छेद 14 क्या है?',
        greetingChip2: 'अनुच्छेद 21 के बारे में बताओ',
        greetingChip3: 'मेरा मौलिक कर्तव्य क्या है?',
        greetingChip4: 'अनुच्छेद 32 की व्याख्या करो',
        greetingChip5: 'अनुच्छेद 19 क्या कवर करता है?',
        listenLabel: 'सुनें',
        stopLabel: 'रोकें',
        micListen: 'सुन रहा है…',
        micSpeak: 'बोलना',
        theme: 'थीम',
        mood: 'मनोदशा',
        skipLinkAria: 'मुख्य सामग्री पर जाएं',
        copy: 'कॉपी करें',
        bookmarkSaved: 'बचाया गया',
        bookmarkThis: 'इस अनुच्छेद को बुकमार्क करें',
      },
      kn: {
        langLabel: 'ಭಾಷೆ',
        selectorAria: 'ಭಾಷೆ ಆಯ್ಕೆ ಮಾಡಿ',
        skipLink: 'ಮುಖ್ಯ ಸದ�seguirщении',
        hearMore: 'ಮತ್ತೆ ಓಡು',
        copy: 'ಕ Castilla',
        save: 'ಗೊ Schutz',
        askPlaceholder: 'ಸಂವಿಧಾನ ಬಗ್ಗೆ ಪ್ರಶ್ನೆ ಕೇಳಿ...',
        charLimit: ' / 1000',
        charWarn: 'ಎಚ್ಚರಿಕೆ',
        charLimit1000: ' / 1000',
        loading: 'लोड हो रहाರು…',
        error: 'ತಪ್ಪು',
        retry: 'ಬ Stuttಿ',
        skipToMain: 'ಮುಖ್ಯ ಸದ�seguirщении',
        greetingIntro: 'ಸಮವಿಧಾನ್ ಸಾತಿ ਵਿੱਚwelcome',
        greetingSubtitle: 'ನಾನು ನಿಮ್ಮ ಸವಿವಿಧಾನ ಪರಿಚಾರಕ ಯಾಗponde. ನಾನು ಖಂಡಗಳಲ್ಲಿ exploring, ಮೂಲ अधिकारಗಳನ್ನು ಅರ್ಥ attained ಅрыв modalities and the Constitution of India',
        greetingChip1: 'ಅನुच्छेद 14 ಏನು?',
        greetingChip2: 'ಅನucho 21 ಬಗ್ಗೆ ಹೇಳಿ',
        greetingChip3: 'ನjalaು obligations ಏನು?',
        greetingChip4: 'ಅನucho 32 attained',
        greetingChip5: 'ಅনucho 19 close cover करता है?',
        listenLabel: 'শুন',
        stopLabel: 'থাম',
        micListen: 'শোনামু',
        micSpeak: 'আবাজ',
        theme: 'ಥೀమ్',
        mood: 'ಮೂಡ',
        skipLinkAria: 'ಮुख್ಯ ಸದ�seguirirsi',
      },
      ta: {
        langLabel: 'மொழி',
        selectorAria: 'மொழியை விரும்பு',
        skipLink: 'அலாசரம் தொருக',
        hearMore: 'மே legends',
        copy: 'சட்டம양ம்',
        save: 'ச coul',
        askPlaceholder: 'மதுரை பேசttu...',
        charLimit: ' / 1000',
        charWarn: 'அ ',
        charLimit1000: ' / 1000',
        loading: 'சேமிப்பேற்றம்…',
        error: 'பிழை',
        retry: 'மீண்டும் ச ',
        skipToMain: 'அலாசரம் தொருக',
        greetingIntro: 'வரவேற்கிறோம் Samvidhan Saathi இல்',
        greetingSubtitle: 'நான் உங்கள் சவமிவித்தான் Coimbatore. அனுசிறiciais, मूल अधिकारಗಳನ್ನು ஆரโอธรรมात्म',
        greetingChip1: 'அनुच्छेद 14 என்ன?',
        greetingChip2: 'அनucho 21 ',
        greetingChip3: 'அधிகார obligations',
        greetingChip4: 'ಅनucho 32',
        greetingChip5: 'அनucho 19 coverage ',
        listenLabel: 'பெINCT',
        stopLabel: 'நestand',
        micListen: 'ஒலி ',
        micSpeak: 'வাণி',
        theme: '஥ீம்',
        mood: 'ம௦ட்',
        skipLinkAria: 'அலாசரம் தொருக',
      },
      te: {
        langLabel: 'భాష',
        selectorAria: 'భాష ఎంచుకో',
        skipLink: 'చief',
        hearMore: 'మ acrescentar',
        copy: 'కాపీ చేయ',
        save: 'లై ',
        askPlaceholder: ' సంభావ్య స ',
        charLimit: ' / 1000',
        charWarn: ' ',
        charLimit1000: ' / 1000',
        loading: 'ల leasedించు…',
        error: 'మ',
        retry: '',
        skipToMain: 'చief',
        greetingIntro: 'Samvidhan Saathi ',
        greetingSubtitle: 'నేను నా elaborate Constitutional',
        greetingChip1: 'Article 14 ఏంటి?',
        greetingChip2: 'Article 21 Beschreibung ',
        greetingChip3: ' obligations ',
        greetingChip4: 'Article 32',
        greetingChip5: 'Article 19 coverage ',
        listenLabel: 'వె SSC',
        stopLabel: 'STOP',
        micListen: 'SSC ',
        micSpeak: 'SSC ',
        theme: 'తీమ్',
        mood: 'మ affective',
        skipLinkAria: 'చief',
      },
    },
    // Map language codes to speech synthesis locales
    speechLangs: {
      en: 'en-IN',
      hi: 'hi-IN',
      kn: 'kn-IN',
      ta: 'ta-IN',
      te: 'te-IN',
    },

    /** Get translation for current or specified language */
    t(key) {
      const translations = this.translations[this.lang];
      return translations ? translations[key] : key;
    },

    /** Set language, persist to localStorage, update DOM */
    setLang(langCode) {
      if (!this.codes.includes(langCode)) return false;
      this.lang = langCode;
      localStorage.setItem('ss-lang', langCode);
      this.updateUI();
      return true;
    },

    /** Update DOM text attributes based on current language */
    updateUI() {
      // Update all elements with data-i18n attributes
      document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        el.textContent = this.t(key);
      });

      // Update placeholder text on textarea
      if (textarea && textarea.getAttribute('data-i18n-placeholder')) {
        textarea.setAttribute('placeholder', this.t('askPlaceholder'));
      }

      // Update speech locale
      this.updateSpeechLocale();

      // Update document dir if needed
      html.setAttribute('data-lang', langCode);
    },

    /** Update speechSynthesis language based on current lang */
    updateSpeechLocale() {
      if ('speechSynthesis' in window) {
        // Set the default speech language for future utterances
        const voices = window.speechSynthesis.getVoices();
        // Try to find a voice matching the language, otherwise set lang on utterances
        const lang = this.speechLangs[this.lang];
        if (voices.length > 0) {
          // Filter voices by language prefix
          const matchingVoice = voices.find(v => v.lang && v.lang.startsWith(this.lang));
          // Update mic button aria labels
          if (micBtn) {
            micBtn.setAttribute('aria-label', this.t(`mic${this.lang === 'en' ? '' : this.lang}`));
          }
        }
      }
    },

    /** Initialize language selector UI */
    initSelector() {
      // Create language selector dropdown
      const selector = document.createElement('div');
      selector.className = 'lang-selector';
      selector.setAttribute('role', 'button');
      selector.setAttribute('aria-label', this.t('selectorAria'));
      selector.setAttribute('aria-expanded', 'false');
      selector.innerHTML = `
        <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M9.293 5.293a1 1 0 111.414-1.414L10 6.707l2.293-2.293a1 1 0 011.414 1.414L11.414 8l-2.293 2.293a1 1 0 01-1.414 1.414L10 7.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.707 6l-1.293.707z"/></svg>
        <span class="current-lang" id="current-lang-display">${this.t(this.lang !== 'en' ? 'langLabel/' + this.lang : 'langLabel')}</span>
      `;

      // Language options
      const optionsHtml = this.codes.map(code => `
        <button class="lang-option" data-lang="${code}" role="option" aria-selected="false">
          ${code === 'en' ? 'English' : code === 'hi' ? 'हिन्दी' : code === 'kn' ? 'ಕನ್ನಡ' : code === 'ta' ? 'தமிழ்' : 'తెలుగు'}
        </button>
      `).join('');

      selector.insertAdjacentHTML('beforeend', `<div class="lang-options">${optionsHtml}</div>`);

      // Insert selector after theme button in header
      const header = document.querySelector('header');
      if (header && themeBtn) {
        themeBtn.parentNode.insertBefore(selector, themeBtn.nextSibling);
      }

      // Set initial display text
      const currentLangDisplay = selector.querySelector('#current-lang-display');
      if (currentLangDisplay) {
        // Show the language name in the current language's script if possible, otherwise English
        const langNames = {
          en: 'English',
          hi: 'हिन्दी',
          kn: 'ಕನ್ನಡ',
          ta: 'தமிழ்',
          te: 'తెలుగు'
        };
        currentLangDisplay.textContent = langNames[ i18n.lang ] || 'English';
      }

      // Handle option selection
      selector.addEventListener('click', (e) => {
        const option = e.target.closest('.lang-option');
        if (option) {
          const langCode = option.dataset.lang;
          i18n.setLang(langCode);
          // Update display text
          if (currentLangDisplay) {
            currentLangDisplay.textContent = codeLabels[ i18n.lang ] || 'English';
          }
        }
      });

      // Handle dropdown toggle
      selector.addEventListener('click', () => {
        const isExpanded = selector.getAttribute('aria-expanded') === 'true';
        selector.setAttribute('aria-expanded', !isExpanded);
      });

      // Close dropdown when clicking outside
      document.addEventListener('click', (e) => {
        if (!selector.contains(e.target)) {
          selector.setAttribute('aria-expanded', 'false');
        }
      });

      return selector;
    },
  };

  const STEP_ICONS = {
    Guard: `<svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 1.944A11.954 11.954 0 012.166 5C2.056 5.649 2 6.319 2 7c0 5.225 3.34 9.67 8 11.317C14.66 16.67 18 12.225 18 7c0-.682-.057-1.35-.166-2.001A11.954 11.954 0 0110 1.944z" clip-rule="evenodd"/></svg>`,
    Understand: `<svg viewBox="0 0 20 20" fill="currentColor"><path d="M9 9a2 2 0 114 0 2 2 0 01-4 0z"/><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-13a4 4 0 00-3.446 6.032l-1.261 1.26a1 1 0 101.414 1.415l1.261-1.261A4 4 0 1011 5z" clip-rule="evenodd"/></svg>`,
    Clarify: `<svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-1.731-1A3 3 0 0113 8a3.001 3.001 0 01-2 2.83V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clip-rule="evenodd"/></svg>`,
    Retrieve: `<svg viewBox="0 0 20 20" fill="currentColor"><path d="M7 3a1 1 0 000 2h6a1 1 0 100-2H7zM4 7a1 1 0 011-1h10a1 1 0 110 2H5a1 1 0 01-1-1zM2 11a2 2 0 012-2h12a2 2 0 012 2v4a2 2 0 01-2 2H4a2 2 0 01-2-2v-4z"/></svg>`,
    Verify: `<svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/></svg>`,
    Explain: `<svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clip-rule="evenodd"/></svg>`,
  };

  /* ═══════════════════════════════════════════════
     DOM REFS
     ═══════════════════════════════════════════════ */
  const $ = (sel) => document.querySelector(sel);
  const form = $('#ask-form');
  const textarea = $('#ask-input');
  // Set initial placeholder with i18n
  if (textarea) {
    textarea.setAttribute('data-i18n-placeholder', 'true');
    textarea.setAttribute('placeholder', i18n.t('askPlaceholder'));
  }
  const askBtn = $('#ask-btn');
  const charCount = $('#char-count');
  const progressBar = $('#progress-bar');
  const pipelineSection = $('#pipeline-section');
  const pipelineTrack = $('#pipeline-track');
  const resultMount = $('#result-mount');
  const themeBtn = $('#theme-btn');
  const micBtn = $('#mic-btn');
  const bgCanvas = $('#bg-canvas');
  const announcer = $('#announcer');
  const html = document.documentElement;
  // Add skip link if not present
  if (!$('#skip-link')) {
    const skipLink = document.createElement('a');
    skipLink.href = '#main-content';
    skipLink.id = 'skip-link';
    skipLink.className = 'skip-link';
    skipLink.setAttribute('data-i18n', 'skipLink');
    skipLink.style.position = 'absolute';
    skipLink.style.top = '-100px';
    skipLink.style.left = '5px';
    skipLink.style.background = 'var(--surface)';
    skipLink.style.padding = '8px 12px';
    skipLink.style.borderRadius = '4px';
    skipLink.style.zIndex = '1000';
    skipLink.style.transition = 'top 0.3s';
    skipLink.textContent = i18n.t('skipLink');
    document.body.insertBefore(skipLink, document.body.firstChild);
    const style = document.createElement('style');
    style.textContent = '.skip-link:focus { top: 5px; }';
    document.head.appendChild(style);
  }

  /* ═══════════════════════════════════════════════
     AMBIENT BACKGROUND CANVAS
     ═══════════════════════════════════════════════ */
  (() => {
    if (!bgCanvas) return;
    const ctx = bgCanvas.getContext('2d');
    let w, h, particles = [];

    const resize = () => {
      w = bgCanvas.width = window.innerWidth;
      h = bgCanvas.height = window.innerHeight;
    };

    const initParticles = () => {
      particles = Array.from({ length: 28 }, () => ({
        x: Math.random() * w, y: Math.random() * h,
        r: 60 + Math.random() * 120,
        dx: (Math.random() - .5) * .18,
        dy: (Math.random() - .5) * .18,
        hue: Math.random() > .5 ? 258 : 42,
        alpha: .03 + Math.random() * .05,
      }));
    };

    const draw = () => {
      ctx.clearRect(0, 0, w, h);
      particles.forEach(p => {
        const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r);
        grad.addColorStop(0, `hsla(${p.hue},60%,60%,${p.alpha})`);
        grad.addColorStop(1, `hsla(${p.hue},60%,60%,0)`);
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = grad;
        ctx.fill();
        p.x += p.dx; p.y += p.dy;
        if (p.x < -p.r) p.x = w + p.r;
        if (p.x > w + p.r) p.x = -p.r;
        if (p.y < -p.r) p.y = h + p.r;
        if (p.y > h + p.r) p.y = -p.r;
      });
      requestAnimationFrame(draw);
    };

    window.addEventListener('resize', () => { resize(); initParticles(); });
    resize(); initParticles(); draw();
  })();

  /* Raking light on folio cards */
  document.addEventListener('mousemove', (e) => {
    document.querySelectorAll('.folio-card').forEach(card => {
      const rect = card.getBoundingClientRect();
      const mx = ((e.clientX - rect.left) / rect.width * 100).toFixed(1) + '%';
      const my = ((e.clientY - rect.top) / rect.height * 100).toFixed(1) + '%';
      card.style.setProperty('--mx', mx);
      card.style.setProperty('--my', my);
    });
  });

  /* ═══════════════════════════════════════════════
     STATE
     ═══════════════════════════════════════════════ */
  const sessionId = crypto?.randomUUID?.() ?? String(Date.now());
  let pendingClarification = null;
  let inFlight = false;
  let lastQuery = '';
  let bookmarks = JSON.parse(localStorage.getItem('ss-bookmarks') || '[]');

  const announce = (msg) => { if (announcer) announcer.textContent = msg; };

  /* ═══════════════════════════════════════════════
     THEME + MOOD
     ═══════════════════════════════════════════════ */
  const savedTheme = localStorage.getItem('ss-theme') || 'light';
  const savedMood = localStorage.getItem('ss-mood') || 'manuscript';
  html.setAttribute('data-theme', savedTheme);
  html.setAttribute('data-mood', savedMood);

  if (themeBtn) {
    themeBtn.setAttribute('data-i18n', 'theme');
    themeBtn.addEventListener('click', () => {
      const dark = html.getAttribute('data-theme') === 'dark';
      const next = dark ? 'light' : 'dark';
      html.setAttribute('data-theme', next);
      localStorage.setItem('ss-theme', next);
    });
  }

  document.querySelectorAll('.mood-btn').forEach(btn => {
    if (btn.dataset.mood === savedMood) btn.classList.add('active');
    btn.addEventListener('click', () => {
      document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      html.setAttribute('data-mood', btn.dataset.mood);
      localStorage.setItem('ss-mood', btn.dataset.mood);
    });
  });

  /* ═══════════════════════════════════════════════
     CHARACTER COUNTER
     ═══════════════════════════════════════════════ */
  if (textarea && charCount) {
    textarea.addEventListener('input', () => {
      const n = textarea.value.length;
      charCount.textContent = `${n} / 1000`;
      charCount.className = 'char-count' + (n > 950 ? ' limit' : n > 800 ? ' warn' : '');
    });
  }

  /* ═══════════════════════════════════════════════
     PROGRESS BAR
     ═══════════════════════════════════════════════ */
  const startProgress = () => {
    if (!progressBar) return;
    progressBar.className = 'progress-bar loading';
  };
  const endProgress = () => {
    if (!progressBar) return;
    progressBar.className = 'progress-bar done';
    setTimeout(() => { progressBar.className = 'progress-bar'; }, 700);
  };

  /* ═══════════════════════════════════════════════
     PIPELINE RENDER
     ═══════════════════════════════════════════════ */
  const STEP_ORDER = ['Guard', 'Understand', 'Clarify', 'Retrieve', 'Verify', 'Explain'];

  const renderPipeline = (steps) => {
    if (!pipelineSection || !pipelineTrack) return;
    pipelineSection.hidden = false;
    pipelineTrack.innerHTML = '';

    steps.forEach((step, i) => {
      const li = document.createElement('li');
      li.className = `pipeline-step ${step.status || 'skipped'}`;
      li.style.animationDelay = `${i * 80}ms`;

      const marker = document.createElement('div');
      marker.className = 'step-marker';
      if (step.status === 'done') {
        marker.innerHTML = `<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/></svg>`;
      } else if (step.status === 'stopped') {
        marker.innerHTML = `<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd"/></svg>`;
      } else if (step.status === 'running') {
        marker.innerHTML = STEP_ICONS[step.name] || String(i + 1);
      } else {
        marker.textContent = String(i + 1);
      }

      const label = document.createElement('span');
      label.className = 'step-label';
      label.textContent = step.name;

      const detail = document.createElement('span');
      detail.className = 'step-detail';
      detail.textContent = step.summary || '';

      li.append(marker, label, detail);
      pipelineTrack.append(li);
    });
  };

  /* ═══════════════════════════════════════════════
     AGENT REASONING TRACE PANEL
     ═══════════════════════════════════════════════ */
  const renderAgentTrace = (agentSteps) => {
    if (!resultMount) return;

    // Remove any existing trace so we always re-render fresh for new steps
    const existing = $('#agent-trace');
    if (existing) existing.remove();

    const tracePanel = document.createElement('div');
    tracePanel.id = 'agent-trace';
    tracePanel.className = 'pipeline-section';
    // Keep the panel visible whenever agent steps exist; toggle only hides the step list
    tracePanel.hidden = false;
    tracePanel.innerHTML = `
      <div class="section-eyebrow">Agent Reasoning Trace</div>
      <button class="ghost-btn toggle-trace-btn" style="margin-bottom: .75rem; padding: .25rem .5rem; font-size: .75rem;">
        🧠 Hide Trace
      </button>
      <ol class="agent-steps" start="1" style="margin: 0; padding-left: 1.25rem;"></ol>
    `;
    resultMount.parentNode.insertBefore(tracePanel, resultMount);

    const toggleBtn = tracePanel.querySelector('.toggle-trace-btn');
    const stepsList = tracePanel.querySelector('.agent-steps');

    let isOpen = true;
    const toggleTrace = () => {
      isOpen = !isOpen;
      stepsList.style.display = isOpen ? 'block' : 'none';
      toggleBtn.textContent = isOpen ? '🧠 Hide Trace' : '🧠 Show Trace';
    };

    toggleBtn.addEventListener('click', toggleTrace);

    // Close on esc
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && isOpen) {
        toggleTrace();
      }
    });

    renderAgentSteps(stepsList, agentSteps);
  };

  const renderAgentSteps = (stepsList, agentSteps) => {
    if (!stepsList || !agentSteps) return;
    stepsList.innerHTML = '';

    if (!agentSteps || agentSteps.length === 0) {
      const li = document.createElement('li');
      li.style.fontSize = '.75rem';
      li.style.color = 'var(--text-muted)';
      li.textContent = 'No agent steps recorded.';
      stepsList.appendChild(li);
      return;
    }

    agentSteps.forEach((s) => {
      const li = document.createElement('li');
      li.style.fontSize = '.75rem';
      li.style.marginBottom = '.4rem';
      li.style.color = 'var(--text)';

      const toolName = s.tool.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
      li.innerHTML = `
        <div style="font-weight: 600; color: var(--primary); margin-bottom: .2rem;">
          Step ${s.step}: ${toolName}
        </div>
        <div style="font-size: .65rem; color: var(--text-muted); margin-bottom: .1rem;">
          Latency: ${s.latency_ms}ms | Retry: ${s.retry}/${s.note ? 'yes' : 'no'}
        </div>
        <div style="font-size: .6rem; color: var(--text-muted);">
          <span title="Input:">${JSON.stringify(s.input).substring(0, 80)}${JSON.stringify(s.input).length > 80 ? '…' : ''}</span>
          <span style="margin-left: 1ch;">→</span>
          <span title="Output:">${JSON.stringify(s.output).substring(0, 80)}${JSON.stringify(s.output).length > 80 ? '…' : ''}</span>
        </div>
        ${s.note ? `<div style="font-size: .55rem; color: var(--accent-dark); margin-top: .1rem; font-style: italic;">⚠ ${s.note}</div>` : ''}
      `;
      stepsList.appendChild(li);
    });
  };

  /* ═══════════════════════════════════════════════
     ELEMENT FACTORY
     ═══════════════════════════════════════════════ */
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = String(text);
    return node;
  };

  /* ═══════════════════════════════════════════════
     ARTICLE CARD RENDER
     ═══════════════════════════════════════════════ */
  const renderCard = (art, index) => {
    const folio = el('div', 'folio');
    folio.style.animationDelay = `${index * 150}ms`;

    const card = el('div', 'folio-card');
    // Raking light layer
    card.insertAdjacentHTML('beforeend', '<div class="raking-light" aria-hidden="true"></div>');

    const body = el('div', 'folio-body');

    // Kicker
    body.append(el('p', 'article-kicker', art.part || 'Constitution of India'));

    // Title row
    const titleRow = el('div', 'article-title-row');
    titleRow.append(el('h3', 'article-name',
      `Article ${art.article_no}${art.title ? ' · ' + art.title : ''}`
    ));

    // Action buttons
    const actions = el('div', 'article-actions');

    // Copy
    const copyBtn = el('button', 'action-btn', '');
    copyBtn.type = 'button';
    copyBtn.title = 'Copy quote';
    copyBtn.setAttribute('data-i18n', 'copy');
    copyBtn.setAttribute('aria-label', i18n.t('copy'));
    copyBtn.innerHTML = `<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M8 3a1 1 0 011-1h2a1 1 0 110 2H9a1 1 0 01-1-1z"/><path d="M6 3a2 2 0 00-2 2v11a2 2 0 002 2h8a2 2 0 002-2V5a2 2 0 00-2-2 3 3 0 01-3 3H9a3 3 0 01-3-3z"/></svg><span>Copy</span>`;
    copyBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(art.quote || '');
        copyBtn.classList.add('copied');
        copyBtn.querySelector('span').textContent = 'Copied!';
        setTimeout(() => {
          copyBtn.classList.remove('copied');
          copyBtn.querySelector('span').textContent = 'Copy';
        }, 2000);
        announce('Quote copied to clipboard.');
      } catch { announce('Could not copy.'); }
    });
    actions.append(copyBtn);

    // Bookmark
    const bookmarkBtn = el('button', 'action-btn', '');
    bookmarkBtn.type = 'button';
    const isBookmarked = bookmarks.some(b => b.id === art.article_no);
    bookmarkBtn.setAttribute('data-i18n', 'bookmark');
    bookmarkBtn.setAttribute('aria-label', isBookmarked ? i18n.t('bookmarkSaved') : i18n.t('bookmarkThis'));
    bookmarkBtn.title = isBookmarked ? i18n.t('bookmarkSaved') : i18n.t('bookmarkThis');
    bookmarkBtn.innerHTML = `<svg viewBox="0 0 20 20" fill="${isBookmarked ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="${isBookmarked ? 0 : 1.5}" aria-hidden="true"><path d="M5 4a2 2 0 012-2h6a2 2 0 012 2v14l-5-2.5L5 18V4z"/></svg><span>${isBookmarked ? 'Saved' : 'Save'}</span>`;
    bookmarkBtn.addEventListener('click', () => {
      const idx = bookmarks.findIndex(b => b.id === art.article_no);
      if (idx === -1) {
        bookmarks.push({ id: art.article_no, title: art.title || `Article ${art.article_no}`, query: lastQuery });
        bookmarkBtn.querySelector('span').textContent = 'Saved';
        bookmarkBtn.querySelector('svg').setAttribute('fill', 'currentColor');
        bookmarkBtn.querySelector('svg').setAttribute('stroke-width', '0');
      } else {
        bookmarks.splice(idx, 1);
        bookmarkBtn.querySelector('span').textContent = 'Save';
        bookmarkBtn.querySelector('svg').setAttribute('fill', 'none');
        bookmarkBtn.querySelector('svg').setAttribute('stroke-width', '1.5');
      }
      localStorage.setItem('ss-bookmarks', JSON.stringify(bookmarks));
      renderBookmarksStrip();
    });
    actions.append(bookmarkBtn);

    // Listen — sequential chunked speech with proper stop/reset
    if ('speechSynthesis' in window) {
      const listenBtn = el('button', 'action-btn', '');
      listenBtn.type = 'button';
      listenBtn.title = i18n.t('listenLabel');
      listenBtn.setAttribute('aria-label', i18n.t('listenLabel'));
      listenBtn.innerHTML = `<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M9.383 3.076A1 1 0 0110 4v12a1 1 0 01-1.707.707L4.586 13H2a1 1 0 01-1-1V8a1 1 0 011-1h2.586l3.707-3.707a1 1 0 011.09-.217zM14.657 2.929a1 1 0 011.414 0A9.972 9.972 0 0119 10a9.972 9.972 0 01-2.929 7.071 1 1 0 01-1.414-1.414A7.971 7.971 0 0017 10c0-2.21-.894-4.208-2.343-5.657a1 1 0 010-1.414zm-2.829 2.828a1 1 0 011.415 0A5.983 5.983 0 0115 10a5.984 5.984 0 01-1.757 4.243 1 1 0 01-1.415-1.415A3.984 3.984 0 0013 10a3.983 3.983 0 00-1.172-2.828 1 1 0 010-1.415z" clip-rule="evenodd"/></svg><span>Listen</span>`;

      let speaking = false;

      const resetListen = () => {
        speaking = false;
        listenBtn.querySelector('span').textContent = 'Listen';
        listenBtn.setAttribute('aria-pressed', 'false');
      };

      const speakSequential = (segments) => {
        // Split into browser-safe chunks of ≤180 chars at word boundaries
        const chunks = [];
        segments.forEach(seg => {
          if (!seg || !seg.trim()) return;
          const words = seg.trim().split(/\s+/);
          let current = '';
          words.forEach(word => {
            if ((current + ' ' + word).trim().length > 180) {
              if (current.trim()) chunks.push(current.trim());
              current = word;
            } else {
              current = current ? current + ' ' + word : word;
            }
          });
          if (current.trim()) chunks.push(current.trim());
        });

        if (!chunks.length) { resetListen(); return; }

        let idx = 0;
        const speakNext = () => {
          if (!speaking || idx >= chunks.length) { resetListen(); return; }
          const utter = new SpeechSynthesisUtterance(chunks[idx]);
          utter.lang = i18n.speechLangs[i18n.lang] || 'en-IN';
          utter.rate = 0.95;
          utter.pitch = 1.0;
          utter.onend = () => { idx++; speakNext(); };
          utter.onerror = (e) => {
            // 'interrupted' fires when user stops — treat as normal stop
            if (e.error !== 'interrupted') {
              console.warn('Speech error:', e.error);
            }
            resetListen();
          };
          window.speechSynthesis.speak(utter);
        };
        speakNext();
      };

      listenBtn.addEventListener('click', () => {
        if (speaking) {
          window.speechSynthesis.cancel();
          resetListen();
          return;
        }
        speaking = true;
        listenBtn.querySelector('span').textContent = 'Stop';
        listenBtn.setAttribute('aria-pressed', 'true');

        // Build what to say: title, then quote, then explanation if present
        const segments = [
          `Article ${art.article_no}.${art.title ? ' ' + art.title + '.' : ''}`,
          'Official constitutional text.',
          art.quote || '',
        ];
        if (art.explanation && !art.explanation.toLowerCase().includes('unavailable')) {
          segments.push('Plain language explanation.');
          segments.push(art.explanation);
        }
        segments.push(`Source: Article ${art.article_no}, ${art.part || 'Constitution of India'}.`);

        speakSequential(segments);
      });
      actions.append(listenBtn);
    }

    titleRow.append(actions);
    body.append(titleRow);

    // Quote block
    const quoteBlock = el('div', 'block block-quote');
    quoteBlock.append(el('p', 'block-label', 'Quote — verbatim constitutional text'));
    const quoteText = el('pre', 'quote-text', art.quote || '');
    quoteBlock.append(quoteText);
    body.append(quoteBlock);

    // Explanation block
    const explBlock = el('div', 'block block-explanation');
    explBlock.append(el('p', 'block-label', 'AI-generated explanation'));
    const explText = el('p',
      'explanation-text' + (art.explanation ? '' : ' unavailable'),
      art.explanation || 'Explanation unavailable — please read the quote above.'
    );
    explBlock.append(explText);
    body.append(explBlock);

    // Source stamp
    const srcBlock = el('div', 'block block-source');
    const stamp = el('div', 'source-stamp');
    stamp.innerHTML = `<span class="stamp-article">Art. ${art.article_no}</span><span class="stamp-part">${art.part || 'Constitution'}</span>`;
    const srcMeta = el('div', 'source-meta');
    srcMeta.innerHTML = `<strong>${art.title ? art.title + ' · ' : ''}Article ${art.article_no}</strong><br>${art.part || ''}<br>${art.source || 'Constitution of India (SQLite)'}`;
    srcBlock.append(stamp, srcMeta);
    body.append(srcBlock);

    card.append(body);
    folio.append(card);
    return folio;
  };

  /* ═══════════════════════════════════════════════
     BOOKMARKS STRIP
     ═══════════════════════════════════════════════ */
  const renderBookmarksStrip = () => {
    const existing = resultMount?.querySelector('.bookmarks-strip');
    if (existing) existing.remove();
    if (!bookmarks.length || !resultMount) return;

    const strip = el('div', 'bookmarks-strip');
    strip.setAttribute('aria-label', 'Saved Articles');
    bookmarks.forEach(bm => {
      const chip = el('button', 'bookmark-chip', `📌 Art. ${bm.id}`);
      chip.type = 'button';
      chip.title = bm.title;
      chip.addEventListener('click', () => {
        if (textarea) textarea.value = `What does Article ${bm.id} say?`;
        submitQuery(`What does Article ${bm.id} say?`);
      });
      strip.append(chip);
    });
    resultMount.append(strip);
  };

  /* ═══════════════════════════════════════════════
     RENDER RESPONSE
     ═══════════════════════════════════════════════ */
  const renderLoading = () => {
    if (resultMount) {
      resultMount.setAttribute('aria-busy', 'true');
      resultMount.innerHTML = `
        <div class="skeleton">
          <div class="skeleton-card">
            <div class="bar h-lg w-30"></div>
            <div class="bar w-80"></div>
            <div class="bar w-60"></div>
            <div class="bar w-80"></div>
          </div>
          <div class="skeleton-card">
            <div class="bar h-lg w-30"></div>
            <div class="bar w-60"></div>
            <div class="bar w-80"></div>
          </div>
        </div>`;
    }

    const skeletonSteps = STEP_ORDER.map(name => ({
      name, status: 'skipped', summary: 'Waiting…'
    }));
    skeletonSteps[0].status = 'running';
    skeletonSteps[0].summary = 'Checking query…';
    renderPipeline(skeletonSteps);
  };

  const renderResponse = (data) => {
    if (!resultMount) return;
    resultMount.setAttribute('aria-busy', 'false');
    resultMount.innerHTML = '';

    renderPipeline(data.steps || []);

    if (data.type === 'clarify') {
      pendingClarification = lastQuery;
      const notice = el('div', 'notice');
      notice.append(
        el('p', 'notice-title', 'One quick clarification'),
        el('p', 'notice-body', data.message)
      );
      resultMount.append(notice);
      if (textarea) textarea.focus();

    } else if (data.type === 'refuse') {
      const notice = el('div', 'notice danger');
      notice.append(
        el('p', 'notice-title', 'Outside scope'),
        el('p', 'notice-body', data.message)
      );
      resultMount.append(notice);

    } else if (data.type === 'insufficient') {
      const notice = el('div', 'notice warn');
      notice.append(
        el('p', 'notice-title', 'Not enough evidence'),
        el('p', 'notice-body', data.message)
      );
      // Diagnostic hint: if retrieval genuinely found nothing, point the
      // user (and the operator) at the /health endpoint
      const hint = el('p', 'notice-body');
      hint.style.fontSize = '0.8125rem';
      hint.style.color = 'var(--text-muted)';
      fetch('/health').then(r => r.json()).then(h => {
        if (h.sqlite_articles === 0) {
          hint.textContent = `Index problem detected — SQLite database is empty (${h.sqlite_articles} articles). The pre-built db/ folder is missing on this server. Check /health for details.`;
        } else {
          hint.textContent = `Index is populated (SQLite: ${h.sqlite_articles} articles). Try rephrasing with more specific constitutional terms.`;
        }
      }).catch(() => {});
      notice.append(hint);
      resultMount.append(notice);

    } else if (data.type === 'answer') {
      if (data.message) resultMount.append(el('p', 'answer-intro', data.message));

      const grid = el('div', 'articles-grid');
      (data.articles || []).forEach((art, i) => grid.append(renderCard(art, i)));
      resultMount.append(grid);

      if (data.part_iii_note) {
        resultMount.append(el('p', 'part-iii-note', data.part_iii_note));
      }
    }

    // Render agent reasoning trace panel if agent_steps are present
    if (data.agent_steps && data.agent_steps.length > 0) {
      renderAgentTrace(data.agent_steps);
    }

    if (data.disclaimer) {
      resultMount.append(el('p', 'disclaimer', data.disclaimer));
    }

    renderBookmarksStrip();
    announce('Response ready.');
  };

  const renderError = (msg) => {
    if (!resultMount) return;
    resultMount.setAttribute('aria-busy', 'false');
    const notice = el('div', 'notice danger');
    const retryBtn = el('button', 'ghost-btn', 'Retry');
    retryBtn.type = 'button';
    retryBtn.addEventListener('click', () => submitQuery(lastQuery));
    notice.append(
      el('p', 'notice-title', 'Something went wrong'),
      el('p', 'notice-body', msg || 'Server or network error. Please try again.'),
      retryBtn
    );
    resultMount.innerHTML = '';
    resultMount.append(notice);
    resultMount.append(el('p', 'disclaimer', DEFAULT_DISCLAIMER));
  };

  /* ═══════════════════════════════════════════════
     SUBMIT
     ═══════════════════════════════════════════════ */
  let reqSeq = 0;

  const submitQuery = async (rawQuery) => {
    const query = (rawQuery || '').trim();
    if (!query || inFlight) return;

    inFlight = true;
    lastQuery = query;
    const mySeq = ++reqSeq;

    if (askBtn) askBtn.disabled = true;
    html.setAttribute('data-state', 'loading');
    startProgress();
    renderLoading();

    // Scroll results into view
    document.getElementById('pipeline-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });

    const payload = {
      query,
      session_id: sessionId,
      pending_clarification: pendingClarification,
      lang: i18n.lang,
    };

    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (mySeq !== reqSeq) return;
      endProgress();

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        renderError(err.detail || `Request failed (${res.status}).`);
        html.setAttribute('data-state', 'server_error');
        return;
      }

      const data = await res.json();
      if (mySeq !== reqSeq) return;

      if (data.type !== 'clarify') pendingClarification = null;

      html.setAttribute('data-state', data.type === 'answer' ? 'answer' :
        data.type === 'clarify' ? 'clarify' :
          data.type === 'refuse' ? 'refuse' :
            data.type === 'insufficient' ? 'insufficient' : 'idle');

      renderResponse(data);

    } catch {
      if (mySeq !== reqSeq) return;
      endProgress();
      renderError('Network error — could not reach the server.');
      html.setAttribute('data-state', 'server_error');
    } finally {
      if (mySeq === reqSeq) {
        inFlight = false;
        if (askBtn) askBtn.disabled = false;
      }
    }
  };

  /* ═══════════════════════════════════════════════
     FORM EVENTS
     ═══════════════════════════════════════════════ */
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      submitQuery(textarea?.value);
    });
  }

  if (textarea) {
    textarea.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        submitQuery(textarea.value);
      }
    });
  }

  document.querySelectorAll('.chip').forEach(chip => {
    chip.addEventListener('click', () => {
      if (textarea) textarea.value = chip.textContent || '';
      submitQuery(chip.textContent);
    });
  });

  /* ═══════════════════════════════════════════════
     VOICE INPUT
     ═══════════════════════════════════════════════ */
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (micBtn) {
    micBtn.setAttribute('data-i18n', 'mic');
    if (!SpeechRec || !textarea) {
      micBtn.hidden = true;
    } else {
      const rec = new SpeechRec();
      rec.lang = i18n.speechLangs[i18n.lang] || 'en-IN';
      rec.interimResults = true;
      rec.continuous = false;
      let listening = false;

      micBtn.addEventListener('click', () => {
        if (listening) { rec.stop(); return; }
        if (textarea.value.trim() &&
          !window.confirm('Replace existing text with voice input?')) return;
        listening = true;
        micBtn.classList.add('listening');
        micBtn.setAttribute('aria-pressed', 'true');
        micBtn.querySelector('span').textContent = i18n.t('micListen');
        rec.start();
      });

      rec.addEventListener('result', (e) => {
        const t = Array.from(e.results).map(r => r[0].transcript).join(' ');
        textarea.value = t;
        // Fire input event to update char counter
        textarea.dispatchEvent(new Event('input'));
      });

      const stopMic = () => {
        listening = false;
        micBtn.classList.remove('listening');
        micBtn.setAttribute('aria-pressed', 'false');
        micBtn.querySelector('span').textContent = i18n.t('micSpeak');
      };
      rec.addEventListener('end', stopMic);
      rec.addEventListener('error', stopMic);
    }
  }

  /* ═══════════════════════════════════════════════
     INIT — render saved bookmarks on load
     ═══════════════════════════════════════════════ */
  renderBookmarksStrip();
  i18n.initSelector();
  renderExploreArticles();

  /* ═══════════════════════════════════════════════
     PROACTIVE GREETING ON PAGE LOAD
     ═══════════════════════════════════════════════ */
  const greetingShown = localStorage.getItem('ss-greetingShown');
  if (!greetingShown) {
    // Show greeting after a brief delay
    setTimeout(() => {
      if (!textarea || inFlight) return;
      const greetingContainer = document.createElement('div');
      greetingContainer.className = 'greeting-banner';
      greetingContainer.innerHTML = `
        <div class="greeting-content">
          <div class="greeting-intro">${i18n.t('greetingIntro')}</div>
          <div class="greeting-subtitle">${i18n.t('greetingSubtitle')}</div>
          <div class="greeting-chips">
            ${i18n.t('greetingChip1')}
            ${i18n.t('greetingChip2')}
            ${i18n.t('greetingChip3')}
            ${i18n.t('greetingChip4')}
            ${i18n.t('greetingChip5')}
          </div>
        </div>
      `;
      // Insert before explore articles or at top of resultMount
      const exploreContainer = $('#explore-articles');
      if (exploreContainer && exploreContainer.parentNode) {
        exploreContainer.parentNode.insertBefore(greetingContainer, exploreContainer);
      } else if (resultMount && resultMount.parentNode) {
        resultMount.parentNode.insertBefore(greetingContainer, resultMount);
      }
      // Mark greeting as shown
      localStorage.setItem('ss-greetingShown', 'true');
    }, 500);
  }

  /* ═══════════════════════════════════════════════
     TRANSLATE ON LANGUAGE SWITCH
     ═══════════════════════════════════════════════ */
  // Re-initialize i18n after language change updates all UI text
  const originalSetLang = i18n.setLang;
  i18n.setLang = function(langCode) {
    const result = originalSetLang.call(this, langCode);
    // Re-apply greeting if it was shown before language switch
    if (result) {
      // The greeting banner text will update automatically via data-i18n
      // But we need to re-insert with new language
      const existing = document.querySelector('.greeting-banner');
      if (existing) {
        existing.remove();
        // Re-show greeting with new language
        setTimeout(() => {
          if (!textarea || inFlight) return;
          const greetingContainer = document.createElement('div');
          greetingContainer.className = 'greeting-banner';
          greetingContainer.innerHTML = `
            <div class="greeting-content">
              <div class="greeting-intro">${i18n.t('greetingIntro')}</div>
              <div class="greeting-subtitle">${i18n.t('greetingSubtitle')}</div>
              <div class="greeting-chips">
                ${i18n.t('greetingChip1')}
                ${i18n.t('greetingChip2')}
                ${i18n.t('greetingChip3')}
                ${i18n.t('greetingChip4')}
                ${i18n.t('greetingChip5')}
              </div>
            </div>
          `;
          const exploreContainer = $('#explore-articles');
          if (exploreContainer && exploreContainer.parentNode) {
            exploreContainer.parentNode.insertBefore(greetingContainer, exploreContainer);
          } else if (resultMount && resultMount.parentNode) {
            resultMount.parentNode.insertBefore(greetingContainer, resultMount);
          }
        }, 100);
      }
    }
    return result;
  };

  /* ═══════════════════════════════════════════════
     EXPLORE ARTICLES — hardcoded key Articles
     ═══════════════════════════════════════════════ */
  function renderExploreArticles() {
    const container = $('#explore-articles');
    if (!container) return;

    const exploreData = [
      {
        article_no: '14',
        title: 'Equality before law',
        quote: 'The State shall not deny to any person equality before the law or the equal protection of the laws within the territory of India.',
        explanation: 'Article 14 guarantees equality before law and equal protection of laws to all persons. It prohibits arbitrary discrimination and ensures that similarly situated persons are treated alike.',
        part: 'Part III — Fundamental Rights',
        source: 'Constitution of India'
      },
      {
        article_no: '19',
        title: 'Protection of certain rights regarding freedom of speech, etc.',
        quote: 'All citizens shall have the right to freedom of speech and expression; to assemble peaceably and without arms; to form associations or unions; to move freely throughout the territory of India; to reside and settle in any part of the territory of India; and to practise any profession, or to carry on any occupation, trade or business.',
        explanation: 'Article 19 guarantees six fundamental freedoms to citizens: speech and expression, assembly, association, movement, residence, and profession. These freedoms are subject to reasonable restrictions.',
        part: 'Part III — Fundamental Rights',
        source: 'Constitution of India'
      },
      {
        article_no: '21',
        title: 'Protection of life and personal liberty',
        quote: 'No person shall be deprived of his life or personal liberty except according to procedure established by law.',
        explanation: 'Article 21 is the heart of fundamental rights. It protects life and personal liberty from arbitrary state action. The Supreme Court has expanded this to include right to privacy, dignity, health, education, shelter, and a clean environment.',
        part: 'Part III — Fundamental Rights',
        source: 'Constitution of India'
      },
      {
        article_no: '32',
        title: 'Remedies for enforcement of rights conferred by this Part',
        quote: 'The right to move the Supreme Court by appropriate proceedings for the enforcement of the rights conferred by this Part is guaranteed. The Supreme Court shall have power to issue directions or orders or writs, including writs in the nature of habeas corpus, mandamus, prohibition, quo warranto and certiorari, whichever may be appropriate, for the enforcement of any of the rights conferred by this Part.',
        explanation: 'Article 32 is the "heart and soul" of the Constitution (Dr. Ambedkar). It provides the right to constitutional remedies — citizens can directly approach the Supreme Court to enforce their fundamental rights through writs.',
        part: 'Part III — Fundamental Rights',
        source: 'Constitution of India'
      },
      {
        article_no: '51A',
        title: 'Fundamental Duties',
        quote: 'It shall be the duty of every citizen of India — (a) to abide by the Constitution and respect its ideals and institutions, the National Flag and the National Anthem; (b) to cherish and follow the noble ideals which inspired our national struggle for freedom; (c) to uphold and protect the sovereignty, unity and integrity of India; ...',
        explanation: 'Article 51A lists 11 fundamental duties of citizens, added by the 42nd Amendment (1976) and 86th Amendment (2002). These are moral obligations — not legally enforceable but guide civic responsibility.',
        part: 'Part IVA — Fundamental Duties',
        source: 'Constitution of India'
      }
    ];

    exploreData.forEach((art, i) => {
      const folio = renderCard(art, i);
      container.append(folio);
    });
  }

})();
