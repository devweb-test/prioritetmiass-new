(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const menu = $('#main-nav');
  const toggle = $('.menu-toggle');
  toggle?.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Закрыть меню' : 'Меню');
    menu.classList.toggle('open', open);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu?.classList.contains('open')) {
      menu.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.focus();
    }
  });
  const quote = $('#quote-dialog');
  const imageDialog = $('#image-dialog');
  const showDialog = dialog => {
    if (!dialog) return;
    dialog.showModal();
    document.body.classList.add('locked');
  };
  $$('[data-quote]').forEach(button => button.addEventListener('click', () => {
    $('#quote-context').textContent = button.dataset.quote;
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
    image.alt = $('img', button)?.alt || 'Фотография техники «Приоритет»';
    showDialog(imageDialog);
  }));
  $('.quote-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    if (!form.reportValidity()) return;
    const fields = new FormData(form);
    const context = $('#quote-context').textContent;
    const subject = `Запрос: ${context}`;
    const body = `Добрый день!\n\n${context}\n\nИмя: ${fields.get('name')}\nТелефон: ${fields.get('phone')}\nEmail: ${fields.get('email') || 'Не указан'}\n\n${fields.get('message') || ''}\n\nСтраница: ${location.href}`;
    const mailto = `mailto:sale@prioritetmiass.ru?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    const status = $('.form-status', form);
    status.replaceChildren(document.createTextNode('Письмо подготовлено. Отправьте его из вашей почтовой программы. Если она не открылась, '));
    const retry = document.createElement('a');
    retry.href = mailto;
    retry.textContent = 'откройте письмо ещё раз';
    retry.style.textDecoration = 'underline';
    status.append(retry, document.createTextNode(' или позвоните 8 800 333 88 96.'));
    status.hidden = false;
    location.href = mailto;
  });
  const productGrid = $('#product-grid');
  if (productGrid) {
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
    if (params.get('q')) { $('#model-search').value = params.get('q'); filter(); }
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
