(() => {
  'use strict';
  const root = document.querySelector('.home-page');
  if (!root) return;
  const $ = (selector, node = root) => node.querySelector(selector);
  const $$ = (selector, node = root) => [...node.querySelectorAll(selector)];
  const ui = JSON.parse($('#home-ui-data').textContent);
  const products = JSON.parse($('#home-products-data')?.textContent || '[]');
  const number = new Intl.NumberFormat(document.documentElement.lang || 'ru');
  const console = $('.home-volume-console');
  if (console) {
  const cards = $$('.home-model');
  const range = $('#volume-range');
  const volumes = range.dataset.values.split(',');
  let volume = console.dataset.initialVolume, brand = '', visible = 3;
  const updateLineup = () => {
    const matches = cards.filter(card => (!volume || card.dataset.volume === volume) && (!brand || card.dataset.brand === brand));
    const shown = new Set(matches.slice(0, visible));
    cards.forEach(card => { card.hidden = !shown.has(card); });
    $('#volume-count').textContent = String(matches.length);
    $('#volume-more').hidden = matches.length <= visible;
    $('.home-model-empty').hidden = matches.length > 0;
    $('#volume-value').textContent = volume ? number.format(Number(volume)) : ui.countAll;
    $('#volume-unit').hidden = !volume;
    $('#volume-liters').textContent = volume ? `${number.format(Number(volume) * 1000)} ${ui.liters}` : ui.selection;
    $('.home-volume-visual').classList.toggle('all-volumes', !volume);
    console.style.setProperty('--tank-ratio', volume ? Math.max(.07, Number(volume) / Number(volumes.at(-1))) : 1);
    $$('[data-volume]', console).forEach(button => button.setAttribute('aria-pressed', String(button.dataset.volume === volume)));
    $$('[data-brand]', console).forEach(button => button.setAttribute('aria-pressed', String(button.dataset.brand === brand)));
    if (volume) range.value = String(volumes.indexOf(volume));
  };
  console.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.dataset.volume !== undefined) volume = button.dataset.volume;
    if (button.dataset.brand !== undefined) brand = button.dataset.brand;
    visible = 3;
    updateLineup();
  });
  range.addEventListener('input', () => { volume = volumes[Number(range.value)]; visible = 3; updateLineup(); });
  $('#volume-more').addEventListener('click', () => { visible += 3; updateLineup(); });
  updateLineup();
  }

  const phoneValid = form => {
    const field = $('input[name=phone]', form), digits = field.value.replace(/\D/g, '');
    field.setCustomValidity(digits.length >= 7 && digits.length <= 15 && /^[+()\d\s.\-]+$/u.test(field.value) ? '' : ui.phoneError);
    return form.reportValidity();
  };
  const textFromForm = (form, extra = '') => {
    const fields = new FormData(form);
    return `${form.dataset.subject}\n\n${extra}${fields.get('topic') ? `Тема: ${fields.get('topic')}\n` : ''}Имя: ${fields.get('name') || '—'}\nТелефон: ${fields.get('phone')}\nE-mail: ${fields.get('email') || '—'}\nОрганизация: ${fields.get('company') || '—'}\n\n${fields.get('message') || ''}\n\nСтраница: ${location.href.split('#')[0]}`;
  };
  const prepareEmail = (form, extra = '') => {
    if (!phoneValid(form)) return;
    const body = textFromForm(form, extra), subject = form.dataset.subject;
    const mailto = `mailto:sale@prioritetmiass.ru?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    const status = $('.home-form-status', form), message = document.createElement('p'), retry = document.createElement('a'), copy = document.createElement('button');
    message.textContent = ui.prepared; retry.href = mailto; retry.textContent = ui.retry; copy.type = 'button'; copy.textContent = ui.copy;
    copy.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(body); copy.textContent = ui.copied; }
      catch (_) { const field = document.createElement('textarea'); field.value = body; field.readOnly = true; status.append(field); field.focus(); field.select(); }
    });
    status.replaceChildren(message, retry, copy); status.hidden = false;
    window.location.href = mailto;
  };
  $$('input[name=phone]').forEach(field => field.addEventListener('input', () => field.setCustomValidity('')));
  const quiz = $('#home-quiz');
  if (quiz) {
  const steps = $$('.home-quiz-step', quiz);
  const progress = $$('.home-quiz-progress li', quiz);
  const lastStep = steps.length - 1;
  const names = ['kind', 'chassis', 'water', 'timing'];
  let step = 0;
  quiz.noValidate = true;
  const choice = name => $(`input[name="${name}"]:checked`, quiz);
  const choiceLabel = name => choice(name)?.closest('label').querySelector('span').textContent || '';
  const renderMatches = () => {
    const kind = choice('kind')?.value;
    const chassis = choice('chassis')?.value;
    const water = choice('water')?.value;
    const matches = products.filter(product => (!kind || kind === 'any' || product.kind === kind) && (!chassis || chassis === 'any' || product.chassis === chassis) && (!water || water === 'any' || (water === 'small' && product.water > 0 && product.water <= 3) || (water === 'medium' && product.water > 3 && product.water <= 6) || (water === 'large' && product.water > 6)));
    $('#quiz-match-count').textContent = String(matches.length);
    const plural = new Intl.PluralRules(document.documentElement.lang || 'ru').select(matches.length);
    $('#quiz-model-word').textContent = ui.modelForms[plural === 'one' ? 0 : plural === 'few' ? 1 : 2];
    $('.home-quiz-empty').hidden = matches.length > 0;
    const summary = $('#quiz-summary'); summary.replaceChildren();
    names.forEach((name, index) => {
      if (!choice(name)) return;
      const row = document.createElement('div'), label = document.createElement('span'), value = document.createElement('b');
      label.textContent = ui.labels[index]; value.textContent = choiceLabel(name); row.append(label, value); summary.append(row);
    });
    const list = $('#quiz-models'); list.replaceChildren();
    matches.slice(0, 3).forEach(product => {
      const link = document.createElement('a'), image = document.createElement('img'), copy = document.createElement('span'), name = document.createElement('b'), spec = document.createElement('small');
      link.href = product.url; image.src = product.image; image.alt = ''; image.loading = 'lazy'; name.textContent = product.name;
      spec.textContent = product.chassis + (product.water ? ` · ${number.format(product.water)} м³` : '');
      copy.append(name, spec); link.append(image, copy); list.append(link);
    });
  };
  const showStep = (focus = false) => {
    steps.forEach((fieldset, index) => { fieldset.hidden = index !== step; });
    progress.forEach((item, index) => {
      item.classList.toggle('is-current', index === step); item.classList.toggle('is-complete', index < step);
      if (index === step) item.setAttribute('aria-current', 'step'); else item.removeAttribute('aria-current');
    });
    $('#quiz-step-label').textContent = ui.step.replace('{step}', String(step + 1)).replace('{total}', String(steps.length));
    $('#quiz-progress').value = step + 1;
    $('#quiz-back').disabled = step === 0;
    $('#quiz-next').hidden = step === lastStep;
    $('#quiz-submit').hidden = step !== lastStep;
    $('.quiz-request-footer', quiz).hidden = step !== lastStep;
    $('.home-quiz-error').hidden = true;
    if (focus) { const legend = $('legend', steps[step]); legend.tabIndex = -1; legend.focus({ preventScroll: true }); quiz.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' }); }
  };
  const next = () => {
    const requiredNames = (steps[step].dataset.fields || '').split(',').filter(Boolean);
    const missing = requiredNames.find(name => !choice(name));
    if (missing) { $('.home-quiz-error').hidden = false; $(`input[name="${missing}"]`, steps[step]).focus(); return; }
    if (step < lastStep) { step++; showStep(true); }
  };
  $('#quiz-next').addEventListener('click', next);
  $('#quiz-back').addEventListener('click', () => { if (step) { step--; showStep(true); } });
  quiz.addEventListener('change', event => { if (event.target.type === 'radio') { $('.home-quiz-error').hidden = true; renderMatches(); } });
  quiz.addEventListener('submit', event => {
    event.preventDefault();
    if (step < lastStep) { next(); return; }
    const extra = names.map((name, index) => `${ui.labels[index]}: ${choiceLabel(name)}`).join('\n') + '\n\n';
    prepareEmail(quiz, extra);
  });
  showStep(); renderMatches();
  }
  $('#home-inquiry')?.addEventListener('submit', event => { event.preventDefault(); prepareEmail(event.currentTarget); });

  $$('[data-rail]').forEach(button => {
    const rail = document.getElementById(button.dataset.rail);
    button.addEventListener('click', () => {
      const card = rail.firstElementChild;
      rail.scrollBy({ left: Number(button.dataset.direction) * (card.getBoundingClientRect().width + (parseFloat(getComputedStyle(rail).columnGap) || 24)), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
    });
  });
  $$('.home-review-rail, .home-award-rail, .home-stock-rail').forEach(rail => {
    const sync = () => $$(`[data-rail="${rail.id}"]`).forEach(button => { button.disabled = Number(button.dataset.direction) < 0 ? rail.scrollLeft <= 2 : rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 2; });
    rail.addEventListener('scroll', sync, { passive: true }); new ResizeObserver(sync).observe(rail); sync();
  });
  $('.home-stock-rail')?.addEventListener('keydown', event => {
    if(event.target!==event.currentTarget||event.altKey||event.ctrlKey||event.metaKey||!['ArrowLeft','ArrowRight'].includes(event.key))return;
    event.preventDefault();
    const rail=event.currentTarget,card=rail.firstElementChild;
    rail.scrollBy({left:(event.key==='ArrowRight'?1:-1)*(card.getBoundingClientRect().width+(parseFloat(getComputedStyle(rail).columnGap)||24)),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
  });

})();
