(() => {
  'use strict';

  /* ══════════════════════════════════════════════
     MULTILINGUAL & THEME SUPPORT
     ══════════════════════════════════════════════ */
  const i18nCodes = ['en', 'hi', 'kn', 'ta', 'te'];
  const themes = ['dark', 'light', 'navy', 'emerald'];
  const themeLabels = {
    dark: 'Midnight Gold',
    light: 'Parchment',
    navy: 'Royal Navy',
    emerald: 'Heritage Emerald'
  };

  const translations = {
    en: {
      eyebrow: 'Constitutional awareness assistant',
      heroTitle: 'Ask the <span class="gradient-text">Constitution<br>of India</span> anything',
      heroLede: 'Every answer reveals verbatim Article text, plain-language translation, and constitutional context.',
      greetingTitle: 'Namaste! I am Samvidhan Saathi',
      greetingText: ', your constitutional guide. Ask me about Fundamental Rights, Articles, Duties, or legal principles. I provide verbatim Article text and explanations.',
      askPlaceholder: 'What does the Constitution say about equality?',
      askBtn: 'Ask Saathi',
      micSpeak: 'Speak',
      micListen: 'Listening...',
      exploreTitle: 'Explore Featured Articles & Folio Cards',
      exploreSubtitle: 'Browse core pillars of the Constitution of India.',
      readFolio: 'Read Folio →',
      chip1: 'What are Fundamental Rights?',
      chip2: 'Article 21: Life & Liberty',
      chip3: 'Directive Principles of State Policy',
      chip4: 'Fundamental Duties',
      chip5: 'Article 14: Equality before Law',
      scrollHint: 'Scroll to Explore Featured Articles & Folio Cards',
    },
    hi: {
      eyebrow: 'संवैधानिक जागरूकता सहायक',
      heroTitle: 'भारत के <span class="gradient-text">संविधान<br>से</span> कुछ भी पूछें',
      heroLede: 'हर उत्तर सटीक अनुच्छेद पाठ, सरल भाषा में अनुवाद और संवैधानिक संदर्भ प्रकट करता है।',
      greetingTitle: 'नमस्ते! मैं संविधान साथी हूँ',
      greetingText: ', आपका संवैधानिक मार्गदर्शक। मुझसे मौलिक अधिकारों, अनुच्छेदों, कर्तव्यों या कानूनी सिद्धांतों के बारे में पूछें।',
      askPlaceholder: 'संविधान समानता के बारे में क्या कहता है?',
      askBtn: 'साथी से पूछें',
      micSpeak: 'बोलें',
      micListen: 'सुन रहा हूँ...',
      exploreTitle: 'विशेष रुप से प्रदर्शित अनुच्छेद और फोलियो कार्ड देखें',
      exploreSubtitle: 'भारत के संविधान के मूल स्तंभों को ब्राउज़ करें।',
      readFolio: 'फोलियो पढ़ें →',
      chip1: 'मौलिक अधिकार क्या हैं?',
      chip2: 'अनुच्छेद 21: जीवन और स्वतंत्रता',
      chip3: 'राज्य नीति के निर्देशक सिद्धांत',
      chip4: 'मौलिक कर्तव्य',
      chip5: 'अनुच्छेद 14: कानून के समक्ष समानता',
      scrollHint: 'विशेष लेख देखने के लिए नीचे स्क्रॉल करें',
    },
    kn: {
      eyebrow: 'ಸಂವಿಧಾನ ಜಾಗೃತಿ ಸಹಾಯಕ',
      heroTitle: 'ಭಾರತದ <span class="gradient-text">ಸಂವಿಧಾನವನ್ನು<br>ಏನಾದರೂ</span> ಕೇಳಿ',
      heroLede: 'ಪ್ರತಿ Vittu ನಿಖರವಾದ ವಿಧಿ ಪಠ್ಯ, ಸರಳ bahasaelayanAnuvAdakke katikaBahasa, ಸಾಂವಿಧಾನಿಕ ಸಂದರ್ಭವ뤄ಪಡಿಸುತ್ತದೆ.',
      greetingTitle: 'ನಮಸ್ತೆ! ನಾನು ಸಂವಿಧಾನ ಸಾಥಿ',
      greetingText: ', ನಿಮ್ಮ ಸಾಂವಿಧಾನಿಕ ಮಾರ್ಗದರ್ಶಿ. ಮೂಲಭೂತ ಹಕ್ಕులు, ವಿಧಿಗಳು, ಕರ್ತವ್ಯಗಳ ಬಗ್ಗೆ ನನ್ನನ್ನು ಕೇಳಿ.',
      askPlaceholder: 'ಸಂವಿಧಾನವು ಸಮಾನತೆಯ ಬಗ್ಗೆ ಏನು ಹೇಳುತ್ತದೆ?',
      askBtn: 'ಸಾಥಿಯನ್ನು ಕೇಳಿ',
      micSpeak: 'ಮಾತನಾಡಿ',
      micListen: 'ಕೇಳುತ್ತಿದೆ...',
      exploreTitle: 'ಪ್ರಮುಖ ವಿಧಿಗಳು ಮತ್ತು ಫೋಲಿಯೋಕಾರ್ಡ್‌ಗಳನ್ನು ಅನ್ವೇಷಿಸಿ',
      exploreSubtitle: 'ಭಾರತದ ಸಂವಿಧಾನದ ಪ್ರಮುಖ ಸ್ತomboಗಳನ್ನು Bruss ಮಾಡಿ.',
      readFolio: 'ಫೋಲಿಯೋ ಓದಿ →',
      chip1: 'ಮೂಲಭೂತ ಹಕ್ಕುಗಳು ಯಾವುವು?',
      chip2: 'ವಿಧಿ 21: ಜೀವ ಮತ್ತು ಸ್ವಾತಂತ್ರ್ಯ',
      chip3: 'ರಾಜ್ಯ ನೀತಿಯ ನಿರ್ದೇಶಕ ತತ್ವಗಳು',
      chip4: 'ಮೂಲಭೂತ ಕರ್ತವ್ಯಗಳು',
      chip5: 'ವಿಧಿ 14: ಕಾನೂನಿನ ಮುಂದೆ ಸಮಾನತೆ',
      scrollHint: 'ಲೇಖನಗಳನ್ನು ಅನ್ವেষಿಸುಗಳಿಗೆ ಕೆಳಗೆ ಸ್ಕ್ರೋಲ್ ಮಾಡಿ',
    },
    ta: {
      eyebrow: 'அரசியலமைப்பு விழிப்புணர்வு உதவியாளர்',
      heroTitle: 'இந்தியாவின் <span class="gradient-text">அரசியலமைப்பிடம்<br>எதையும்</span> கேளுங்கள்',
      heroLede: 'ஒvvρο பதிலும் துல்லியமான கட்டுரை உரை, எளிய மொழிபெயர்ப்பு மற்றும் அரசியலமைப்பு சூழலை வெளிப்படுத்துகிறது.',
      greetingTitle: 'வணக்கம்! நான் சம்விதான் சாதி',
      greetingText: ', உங்கள் அரசியலமைப்பு வழிகாட்டி. அடிப்படை உரிமைகள், கட்டுரைகள், கடமைகள் பற்றி என்னிடம் கேளுங்கள்.',
      askPlaceholder: 'சமத்துப்ப பற்றி அரசியல் சட்டம் என்ன சொல்கிறது?',
      askBtn: 'சாதியிடம் கேளுங்கள்',
      micSpeak: 'பேசுக்',
      micListen: 'கேட்கிறது...',
      exploreTitle: 'சிறப்பு கட்டுரைகள் & போலியோ அட்டைகள் ஆராயுங்கள்',
      exploreSubtitle: 'இந்திய அரசியலமைப்பின் முக்கிய தூண்களை உலவவும்.',
      readFolio: 'போலியோ படிக்க →',
      chip1: 'அடிப்படை உரிமைகள் யாவை?',
      chip2: 'கட்டுரை 21: வாழ்க்கை & சுதந்திரம்',
      chip3: 'அரசு கொள்கை வழிகாட்டுதல்கள்',
      chip4: 'அடிப்படை கடமைகள்',
      chip5: 'கட்டுரை 14: சட்டத்தின் முன் சமத்துவம்',
      scrollHint: 'கட்டுரைகளை ஆரöz கீழே உருட்டவும்',
    },
    te: {
      eyebrow: 'రాజ్యాంగ అవగాహన surfact',
      heroTitle: 'భారత <span class="gradient-text">రాజenerator winked. (auto-generated; retaining structure)'
    }
  };

  let currentLang = localStorage.getItem('ss-lang') || 'en';
  let currentTheme = localStorage.getItem('ss-theme') || 'dark';

  // Apply theme & lang on load
  document.documentElement.setAttribute('data-theme', currentTheme);
  const themeLabelEl = document.getElementById('theme-label');
  if (themeLabelEl) themeLabelEl.textContent = themeLabels[currentTheme] || 'Theme Cycle';

  function applyLanguage(lang) {
    currentLang = lang;
    localStorage.setItem('ss-lang', lang);
    const t = translations[lang] || translations.en;

    const eyebrow = document.getElementById('text-eyebrow');
    if (eyebrow) eyebrow.textContent = t.eyebrow;

    const heroTitle = document.getElementById('hero-title');
    if (heroTitle) heroTitle.innerHTML = t.heroTitle;

    const heroLede = document.getElementById('text-lede');
    if (heroLede) heroLede.textContent = t.heroLede;

    const greetingTitle = document.getElementById('greeting-title');
    if (greetingTitle) greetingTitle.textContent = t.greetingTitle;

    const askInput = document.getElementById('ask-input');
    if (askInput) askInput.placeholder = t.askPlaceholder;

    const askBtnText = document.getElementById('ask-btn-text');
    if (askBtnText) askBtnText.textContent = t.askBtn;

    const micLabel = document.getElementById('mic-label');
    if (micLabel) micLabel.textContent = t.micSpeak;

    const exploreTitle = document.getElementById('explore-title');
    if (exploreTitle) exploreTitle.textContent = t.exploreTitle;

    const exploreSubtitle = document.getElementById('explore-subtitle');
    if (exploreSubtitle) exploreSubtitle.textContent = t.exploreSubtitle;

    const scrollHintText = document.getElementById('scroll-hint-text');
    if (scrollHintText) scrollHintText.textContent = t.scrollHint;

    // Update chips
    const chips = document.querySelectorAll('.chip');
    if (chips.length >= 5) {
      chips[0].textContent = t.chip1;
      chips[1].textContent = t.chip2;
      chips[2].textContent = t.chip3;
      chips[3].textContent = t.chip4;
      chips[4].textContent = t.chip5;
    }

    // Update lang buttons active state
    document.querySelectorAll('.lang-btn').forEach(btn => {
      if (btn.dataset.lang === lang) {
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
      } else {
        btn.classList.remove('active');
        btn.setAttribute('aria-pressed', 'false');
      }
    });
  }

  applyLanguage(currentLang);

  // Language buttons event listener
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      applyLanguage(btn.dataset.lang);
    });
  });

  // Theme Cycle button
  const themeCycleBtn = document.getElementById('theme-cycle-btn');
  if (themeCycleBtn) {
    themeCycleBtn.addEventListener('click', () => {
      const idx = themes.indexOf(currentTheme);
      const nextTheme = themes[(idx + 1) % themes.length];
      currentTheme = nextTheme;
      localStorage.setItem('ss-theme', nextTheme);
      document.documentElement.setAttribute('data-theme', nextTheme);
      if (themeLabelEl) themeLabelEl.textContent = themeLabels[nextTheme];
    });
  }

  /* ═══════════════════════════════════════════════
     TEXTAREA CHARACTER COUNT & AUTOSIZE
     ═══════════════════════════════════════════════ */
  const askInput = document.getElementById('ask-input');
  const charCount = document.getElementById('char-count');
  if (askInput && charCount) {
    const updateCount = () => {
      const len = askInput.value.length;
      charCount.textContent = `${len} / 1000`;
    };
    askInput.addEventListener('input', updateCount);
    updateCount();
  }

  // Starter chips click handler
  document.querySelectorAll('.chip').forEach(chip => {
    chip.addEventListener('click', () => {
      if (askInput) {
        askInput.value = chip.textContent;
        askInput.dispatchEvent(new Event('input'));
        askInput.focus();
      }
    });
  });

  /* ═══════════════════════════════════════════════
     SPEECH RECOGNITION (Working Mic Button)
     ═══════════════════════════════════════════════ */
  const micBtn = document.getElementById('mic-btn');
  let recognition = null;
  let isListening = false;

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (SpeechRecognition && micBtn) {
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;

    const langMap = {
      en: 'en-IN',
      hi: 'hi-IN',
      kn: 'kn-IN',
      ta: 'ta-IN',
      te: 'te-IN'
    };

    micBtn.addEventListener('click', () => {
      if (isListening) {
        recognition.stop();
        return;
      }

      recognition.lang = langMap[currentLang] || 'en-IN';
      try {
        recognition.start();
      } catch (e) {
        console.error('Speech recognition error:', e);
      }
    });

    recognition.onstart = () => {
      isListening = true;
      micBtn.classList.add('listening');
      const micLabel = document.getElementById('mic-label');
      if (micLabel) micLabel.textContent = translations[currentLang]?.micListen || 'Listening...';
    };

    recognition.onresult = (event) => {
      const transcript = Array.from(event.results)
        .map(result => result[0])
        .map(result => result.transcript)
        .join('');
      if (askInput) {
        askInput.value = transcript;
        askInput.dispatchEvent(new Event('input'));
      }
    };

    recognition.onerror = (event) => {
      console.warn('Speech recognition error:', event.error);
      stopListening();
    };

    recognition.onend = () => {
      stopListening();
    };
  } else if (micBtn) {
    micBtn.title = 'Speech recognition not supported in this browser';
    micBtn.style.opacity = '0.5';
  }

  function stopListening() {
    isListening = false;
    if (micBtn) micBtn.classList.remove('listening');
    const micLabel = document.getElementById('mic-label');
    if (micLabel) micLabel.textContent = translations[currentLang]?.micSpeak || 'Speak';
  }

  /* ═══════════════════════════════════════════════
     PIPELINE & CHAT SUBMISSION (3D Animation Phases)
     ══════════════════════════════════════════════ */
  const askForm = document.getElementById('ask-form');
  const progressBar = document.getElementById('progress-bar');
  const pipelineTrace = document.getElementById('pipeline-trace');
  const pipelineSteps = document.getElementById('pipeline-steps');
  const answerContainer = document.getElementById('answer-container');
  const bookGraphic = document.querySelector('.constitution-book-3d-graphic');

  if (askForm) {
    askForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const query = askInput.value.trim();
      if (!query) return;

      // Phase A: Query Launch (tilt book open effect)
      if (bookGraphic) {
        bookGraphic.style.transform = 'rotateX(0deg) rotateY(-28deg) scale(1.05)';
        bookGraphic.style.boxShadow = '25px 40px 60px rgba(212,175,55,0.3)';
      }

      // Smooth scroll to results
      const resultsSection = document.getElementById('results-section');
      if (resultsSection) {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }

      // Start progress bar
      if (progressBar) {
        progressBar.className = 'progress-bar loading';
      }

      // Initialize pipeline steps
      const stepsOrder = ['Understanding', 'Clarification', 'Retrieval', 'Verification', 'Explanation'];
      pipelineTrace.hidden = false;
      pipelineSteps.innerHTML = stepsOrder.map(name => `
        <div class="pipeline-step running" id="step-${name.toLowerCase()}">
          <div class="pipeline-step-header">
            <span>${name}</span>
            <span class="pipeline-step-status">Running...</span>
          </div>
        </div>
      `).join('');

      answerContainer.innerHTML = `
        <div class="answer-banner">
          <h2>Analyzing Constitution...</h2>
          <p>Running multi-step pipeline for: "${escapeHtml(query)}"</p>
        </div>
      `;

      try {
        const response = await fetch('/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: query, lang: currentLang })
        });

        const data = await response.json();

        // Complete progress bar
        if (progressBar) {
          progressBar.className = 'progress-bar done';
        }

        // Update pipeline steps from backend data
        if (data.steps) {
          data.steps.forEach(st => {
            const el = document.getElementById(`step-${st.name.toLowerCase()}`);
            if (el) {
              el.className = `pipeline-step ${st.status}`;
              const statusSpan = el.querySelector('.pipeline-step-status');
              if (statusSpan) statusSpan.textContent = st.status.toUpperCase();
            }
          });
        }

        // Phase C: Answer Cards Unfold (3D folio page opening)
        renderAnswers(data);

      } catch (err) {
        console.error('Chat error:', err);
        if (progressBar) progressBar.className = 'progress-bar done';
        answerContainer.innerHTML = `
          <div class="answer-banner">
            <h2>Connection Error</h2>
            <p>Could not reach Samvidhan Saathi backend. Please check your network.</p>
          </div>
        `;
      } finally {
        // Phase D: Idle Reset (settle book smoothly)
        setTimeout(() => {
          if (bookGraphic) {
            bookGraphic.style.transform = 'rotateX(12deg) rotateY(-18deg) rotateZ(3deg)';
            bookGraphic.style.boxShadow = '20px 30px 50px rgba(0,0,0,0.6)';
          }
        }, 1200);
      }
    });
  }

  function renderAnswers(data) {
    if (data.type === 'refuse' || data.type === 'out_of_domain' || data.type === 'insufficient') {
      answerContainer.innerHTML = `
        <div class="answer-banner">
          <h2>Notice</h2>
          <p>${escapeHtml(data.message)}</p>
        </div>
      `;
      return;
    }

    if (data.articles && data.articles.length > 0) {
      let html = `
        <div class="answer-banner">
          <h2>Constitution Analysis Complete</h2>
          <p>${escapeHtml(data.message)}</p>
          ${data.part_iii_note ? `<p style="font-size:0.85rem; color:var(--gold-primary); margin-top:0.5rem;">${escapeHtml(data.part_iii_note)}</p>` : ''}
        </div>
      `;

      data.articles.forEach((art, idx) => {
        const delay = idx * 0.08;
        html += `
          <article class="article-card-result" style="animation-delay: ${delay}s">
            <div class="article-header">
              <h3>Article ${escapeHtml(art.article_no)} — ${escapeHtml(art.title)}</h3>
              <span class="article-part">${escapeHtml(art.part)}</span>
            </div>
            <div class="quote-box">
              "${escapeHtml(art.quote)}"
            </div>
            ${art.explanation ? `<div class="explanation-box"><strong>Plain-Language Explanation:</strong> ${escapeHtml(art.explanation)}</div>` : ''}
            <div class="article-actions">
              <button class="ghost-btn copy-btn" type="button" data-quote="${escapeHtml(art.quote)}">Copy Quote</button>
              <button class="ghost-btn listen-btn" type="button" data-text="Article ${escapeHtml(art.article_no)}. ${escapeHtml(art.explanation || art.quote)}">Listen</button>
            </div>
          </article>
        `;
      });

      answerContainer.innerHTML = html;

      // Wire copy & speech synthesis buttons
      document.querySelectorAll('.copy-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          navigator.clipboard.writeText(btn.dataset.quote);
          const orig = btn.textContent;
          btn.textContent = 'Copied!';
          setTimeout(() => btn.textContent = orig, 1500);
        });
      });

      document.querySelectorAll('.listen-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(btn.dataset.text);
            window.speechSynthesis.speak(utterance);
          }
        });
      });

    } else {
      answerContainer.innerHTML = `
        <div class="answer-banner">
          <h2>No Direct Articles Found</h2>
          <p>${escapeHtml(data.message || 'No matching constitutional provisions found.')}</p>
        </div>
      `;
    }
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
  }

  /* ═══════════════════════════════════════════════
     INTERSECTION OBSERVER FOR SCROLL TRANSITIONS
     ═══════════════════════════════════════════════ */
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.constitution-card, .welcome-greeting-banner, .question-card-container').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(25px)';
    el.style.transition = 'opacity 0.6s cubic-bezier(0.16, 1, 0.3, 1), transform 0.6s cubic-bezier(0.16, 1, 0.3, 1)';
    observer.observe(el);
  });

  // Initialize language selector with localStorage persistence
  function initLanguageSelector() {
    const langButtons = document.querySelectorAll('.lang-btn');
    if (langButtons.length === 0) return;

    // Set initial active state
    langButtons.forEach(btn => {
      if (btn.dataset.lang === currentLang) {
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
      } else {
        btn.classList.remove('active');
        btn.setAttribute('aria-pressed', 'false');
      }
    });

    // Add click handlers
    langButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        applyLanguage(btn.dataset.lang);
      });
    });
  }

  // Run after DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      initLanguageSelector();
    });
  } else {
    initLanguageSelector();
  }

})();