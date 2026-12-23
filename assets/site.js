(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const menu = $('#main-nav');
  const toggle = $('.menu-toggle');
  const header = $('.site-header');
  const menuLabels = {open:toggle?.dataset.openLabel || 'Меню',close:toggle?.dataset.closeLabel || 'Закрыть меню'};
  const syncMobileMenuSize = () => {
    if (header) header.style.setProperty('--mobile-menu-top', `${Math.ceil(header.getBoundingClientRect().bottom)}px`);
  };
  window.addEventListener('resize', () => {if(menu?.classList.contains('open')) syncMobileMenuSize();});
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
  const closeMobile = (focus = false) => { menu?.classList.remove('open'); toggle?.setAttribute('aria-expanded', 'false'); toggle?.setAttribute('aria-label', menuLabels.open); document.body.classList.remove('nav-open'); closePanels(); syncBackdrop(); if (focus) toggle?.focus(); };
  const openPanel = button => {
    if (menu?.classList.contains('open')) syncMobileMenuSize();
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
    else { syncMobileMenuSize(); menu.classList.add('open'); toggle.setAttribute('aria-expanded', 'true'); toggle.setAttribute('aria-label', menuLabels.close); document.body.classList.add('nav-open'); syncBackdrop(); }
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
  const quoteDefaults = {message:$('label[for=quote-message]').textContent,hint:$('#quote-message').placeholder,attachment:$('.request-attachment b',quote).textContent};
  $$('[data-quote]').forEach(button => button.addEventListener('click', () => {
    closeMobile();
    const callback = button.dataset.quoteMode === 'callback' || /звонок/i.test(button.dataset.quote);
    quote.dataset.mode = callback ? 'callback' : 'proposal';
    $('.quote-form').reset();
    $('#quote-title').textContent = button.dataset.quoteTitle || (callback ? quote.dataset.titleCallback : quote.dataset.titleProposal);
    $('#quote-intro').textContent = button.dataset.quoteIntro || (callback ? quote.dataset.introCallback : quote.dataset.introProposal);
    $('label[for=quote-message]').textContent = button.dataset.quoteMessageLabel || quoteDefaults.message;
    $('#quote-message').placeholder = button.dataset.quoteMessageHint || quoteDefaults.hint;
    $('.request-attachment b',quote).textContent = button.dataset.quoteAttachmentTitle || quoteDefaults.attachment;
    const context = $('#quote-context');
    const model = callback ? '' : (button.dataset.quoteModel || $('.model-page')?.dataset.modelName || '');
    const generic = ['Общий запрос', 'Коммерческое предложение'].includes(button.dataset.quote);
    quote.dataset.selectedModel = model;
    quote.dataset.requestContext = model && generic ? model : button.dataset.quote;
    context.textContent = model || button.dataset.quote;
    context.hidden = false;
    $('#quote-context-label').textContent = model ? quote.dataset.modelLabel : quote.dataset.topicLabel;
    $('#quote-context-wrap').hidden = callback || (!model && generic);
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
  let lightboxItems = [], lightboxIndex = 0, lightboxGallery = null;
  const renderLightbox = () => {
    const item = lightboxItems[lightboxIndex];
    if (!item) return;
    const image = $('img', imageDialog);
    image.src = item.src; image.alt = item.alt;
    $$('[data-lightbox-direction]', imageDialog).forEach(button => button.hidden = lightboxItems.length < 2);
    imageDialog.classList.toggle('has-gallery', lightboxItems.length > 1);
  };
  const moveLightbox = direction => {
    if (lightboxItems.length < 2) return;
    lightboxIndex = (lightboxIndex + direction + lightboxItems.length) % lightboxItems.length;
    lightboxGallery?.querySelector(`.model-thumb[data-gallery-index="${lightboxIndex}"]`)?.click();
    renderLightbox();
  };
  $$('[data-lightbox]').forEach(button => button.addEventListener('click', () => {
    if (!button.dataset.lightbox) return;
    lightboxGallery = button.closest('.model-gallery');
    const alt = button.dataset.imageAlt || $('img', button)?.alt || 'Фотография техники «Приоритет»';
    lightboxItems = lightboxGallery ? $$('.model-thumb', lightboxGallery).map(thumb => ({src:thumb.dataset.gallerySrc,alt:$('img', thumb)?.alt || alt})) : [{src:button.dataset.lightbox,alt}];
    lightboxIndex = lightboxGallery ? Number(button.dataset.galleryIndex || 0) : 0;
    if (!lightboxItems.length) lightboxItems = [{src:button.dataset.lightbox,alt}];
    renderLightbox(); showDialog(imageDialog);
  }));
  $$('[data-lightbox-direction]', imageDialog).forEach(button => button.addEventListener('click', () => moveLightbox(Number(button.dataset.lightboxDirection))));
  imageDialog?.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key) || lightboxItems.length < 2) return;
    event.preventDefault(); moveLightbox(event.key === 'ArrowLeft' ? -1 : 1);
  });
  let zoomTouch = null;
  $('img', imageDialog)?.addEventListener('touchstart', event => {zoomTouch = event.touches.length === 1 ? {x:event.touches[0].clientX,y:event.touches[0].clientY} : null;}, {passive:true});
  $('img', imageDialog)?.addEventListener('touchend', event => {
    if (!zoomTouch || !event.changedTouches.length) return;
    const dx = event.changedTouches[0].clientX - zoomTouch.x, dy = event.changedTouches[0].clientY - zoomTouch.y;
    zoomTouch = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.3) moveLightbox(dx < 0 ? 1 : -1);
  }, {passive:true});
  $('.quote-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    const phone = $('input[name=phone]', form);
    const digits = phone.value.replace(/\D/g, '');
    phone.setCustomValidity(digits.length >= 7 && digits.length <= 15 && /^[+()\d\s.\-]+$/u.test(phone.value) ? '' : quote.dataset.phoneError);
    if (!form.reportValidity()) return;
    const fields = new FormData(form);
    const context = quote.dataset.requestContext || $('#quote-context').textContent;
    const subject = `Запрос: ${context}`;
    const body = `Добрый день!\n\n${context}\n${quote.dataset.selectedModel ? `Модель: ${quote.dataset.selectedModel}\n` : ''}\nИмя: ${fields.get('name') || '—'}\nТелефон: ${fields.get('phone')}\nEmail: ${fields.get('email') || 'Не указан'}\n\n${fields.get('message') || ''}\n\nСтраница: ${location.href}`;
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
  $$('[data-inline-request]').forEach(form => {
    const phone = $('input[name=phone]',form);
    phone.addEventListener('input',()=>phone.setCustomValidity(''));
    form.addEventListener('submit',event=>{
      event.preventDefault();
      const digits=phone.value.replace(/\D/g,'');
      phone.setCustomValidity(digits.length>=7&&digits.length<=15&&/^[+()\d\s.\-]+$/u.test(phone.value)?'':'Укажите телефон: от 7 до 15 цифр.');
      if(!form.reportValidity())return;
      const fields=new FormData(form);
      const extra=$$('input[data-mail-label]',form).map(field=>field.dataset.mailLabel+': '+field.value).join('\n');
      const body=`${form.dataset.subject}\n\nИмя: ${fields.get('name')||'—'}\nТелефон: ${fields.get('phone')}\nE-mail: ${fields.get('email')||'—'}\n${extra}\n\n${fields.get('message')||''}\n\nСтраница: ${location.href}`;
      const mailto='mailto:sale@prioritetmiass.ru?subject='+encodeURIComponent(form.dataset.subject)+'&body='+encodeURIComponent(body);
      const status=$('.form-status',form),retry=document.createElement('a');
      status.replaceChildren(document.createTextNode('Письмо с заявкой подготовлено. Отправьте его из почтовой программы. '));
      retry.href=mailto;retry.textContent='Открыть письмо ещё раз';status.append(retry);status.hidden=false;
      location.href=mailto;
    });
  });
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
  const newsGrid = $('#news-grid');
  if (newsGrid) {
    const cards = $$('.press-news-card', newsGrid);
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
      const values = {price:money(price),advance:`${advance} %`,months:`${months} мес.`,financing:money(price*(1-advance/100))};
      $$('[data-lease-value]').forEach(field=>field.value=values[field.dataset.leaseValue]);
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
