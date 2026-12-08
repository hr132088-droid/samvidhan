(() => {
  'use strict';

  const DEFAULT_DISCLAIMER =
    'This is for general constitutional awareness only and is not legal advice. For legal matters, consult a qualified advocate.';

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  };

  const form = document.getElementById('ask-form');
  const textarea = document.getElementById('ask');
  const submitBtn = form ? form.querySelector('button[type="submit"]') : null;
  const stepsEl = document.getElementById('steps');
  const resultEl = document.getElementById('result');
  const announcer = document.getElementById('announcer');
  const themeToggle = document.getElementById('theme-toggle');
  const livingToggle = document.getElementById('living-toggle');

  const sessionId = (crypto && crypto.randomUUID) ? crypto.randomUUID() : String(Date.now());
  let pendingClarification = null;
  let inFlight = false;
  let requestSeq = 0;
  let lastQuery = '';

  const announce = (msg) => {
    if (announcer) announcer.textContent = msg;
  };

  const renderSteps = (steps) => {
    stepsEl.replaceChildren();
    if (!steps || !steps.length) return;
    steps.forEach((s) => {
      const li = el('li', `step step--${s.status || 'skipped'}`);
      li.append(el('span', 'step-name', s.name), el('span', 'step-summary', s.summary));
      stepsEl.append(li);
    });
  };

  const renderLoading = () => {
    resultEl.setAttribute('aria-busy', 'true');
    resultEl.replaceChildren(el('p', 'status-msg', 'Searching the Constitution of India…'));
    renderSteps([
      { name: 'Guard', status: 'done', summary: 'Checking query…' },
      { name: 'Understand', status: 'skipped', summary: 'Waiting…' },
      { name: 'Clarify', status: 'skipped', summary: 'Waiting…' },
      { name: 'Retrieve', status: 'skipped', summary: 'Waiting…' },
      { name: 'Verify', status: 'skipped', summary: 'Waiting…' },
      { name: 'Explain', status: 'skipped', summary: 'Waiting…' },
    ]);
  };

  const renderArticleCard = (art) => {
    const card = el('article', 'article-card');

    const head = el('div', 'article-head');
    head.append(el('h3', 'article-title', `Article ${art.article_no}${art.title ? ' · ' + art.title : ''}`));
    const actions = el('div', 'voice-controls');

    if ('speechSynthesis' in window) {
      const listenBtn = el('button', 'btn btn-ghost listen-btn', 'Listen');
      listenBtn.type = 'button';
      const stopBtn = el('button', 'btn btn-ghost stop-btn', 'Stop');
      stopBtn.type = 'button';
      stopBtn.addEventListener('click', () => {
        window.speechSynthesis.cancel();
      });
      listenBtn.addEventListener('click', () => {
        window.speechSynthesis.cancel();
        const parts = [`Official text. ${art.quote || ''}`];
        if (art.explanation) {
          parts.push(`AI explanation. ${art.explanation}`);
        }
        parts.push(`Source. Article ${art.article_no}, ${art.part || ''}, ${art.source || 'Constitution of India'}.`);
        parts.push(DEFAULT_DISCLAIMER);
        parts.forEach((segment) => {
          const words = segment.split(/\s+/);
          for (let i = 0; i < words.length; i += 35) {
            const chunk = words.slice(i, i + 35).join(' ');
            if (!chunk) continue;
            const utter = new SpeechSynthesisUtterance(chunk);
            utter.lang = 'en-IN';
            window.speechSynthesis.speak(utter);
          }
        });
      });
      actions.append(listenBtn, stopBtn);
    }

    const copyBtn = el('button', 'btn btn-ghost copy-btn', 'Copy quote');
    copyBtn.type = 'button';
    copyBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(art.quote || '');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy quote'; }, 1500);
      } catch {
        announce('Could not copy quote.');
      }
    });
    actions.append(copyBtn);
    head.append(actions);
    card.append(head);

    const quoteBlock = el('section', 'block block-quote');
    quoteBlock.append(el('p', 'block-label', 'Quote'));
    const quoteText = el('pre', 'quote-text', art.quote || '');
    quoteBlock.append(quoteText);
    card.append(quoteBlock);

    const explBlock = el('section', 'block block-explanation');
    explBlock.append(el('p', 'block-label', 'AI-generated explanation'));
    explBlock.append(
      el(
        'p',
        'explanation-text',
        art.explanation ? art.explanation : 'Explanation unavailable — please read the quote above.'
      )
    );
    card.append(explBlock);

    const srcBlock = el('section', 'block block-source');
    srcBlock.append(el('p', 'block-label', 'Source'));
    srcBlock.append(
      el(
        'p',
        'source-text',
        `Article ${art.article_no} · ${art.part || ''} · ${art.source || 'Constitution of India'}`
      )
    );
    card.append(srcBlock);

    return card;
  };

  const renderResponse = (data) => {
    resultEl.setAttribute('aria-busy', 'false');
    resultEl.replaceChildren();
    renderSteps(data.steps || []);

    if (data.type === 'clarify') {
      pendingClarification = lastQuery;
      const box = el('div', 'notice notice-clarify');
      box.append(el('p', 'notice-title', 'One quick clarification'));
      box.append(el('p', 'notice-body', data.message));
      resultEl.append(box);
      if (textarea) textarea.focus();
    } else if (data.type === 'refuse' || data.type === 'not_found' || data.type === 'insufficient') {
      const box = el('div', `notice notice-${data.type}`);
      box.append(el('p', 'notice-body', data.message));
      resultEl.append(box);
    } else if (data.type === 'answer') {
      if (data.message) {
        resultEl.append(el('p', 'answer-intro', data.message));
      }
      (data.articles || []).forEach((art) => {
        resultEl.append(renderArticleCard(art));
      });
      if (data.part_iii_note) {
        resultEl.append(el('p', 'part-iii-note', data.part_iii_note));
      }
    }

    resultEl.append(el('p', 'disclaimer', data.disclaimer || DEFAULT_DISCLAIMER));
    announce('Response ready.');
  };

  const renderError = (msg) => {
    resultEl.setAttribute('aria-busy', 'false');
    resultEl.replaceChildren();
    const box = el('div', 'notice notice-error');
    box.append(el('p', 'notice-body', msg || 'Server or network error. Please try again.'));
    const retryBtn = el('button', 'btn btn-primary', 'Retry');
    retryBtn.type = 'button';
    retryBtn.addEventListener('click', () => {
      if (lastQuery) submitQuery(lastQuery);
    });
    box.append(retryBtn);
    resultEl.append(box);
    resultEl.append(el('p', 'disclaimer', DEFAULT_DISCLAIMER));
  };

  const submitQuery = async (rawQuery) => {
    const query = (rawQuery || '').trim();
    if (!query || inFlight) return;

    inFlight = true;
    lastQuery = query;
    const mySeq = ++requestSeq;
    if (submitBtn) submitBtn.disabled = true;
    renderLoading();

    const payload = {
      query,
      session_id: sessionId,
      pending_clarification: pendingClarification,
    };

    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (mySeq !== requestSeq) return;
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        renderError(errData.detail || `Request failed (${res.status}).`);
        return;
      }
      const data = await res.json();
      if (mySeq !== requestSeq) return;
      if (data.type !== 'clarify') {
        pendingClarification = null;
      }
      renderResponse(data);
    } catch {
      if (mySeq !== requestSeq) return;
      renderError('Network error — could not reach the server.');
    } finally {
      if (mySeq === requestSeq) {
        inFlight = false;
        if (submitBtn) submitBtn.disabled = false;
      }
    }
  };

  if (form && textarea) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      submitQuery(textarea.value);
    });

    textarea.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        submitQuery(textarea.value);
      }
    });
  }

  document.querySelectorAll('.chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      if (!textarea) return;
      textarea.value = chip.textContent || '';
      submitQuery(textarea.value);
    });
  });

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const dark = document.documentElement.getAttribute('data-theme') === 'dark';
      document.documentElement.setAttribute('data-theme', dark ? 'light' : 'dark');
      themeToggle.setAttribute('aria-pressed', String(!dark));
      const lbl = themeToggle.querySelector('.theme-label');
      if (lbl) lbl.textContent = dark ? 'Dark' : 'Light';
    });
  }

  if (livingToggle) {
    livingToggle.addEventListener('click', () => {
      const pressed = livingToggle.getAttribute('aria-pressed') === 'true';
      livingToggle.setAttribute('aria-pressed', String(!pressed));
      document.body.classList.toggle('still-ink', pressed);
    });
  }

  document.querySelectorAll('input[name="mood"]').forEach((radio) => {
    radio.addEventListener('change', (e) => {
      document.documentElement.setAttribute('data-mood', e.target.value);
    });
  });

  // Voice input (SpeechRecognition, en-IN, never auto-send)
  const micBtn = document.getElementById('mic-btn');
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const NUMBER_WORDS = {
    zero: '0', one: '1', two: '2', three: '3', four: '4', five: '5',
    six: '6', seven: '7', eight: '8', nine: '9', ten: '10',
    eleven: '11', twelve: '12', thirteen: '13', fourteen: '14', fifteen: '15',
    sixteen: '16', seventeen: '17', eighteen: '18', nineteen: '19',
    twenty: '20', thirty: '30', forty: '40', fifty: '50', sixty: '60',
    seventy: '70', eighty: '80', ninety: '90',
  };
  const normalizeSpokenArticles = (text) => {
    return text.replace(
      /\barticle\s+([a-z]+)(?:\s+([a-z]+))?(?:\s+([a-z]))?\b/gi,
      (full, w1, w2, letter) => {
        const n1 = NUMBER_WORDS[w1.toLowerCase()];
        if (!n1) return full;
        const n2 = w2 ? NUMBER_WORDS[w2.toLowerCase()] : null;
        let num = n1;
        let suffix = '';
        if (n2 && Number(n1) >= 20) {
          num = String(Number(n1) + Number(n2));
          suffix = letter ? letter.toUpperCase() : '';
        } else if (w2 && w2.length === 1) {
          suffix = w2.toUpperCase();
        } else if (w2 && !n2) {
          return `Article ${num} ${w2}${letter ? ' ' + letter : ''}`;
        }
        return `Article ${num}${suffix}`;
      }
    );
  };

  if (micBtn) {
    if (!SpeechRec || !textarea) {
      micBtn.hidden = true;
    } else {
      const rec = new SpeechRec();
      rec.lang = 'en-IN';
      rec.interimResults = true;
      rec.continuous = false;
      let listening = false;

      micBtn.addEventListener('click', () => {
        if (listening) {
          rec.stop();
          return;
        }
        if (textarea.value.trim() && !window.confirm('Replace existing text in the question box with voice input?')) {
          return;
        }
        listening = true;
        micBtn.classList.add('listening');
        micBtn.setAttribute('aria-pressed', 'true');
        micBtn.textContent = 'Listening…';
        rec.start();
      });

      rec.addEventListener('result', (event) => {
        const transcript = Array.from(event.results)
          .map((r) => r[0].transcript)
          .join(' ');
        textarea.value = normalizeSpokenArticles(transcript);
      });

      const resetMic = () => {
        listening = false;
        micBtn.classList.remove('listening');
        micBtn.setAttribute('aria-pressed', 'false');
        micBtn.textContent = 'Mic';
      };
      rec.addEventListener('end', resetMic);
      rec.addEventListener('error', resetMic);
    }
  }
})();
