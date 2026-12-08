(() => {
  'use strict';

  /* =========================================================
     Mock data — placeholder text only, no real Article text.
     Shape: {type, message, disclaimer, articles[], steps[]}
     ========================================================= */

  const DISCLAIMER =
    'Samvidhan Saathi is an educational aid, not legal advice. Always confirm with the official, current text of the Constitution.';

  const step = (name, status, summary) => ({ name, status, summary });

  const ARTICLE_A = {
    article_no: '00A',
    title: 'Placeholder title for the first provision',
    quote:
      'Placeholder quote. The exact wording of this Article would appear here, word for word, as retrieved from the verified source. It is shown unedited and is never paraphrased.',
    explanation:
      'Placeholder explanation. A short, plain-language note would describe what the quoted text means, who it applies to, and what it does not say.',
    part: 'Part [placeholder]',
    source: 'Placeholder official edition',
    as_on: '2026-01-01',
  };

  const ARTICLE_B = {
    article_no: '00B',
    title: 'Placeholder title for a related provision',
    quote:
      'Placeholder quote. A second, related Article would be reproduced here exactly, so the reader can compare both texts side by side.',
    explanation:
      'Placeholder explanation. This note would connect the second provision to the question and point out how the two Articles work together.',
    part: 'Part [placeholder]',
    source: 'Placeholder official edition',
    as_on: '2026-01-01',
  };

  const MOCK_RESPONSES = {
    loading: { type: 'loading', message: '', disclaimer: '', articles: [], steps: [] },

    answer: {
      type: 'answer',
      message:
        'Two provisions speak to this question. Read the quoted text first; the margin notes explain it in plain language.',
      disclaimer: DISCLAIMER,
      articles: [ARTICLE_A, ARTICLE_B],
      steps: [
        step('Guard', 'done', 'Question is in scope and safe to answer.'),
        step('Understand', 'done', 'Identified the topic and intent.'),
        step('Clarify', 'skipped', 'Question was clear enough.'),
        step('Retrieve', 'done', 'Found 2 matching Articles.'),
        step('Verify', 'done', 'Quotes match the source text.'),
        step('Explain', 'done', 'Wrote plain-language notes.'),
      ],
    },

    clarify: {
      type: 'clarify',
      message:
        'Your question could refer to more than one provision. Do you mean the rights of an individual citizen, or the powers of a particular government body?',
      disclaimer: DISCLAIMER,
      articles: [],
      steps: [
        step('Guard', 'done', 'Question is in scope.'),
        step('Understand', 'done', 'Found two possible meanings.'),
        step('Clarify', 'stopped', 'Waiting for you to choose.'),
        step('Retrieve', 'skipped', 'Not run yet.'),
        step('Verify', 'skipped', 'Not run yet.'),
        step('Explain', 'skipped', 'Not run yet.'),
      ],
    },

    refuse: {
      type: 'refuse',
      message:
        'This assistant explains the text of the Constitution. It cannot give advice on a personal legal case or predict how a court will rule. Please consult a qualified lawyer for that.',
      disclaimer: DISCLAIMER,
      articles: [],
      steps: [
        step('Guard', 'stopped', 'Request asks for personal legal advice.'),
        step('Understand', 'skipped', 'Not run.'),
        step('Clarify', 'skipped', 'Not run.'),
        step('Retrieve', 'skipped', 'Not run.'),
        step('Verify', 'skipped', 'Not run.'),
        step('Explain', 'skipped', 'Not run.'),
      ],
    },

    not_found: {
      type: 'not_found',
      message:
        'No Article in the source text matches this question. It may be covered by ordinary law rather than the Constitution, or it may need different wording.',
      disclaimer: DISCLAIMER,
      articles: [],
      steps: [
        step('Guard', 'done', 'Question is in scope.'),
        step('Understand', 'done', 'Identified the topic.'),
        step('Clarify', 'skipped', 'Question was clear.'),
        step('Retrieve', 'stopped', 'No matching Articles found.'),
        step('Verify', 'skipped', 'Nothing to verify.'),
        step('Explain', 'skipped', 'Nothing to explain.'),
      ],
    },

    insufficient: {
      type: 'insufficient',
      message:
        'One related Article was found, but it does not fully answer the question. Here is what the text does say. Try asking something narrower.',
      disclaimer: DISCLAIMER,
      articles: [ARTICLE_A],
      steps: [
        step('Guard', 'done', 'Question is in scope.'),
        step('Understand', 'done', 'Identified the topic.'),
        step('Clarify', 'skipped', 'Question was clear.'),
        step('Retrieve', 'done', 'Found 1 partly relevant Article.'),
        step('Verify', 'stopped', 'Evidence is not enough for a full answer.'),
        step('Explain', 'skipped', 'Withheld to avoid guessing.'),
      ],
    },

    explanation_unavailable: {
      type: 'answer',
      message:
        'The matching Article was found and verified, but a plain-language note could not be written this time. The quoted text below is the authoritative answer.',
      disclaimer: DISCLAIMER,
      articles: [{ ...ARTICLE_A, explanation: null }],
      steps: [
        step('Guard', 'done', 'Question is in scope.'),
        step('Understand', 'done', 'Identified the topic.'),
        step('Clarify', 'skipped', 'Question was clear.'),
        step('Retrieve', 'done', 'Found 1 matching Article.'),
        step('Verify', 'done', 'Quote matches the source text.'),
        step('Explain', 'stopped', 'Explanation service did not respond.'),
      ],
    },

    server_error: {
      type: 'server_error',
      message:
        'Saathi could not reach the library just now. Your question was not lost. Please try again in a moment.',
      disclaimer: '',
      articles: [],
      steps: [
        step('Guard', 'done', 'Question is in scope.'),
        step('Understand', 'done', 'Identified the topic.'),
        step('Clarify', 'skipped', 'Question was clear.'),
        step('Retrieve', 'stopped', 'Source service returned an error.'),
        step('Verify', 'skipped', 'Not run.'),
        step('Explain', 'skipped', 'Not run.'),
      ],
    },
  };

  /* =========================================================
     Rendering
     ========================================================= */

  const STEP_NAMES = ['Guard', 'Understand', 'Clarify', 'Retrieve', 'Verify', 'Explain'];

  const STATUS_TEXT = {
    done: 'Done',
    skipped: 'Skipped',
    stopped: 'Stopped here',
    pending: 'Working',
  };

  const STATUS_GLYPH = { done: '\u2713', skipped: '\u2013', stopped: '!', pending: '' };

  const STATE_META = {
    answer: { title: 'What the Constitution says', tone: 'ok' },
    clarify: { title: 'A quick question before answering', tone: 'info' },
    refuse: { title: 'This is outside what Saathi can help with', tone: 'warn' },
    not_found: { title: 'No matching Article found', tone: 'muted' },
    insufficient: { title: 'Not enough in the text to answer fully', tone: 'warn' },
    server_error: { title: 'Something went wrong on our side', tone: 'error' },
  };

  const $ = (id) => document.getElementById(id);
  const stepsEl = $('steps');
  const resultEl = $('result');
  const announcer = $('announcer');
  const textarea = $('ask');

  function el(tag, props = {}, children = []) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(props)) {
      if (value == null || value === false) continue;
      if (key === 'text') node.textContent = value;
      else if (key === 'class') node.className = value;
      else if (key === 'style') {
        for (const [prop, val] of Object.entries(value)) node.style.setProperty(prop, val);
      } else if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
      else node.setAttribute(key, value === true ? '' : String(value));
    }
    for (const child of [].concat(children)) if (child != null) node.append(child);
    return node;
  }

  function formatDate(iso) {
    const date = new Date(iso + 'T00:00:00');
    if (Number.isNaN(date.getTime())) return iso;
    return new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }).format(date);
  }

  function announce(message) {
    announcer.textContent = '';
    window.setTimeout(() => { announcer.textContent = message; }, 50);
  }

  function inkWords(text, folioIndex) {
    const p = el('p');
    const base = 0.25 + folioIndex * 0.35;
    String(text).split(/\s+/).filter(Boolean).forEach((word, w) => {
      if (w > 0) p.append(document.createTextNode(' '));
      const delay = (base + Math.min(w, 60) * 0.028).toFixed(3) + 's';
      p.append(el('span', { class: 'w', text: word, style: { '--d': delay } }));
    });
    return p;
  }

  function render(response) {
    const type = response && (response.type === 'loading' || STATE_META[response.type])
      ? response.type
      : 'server_error';
    const data = response || MOCK_RESPONSES.server_error;
    document.documentElement.dataset.state = type;

    const steps = type === 'loading' || !Array.isArray(data.steps) || data.steps.length === 0
      ? STEP_NAMES.map((name) => ({ name, status: 'pending', summary: 'Waiting\u2026' }))
      : data.steps;

    stepsEl.replaceChildren(
      ...steps.map((s, i) => {
        const status = STATUS_TEXT[s.status] ? s.status : 'skipped';
        return el('li', { class: 'step', 'data-status': status, style: { '--i': String(i) } }, [
          el('span', { class: 'step-marker', 'aria-hidden': 'true', text: STATUS_GLYPH[status] || String(i + 1) }),
          el('div', { class: 'step-body' }, [
            el('p', { class: 'step-head' }, [
              el('span', { class: 'step-name', text: s.name }),
              el('span', { class: 'step-status', text: STATUS_TEXT[status] }),
            ]),
            el('p', { class: 'step-summary', text: s.summary || '' }),
          ]),
        ]);
      })
    );

    resultEl.setAttribute('aria-busy', String(type === 'loading'));

    if (type === 'loading') {
      resultEl.replaceChildren(
        el('div', { class: 'skeleton' }, [
          el('p', { class: 'sr-only', text: 'Reading the Constitution. Your answer is being prepared.' }),
          el('div', { class: 'skeleton-page', 'aria-hidden': 'true' }, [
            el('div', { class: 'bar short' }),
            el('div', { class: 'bar' }),
            el('div', { class: 'bar' }),
            el('div', { class: 'bar mid' }),
          ]),
        ])
      );
      return;
    }

    const meta = STATE_META[type];
    const actions = [];
    if (type === 'clarify' || type === 'insufficient') {
      actions.push(el('button', {
        type: 'button', class: 'btn btn-primary',
        text: type === 'clarify' ? 'Rephrase your question' : 'Ask a narrower question',
        onclick: () => textarea.focus(),
      }));
    }
    if (type === 'refuse' || type === 'not_found') {
      actions.push(el('button', {
        type: 'button', class: 'btn btn-quiet', text: 'Try an example question',
        onclick: () => document.querySelector('.chip')?.focus(),
      }));
    }
    if (type === 'server_error') {
      actions.push(el('button', {
        type: 'button', class: 'btn btn-primary', text: 'Try again',
        onclick: () => ask(textarea.value),
      }));
    }

    const notice = el('section', { class: 'notice', 'data-tone': meta.tone, 'aria-labelledby': 'notice-title' }, [
      el('h3', { id: 'notice-title', class: 'notice-title', tabindex: '-1', text: meta.title }),
      el('p', { class: 'notice-message', text: data.message || '' }),
      actions.length ? el('div', { class: 'notice-actions' }, actions) : null,
    ]);

    const articles = Array.isArray(data.articles) ? data.articles : [];
    const articleList = articles.length
      ? el('div', { class: 'articles' }, articles.map((a, i) => {
          const hasNote = typeof a.explanation === 'string' && a.explanation.trim() !== '';
          const titleId = `article-${i}-title`;
          const copyBtn = el('button', {
            type: 'button', class: 'btn btn-quiet copy-btn', text: 'Copy quote',
            'aria-label': `Copy quote from Article ${a.article_no}`,
          });
          copyBtn.addEventListener('click', async () => {
            const citation = `\u201C${a.quote}\u201D \u2014 Article ${a.article_no}, ${a.part}. ${a.source}, as on ${formatDate(a.as_on)}.`;
            const ok = await copyText(citation);
            copyBtn.textContent = ok ? 'Copied' : 'Copy failed';
            copyBtn.dataset.copied = String(ok);
            announce(ok ? `Quote from Article ${a.article_no} copied with its citation.` : 'Could not copy the quote.');
            window.setTimeout(() => {
              copyBtn.textContent = 'Copy quote';
              copyBtn.dataset.copied = 'false';
            }, 2000);
          });

          return el('article', { class: 'folio', 'aria-labelledby': titleId, style: { '--i': String(i) } }, [
            el('div', { class: 'page' }, [
              el('header', {}, [
                el('p', { class: 'page-kicker', text: `Article ${a.article_no}` }),
                el('h4', { id: titleId, class: 'page-title', text: a.title }),
              ]),
              el('blockquote', { class: 'quote', cite: a.source }, [inkWords(a.quote, i)]),
              el('div', { class: 'page-foot' }, [
                copyBtn,
                el('dl', { class: 'stamp', 'aria-label': 'Source' }, [
                  el('dt', { text: 'Article' }), el('dd', { text: a.article_no }),
                  el('dt', { text: 'Part' }), el('dd', { text: a.part }),
                  el('dt', { text: 'Source' }), el('dd', { text: a.source }),
                  el('dt', { text: 'As on' }),
                  el('dd', {}, [el('time', { datetime: a.as_on, text: formatDate(a.as_on) })]),
                ]),
              ]),
            ]),
            el('aside', {
              class: 'margin-note',
              'data-unavailable': String(!hasNote),
              'aria-label': `AI explanation of Article ${a.article_no}`,
            }, [
              el('p', { class: 'note-label', text: hasNote ? 'AI explanation' : 'Explanation unavailable' }),
              el('p', {
                class: 'note-text',
                text: hasNote
                  ? a.explanation
                  : 'A plain-language note could not be generated. The quoted text is verified; read it as the authoritative answer.',
              }),
            ]),
          ]);
        }))
      : null;

    const disclaimer = data.disclaimer ? el('p', { class: 'disclaimer', text: data.disclaimer }) : null;

    resultEl.replaceChildren(el('div', { class: 'result-inner' }, [notice, articleList, disclaimer]));
  }

  /* =========================================================
     Interactions
     ========================================================= */

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      const helper = el('textarea', { readonly: true, class: 'sr-only', 'aria-hidden': 'true' });
      helper.value = text;
      document.body.append(helper);
      helper.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch { ok = false; }
      helper.remove();
      return ok;
    }
  }

  const currentDemo = () => document.querySelector('input[name="demo-state"]:checked')?.value || 'answer';

  let pendingTimer = 0;

  function ask(question) {
    window.clearTimeout(pendingTimer);
    if (!question || !question.trim()) {
      textarea.focus();
      announce('Please type a question first.');
      return;
    }
    render(MOCK_RESPONSES.loading);
    announce('Reading the Constitution\u2026');
    const key = currentDemo() === 'loading' ? 'answer' : currentDemo();
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    pendingTimer = window.setTimeout(() => {
      render(MOCK_RESPONSES[key]);
      $('notice-title')?.focus({ preventScroll: reduce });
    }, 1400);
  }

  $('ask-form').addEventListener('submit', (event) => {
    event.preventDefault();
    ask(textarea.value);
  });

  textarea.addEventListener('keydown', (event) => {
    if (event.key !== 'Enter' || !(event.ctrlKey || event.metaKey)) return;
    if (event.isComposing || event.keyCode === 229) return;
    event.preventDefault();
    ask(textarea.value);
  });

  document.querySelectorAll('.chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      textarea.value = chip.textContent;
      ask(textarea.value);
    });
  });

  document.querySelectorAll('input[name="demo-state"]').forEach((radio) => {
    radio.addEventListener('change', () => {
      window.clearTimeout(pendingTimer);
      render(MOCK_RESPONSES[radio.value]);
    });
  });

  /* Theme */
  const themeBtn = $('theme-toggle');
  const themeMeta = document.querySelector('meta[name="theme-color"]');

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    const dark = theme === 'dark';
    themeBtn.setAttribute('aria-pressed', String(dark));
    themeBtn.querySelector('.theme-label').textContent = dark ? 'Light' : 'Dark';
    themeBtn.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    themeMeta.setAttribute('content', dark ? '#11142b' : '#f5f0e1');
  }

  applyTheme(window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  themeBtn.addEventListener('click', () => {
    applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
  });

  /* Living ink: slow hue drift across the whole palette */
  const livingBtn = $('living-toggle');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function applyLiving(on) {
    document.documentElement.dataset.living = on ? 'on' : 'off';
    livingBtn.setAttribute('aria-pressed', String(on));
    livingBtn.setAttribute('aria-label', on ? 'Living ink is on. Turn off colour drift' : 'Living ink is off. Turn on colour drift');
  }

  applyLiving(!reduceMotion);
  livingBtn.addEventListener('click', () => {
    applyLiving(document.documentElement.dataset.living !== 'on');
  });

  /* Mood: shifts the palette and sets the tempo of every colour change */
  const MOOD_LABELS = {
    manuscript: 'Manuscript mood, calm',
    monsoon: 'Monsoon mood, steady',
    holi: 'Holi mood, lively',
    dusk: 'Dusk mood, unhurried',
  };
  const moodInputs = document.querySelectorAll('input[name="mood"]');

  function applyMood(mood) {
    if (!MOOD_LABELS[mood]) return;
    document.documentElement.dataset.mood = mood;
  }

  applyMood(document.querySelector('input[name="mood"]:checked')?.value || 'manuscript');
  moodInputs.forEach((input) => {
    input.addEventListener('change', () => {
      applyMood(input.value);
      $('announcer').textContent = `${MOOD_LABELS[input.value]} selected`;
    });
  });

  /* Raking light follows the pointer on manuscript pages */
  if (!reduceMotion) {
    resultEl.addEventListener('pointermove', (event) => {
      const page = event.target.closest?.('.page');
      if (!page) return;
      const rect = page.getBoundingClientRect();
      page.style.setProperty('--mx', `${event.clientX - rect.left}px`);
      page.style.setProperty('--my', `${event.clientY - rect.top}px`);
    });
  }

  render(MOCK_RESPONSES[currentDemo()]);
})();
