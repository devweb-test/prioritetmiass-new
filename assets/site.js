(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const menu = $('#main-nav');
  const toggle = $('.menu-toggle');
  const header = $('.site-header');
  const backTop = $('.back-top');
  if (backTop) backTop.hidden = false;
  let headerFramePending = false;
  const syncHeaderScroll = () => {
    header?.classList.toggle('is-scrolled', window.scrollY > 40);
    if (backTop) {
      const visible = window.scrollY > 600;
      backTop.classList.toggle('is-visible', visible);
      backTop.setAttribute('aria-hidden', String(!visible));
      backTop.tabIndex = visible ? 0 : -1;
    }
    headerFramePending = false;
  };
  window.addEventListener('scroll', () => {
    if (!headerFramePending) {
      headerFramePending = true;
      requestAnimationFrame(syncHeaderScroll);
    }
  }, { passive: true });
  window.addEventListener('pageshow', syncHeaderScroll);
  syncHeaderScroll();
  const backdrop = $('.menu-backdrop');
  const desktop = matchMedia('(min-width: 1101px)');
  const triggers = $$('[data-menu]');
  let closeTimer, openTimer;
  const syncBackdrop = () => { if (backdrop) backdrop.hidden = !(menu?.classList.contains('open') || triggers.some(button => button.getAttribute('aria-expanded') === 'true')); };
  const closePanels = (focus = false) => {
    const active = triggers.find(button => button.getAttribute('aria-expanded') === 'true');
    triggers.forEach(button => { button.setAttribute('aria-expanded', 'false'); button.closest('.nav-item').classList.remove('is-open'); const panel = document.getElementById(button.getAttribute('aria-controls')); if (panel) panel.hidden = true; });
    syncBackdrop();
    if (focus && active) active.focus();
  };
  const closeMobile = (focus = false) => { menu?.classList.remove('open'); toggle?.setAttribute('aria-expanded', 'false'); toggle?.setAttribute('aria-label', 'Меню'); document.body.classList.remove('nav-open'); closePanels(); syncBackdrop(); if (focus) toggle?.focus(); };
  const openPanel = button => {
    clearTimeout(closeTimer);
    closePanels();
    button.setAttribute('aria-expanded', 'true');
    button.closest('.nav-item').classList.add('is-open');
    document.getElementById(button.getAttribute('aria-controls')).hidden = false;
    syncBackdrop();
  };
  triggers.forEach(button => {
    button.addEventListener('click', () => { clearTimeout(openTimer); if (button.getAttribute('aria-expanded') === 'true') closePanels(); else openPanel(button); });
    button.closest('.nav-item').addEventListener('pointerenter', event => { if (desktop.matches && event.pointerType === 'mouse') { clearTimeout(openTimer); openTimer = setTimeout(() => openPanel(button), 140); } });
  });
  header?.addEventListener('pointerenter', () => clearTimeout(closeTimer));
  header?.addEventListener('pointerleave', () => { clearTimeout(openTimer); if (desktop.matches) closeTimer = setTimeout(() => closePanels(), 160); });
  header?.addEventListener('focusout', event => { if (desktop.matches && !header.contains(event.relatedTarget)) closePanels(); });
  toggle?.addEventListener('click', () => {
    if (menu.classList.contains('open')) closeMobile();
    else { menu.classList.add('open'); toggle.setAttribute('aria-expanded', 'true'); toggle.setAttribute('aria-label', 'Закрыть меню'); document.body.classList.add('nav-open'); syncBackdrop(); }
  });
  backdrop?.addEventListener('click', () => closeMobile());
  menu?.addEventListener('click', event => { if (event.target.closest('a')) closeMobile(); });
  document.addEventListener('click', event => { if (!header?.contains(event.target) && !event.target.closest('.menu-toggle')) closePanels(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') { if (triggers.some(button => button.getAttribute('aria-expanded') === 'true')) closePanels(true); else if (menu?.classList.contains('open')) closeMobile(true); } });
  desktop.addEventListener('change', () => closeMobile());
  const revealAnchor = () => { try { const target = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (target instanceof HTMLDetailsElement) target.open = true; } catch (_) {} };
  addEventListener('hashchange', revealAnchor);
  revealAnchor();
  const quote = $('#quote-dialog');
  const imageDialog = $('#image-dialog');
  const showDialog = dialog => {
    if (!dialog) return;
    dialog.showModal();
    document.body.classList.add('locked');
  };
  $$('[data-quote]').forEach(button => button.addEventListener('click', () => {
    closeMobile();
    const callback = button.dataset.quoteMode === 'callback' || /звонок/i.test(button.dataset.quote);
    quote.dataset.mode = callback ? 'callback' : 'proposal';
    $('#quote-title').textContent = callback ? quote.dataset.titleCallback : quote.dataset.titleProposal;
    $('#quote-intro').textContent = callback ? quote.dataset.introCallback : quote.dataset.introProposal;
    const context = $('#quote-context');
    context.textContent = button.dataset.quote;
    context.hidden = callback || ['Общий запрос', 'Коммерческое предложение'].includes(button.dataset.quote);
    $$('[data-request-extra]', quote).forEach(panel => {
      panel.hidden = callback;
      $$('input,textarea', panel).forEach(field => field.disabled = callback);
    });
    $('#quote-phone').setCustomValidity('');
    $('.quote-form .form-status').hidden = true;
    showDialog(quote);
  }));
  $$('dialog').forEach(dialog => {
    dialog.addEventListener('close', () => document.body.classList.remove('locked'));
    $('[data-close]', dialog)?.addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
      if (event.target === dialog) {
        const box = dialog.getBoundingClientRect();
        if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
      }
    });
  });
  $$('[data-lightbox]').forEach(button => button.addEventListener('click', () => {
    if (!button.dataset.lightbox) return;
    const image = $('img', imageDialog);
    image.src = button.dataset.lightbox;
    image.alt = button.dataset.imageAlt || $('img', button)?.alt || 'Фотография техники «Приоритет»';
    showDialog(imageDialog);
  }));
  $('.quote-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    const phone = $('input[name=phone]', form);
    const digits = phone.value.replace(/\D/g, '');
    phone.setCustomValidity(digits.length >= 7 && digits.length <= 15 && /^[+()\d\s.\-]+$/u.test(phone.value) ? '' : quote.dataset.phoneError);
    if (!form.reportValidity()) return;
    const fields = new FormData(form);
    const context = $('#quote-context').textContent;
    const subject = `Запрос: ${context}`;
    const body = `Добрый день!\n\n${context}\n\nИмя: ${fields.get('name') || '—'}\nТелефон: ${fields.get('phone')}\nEmail: ${fields.get('email') || 'Не указан'}\n\n${fields.get('message') || ''}\n\nСтраница: ${location.href}`;
    const mailto = `mailto:sale@prioritetmiass.ru?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    const status = $('.form-status', form);
    status.replaceChildren(document.createTextNode(quote.dataset.prepared + ' '));
    const retry = document.createElement('a');
    retry.href = mailto;
    retry.textContent = quote.dataset.retry;
    retry.style.textDecoration = 'underline';
    status.append(retry);
    status.hidden = false;
    location.href = mailto;
  });
  $('#quote-phone')?.addEventListener('input', event => event.currentTarget.setCustomValidity(''));
  const categories = $('#catalog-categories');
  if (categories) {
    const controls = $('.category-scroll-controls', categories.parentElement);
    const previous = $('[data-category-direction="-1"]', controls);
    const next = $('[data-category-direction="1"]', controls);
    const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
    const syncCategories = () => {
      const end = Math.max(0, categories.scrollWidth - categories.clientWidth);
      controls.hidden = end <= 1;
      previous.disabled = categories.scrollLeft <= 1;
      next.disabled = categories.scrollLeft >= end - 1;
    };
    const moveCategories = direction => categories.scrollBy({
      left: direction * Math.max(160, categories.clientWidth * .72),
      behavior: reducedMotion.matches ? 'instant' : 'smooth'
    });
    $$('[data-category-direction]', controls).forEach(button => {
      button.addEventListener('click', () => moveCategories(Number(button.dataset.categoryDirection)));
    });
    categories.addEventListener('scroll', syncCategories, { passive: true });
    categories.addEventListener('keydown', event => {
      if (event.altKey || event.ctrlKey || event.metaKey || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
      event.preventDefault();
      moveCategories(event.key === 'ArrowLeft' ? -1 : 1);
    });
    new ResizeObserver(syncCategories).observe(categories);
    const positionActiveCategory = () => {
      const active = $('.chip.active', categories);
      if (active) {
        const left = active.getBoundingClientRect().left - categories.getBoundingClientRect().left + categories.scrollLeft;
        categories.scrollTo({ left: Math.max(0, left - (categories.clientWidth - active.offsetWidth) / 2), behavior: 'instant' });
      }
      syncCategories();
    };
    document.fonts.ready.then(positionActiveCategory);
    syncCategories();
  }
  const productGrid = $('#product-grid');
  if (productGrid) {
    const filterPanel = $('#catalog-filters');
    const syncFilterPosition = () => filterPanel.classList.toggle(
      'filters-too-tall', filterPanel.offsetHeight > window.innerHeight - 135
    );
    new ResizeObserver(syncFilterPosition).observe(filterPanel);
    window.addEventListener('resize', syncFilterPosition, { passive: true });
    syncFilterPosition();
    const cards = $$('.product-card', productGrid);
    cards.forEach((card, index) => card.dataset.originalOrder = String(index));
    const filter = () => {
      const query = ($('#model-search')?.value || '').trim().toLocaleLowerCase('ru');
      const brands = $$('input[name=chassis]:checked').map(input => input.value);
      const water = $('#water-filter').value;
      const stock = $('#stock-filter').checked;
      let count = 0;
      cards.forEach(card => {
        const match = (!query || `${card.dataset.name} ${card.dataset.chassis}`.toLocaleLowerCase('ru').includes(query)) && (!brands.length || brands.includes(card.dataset.chassis)) && (!water || card.dataset.water === water) && (!stock || card.dataset.stock === '1');
        card.hidden = !match;
        if (match) count++;
      });
      $('#result-count').textContent = String(count);
      $('.empty-results', productGrid).hidden = count > 0;
    };
    $('#model-search').addEventListener('input', filter);
    $$('#catalog-filters input[type=checkbox], #catalog-filters select').forEach(input => input.addEventListener('change', filter));
    $('.filter-reset').addEventListener('click', () => {
      $('#model-search').value = '';
      $('#water-filter').value = '';
      $$('#catalog-filters input[type=checkbox]').forEach(input => input.checked = false);
      filter();
    });
    $('#catalog-sort').addEventListener('change', event => {
      const order = event.target.value;
      const sorted = [...cards].sort((a, b) => order === 'name' ? a.dataset.name.localeCompare(b.dataset.name, 'ru', { numeric: true }) : order === 'stock' ? Number(b.dataset.stock) - Number(a.dataset.stock) || Number(a.dataset.originalOrder) - Number(b.dataset.originalOrder) : Number(a.dataset.originalOrder) - Number(b.dataset.originalOrder));
      sorted.forEach(card => productGrid.insertBefore(card, $('.empty-results', productGrid)));
    });
    $('.filter-toggle')?.addEventListener('click', event => {
      const button = event.currentTarget;
      const open = button.getAttribute('aria-expanded') !== 'true';
      button.setAttribute('aria-expanded', String(open));
      $('#catalog-filters').classList.toggle('open', open);
    });
    const params = new URLSearchParams(location.search);
    if (params.get('q')) $('#model-search').value = params.get('q');
    const chassis = params.get('chassis');
    if (chassis) { const field = $$('input[name=chassis]').find(input => input.value === chassis); if (field) field.checked = true; }
    if (params.get('q') || chassis) filter();
  }
  const newsGrid = $('#news-grid');
  if (newsGrid) {
    const cards = $$('.news-card', newsGrid);
    const more = $('#news-more');
    let visible = 12;
    const update = () => {
      cards.forEach((card, index) => card.hidden = index >= visible);
      more.hidden = cards.length <= visible;
    };
    more.addEventListener('click', () => { visible += 12; update(); });
    update();
  }
  const companyFilm = $('#company-film-video');
  const filmPlay = $('#film-play');
  if (companyFilm && filmPlay) {
    companyFilm.controls = false;
    filmPlay.hidden = false;
    filmPlay.addEventListener('click', async () => {
      companyFilm.controls = true;
      try { await companyFilm.play(); }
      catch (_) { filmPlay.hidden = true; }
    });
    companyFilm.addEventListener('play', () => { filmPlay.hidden = true; });
    companyFilm.addEventListener('ended', () => { filmPlay.hidden = false; });
    companyFilm.addEventListener('error', () => {
      companyFilm.controls = true;
      filmPlay.hidden = true;
      const fallback = $('#film-fallback');
      if (fallback) fallback.hidden = false;
    });
  }
  const money = value => new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 0 }).format(value) + ' ₽';
  const leasing = $('#lease-price');
  if (leasing) {
    const update = () => {
      const price = Number(leasing.value);
      const advance = Number($('#lease-advance').value);
      const months = Number($('#lease-months').value);
      $('#lease-price-out').textContent = money(price);
      $('#lease-advance-out').textContent = `${advance} %`;
      $('#lease-months-out').textContent = `${months} мес.`;
      $('#lease-result').textContent = money(price * (1 - advance / 100));
    };
    $$('.leasing input[type=range]').forEach(input => input.addEventListener('input', update));
    update();
  }
  const search = $('#site-search');
  if (search) {
    const queryInput = $('#site-query');
    const results = $('#search-results');
    const count = $('#search-count');
    let indexPromise;
    const prefix = '../'.repeat(Number(document.body.dataset.depth) || 0) || './';
    const run = async () => {
      const query = queryInput.value.trim();
      if (!query) { results.replaceChildren(); count.textContent = ''; return; }
      count.textContent = 'Ищем…';
      try {
        indexPromise ||= fetch(prefix + 'assets/search-index.json').then(response => { if (!response.ok) throw new Error('Не удалось загрузить индекс'); return response.json(); });
        const index = await indexPromise;
        const terms = query.toLocaleLowerCase('ru').split(/\s+/).filter(Boolean);
        const matches = index.map(item => ({ ...item, score: terms.reduce((score, term) => score + (item.title.toLocaleLowerCase('ru').includes(term) ? 5 : 0) + (item.text.toLocaleLowerCase('ru').includes(term) ? 1 : 0), 0) })).filter(item => item.score >= terms.length).sort((a, b) => b.score - a.score).slice(0, 60);
        results.replaceChildren();
        count.textContent = matches.length ? `Найдено: ${matches.length}` : 'Ничего не найдено. Попробуйте другое название модели или раздела.';
        matches.forEach(item => {
          const link = document.createElement('a');
          link.href = prefix + item.path.replace(/^\//, '');
          link.textContent = item.title;
          const label = document.createElement('small');
          label.textContent = item.path;
          link.append(label);
          results.append(link);
        });
        const url = new URL(location.href); url.searchParams.set('q', query); history.replaceState(null, '', url);
      } catch (_) { count.textContent = 'Поиск временно недоступен. Откройте каталог или позвоните 8 800 333 88 96.'; }
    };
    search.addEventListener('submit', event => { event.preventDefault(); run(); });
    const initial = new URLSearchParams(location.search).get('q');
    if (initial) { queryInput.value = initial; run(); }
  }
})();
