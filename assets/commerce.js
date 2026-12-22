(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const grid = $('#product-grid');
  if (grid) {
    const panel = $('#catalog-filters');
    const cards = $$('.sales-model', grid);
    const search = $('#model-search'), water = $('#water-filter'), formula = $('#formula-filter'), stock = $('#stock-filter');
    const more = $('#catalog-more'), sort = $('#catalog-sort');
    let shown = 12;
    cards.forEach((card, index) => card.dataset.originalOrder = String(index));
    const fields = $$('input,select', panel);
    const update = () => {
      const query = search.value.trim().toLocaleLowerCase('ru');
      const brands = $$('input[name=chassis]:checked', panel).map(field => field.value);
      const matches = cards.filter(card => (!query || `${card.dataset.name} ${card.dataset.chassis}`.toLocaleLowerCase('ru').includes(query)) && (!brands.length || brands.includes(card.dataset.chassis)) && (!water.value || card.dataset.water === water.value) && (!formula.value || card.dataset.formula === formula.value) && (!stock.checked || card.dataset.stock === '1'));
      matches.sort((a,b) => sort.value === 'name' ? a.dataset.name.localeCompare(b.dataset.name, 'ru', {numeric: true}) : sort.value === 'stock' ? Number(b.dataset.stock)-Number(a.dataset.stock) || Number(a.dataset.originalOrder)-Number(b.dataset.originalOrder) : Number(a.dataset.originalOrder)-Number(b.dataset.originalOrder));
      const visible = new Set(matches.slice(0,shown));
      cards.forEach(card => card.hidden = !visible.has(card));
      matches.forEach(card => grid.insertBefore(card, $('.empty-results', grid)));
      $('#result-count').textContent = String(matches.length);
      $('.empty-results', grid).hidden = matches.length > 0;
      $('#catalog-shown').textContent = `Показано ${Math.min(shown,matches.length)} из ${matches.length}`;
      more.hidden = shown >= matches.length;
      const active = $('#active-filters');
      active.replaceChildren();
      const chip = (label, clear) => {
        const button = document.createElement('button');
        button.type = 'button'; button.textContent = label + ' ×'; button.setAttribute('aria-label','Убрать параметр: '+label);
        button.addEventListener('click', () => {clear(); shown=12; update();}); active.append(button);
      };
      if (query) chip(search.value,()=>search.value='');
      $$('input[name=chassis]:checked',panel).forEach(field=>chip(field.value,()=>field.checked=false));
      if (water.value) chip(water.selectedOptions[0].textContent,()=>water.value='');
      if (formula.value) chip(formula.value,()=>formula.value='');
      if (stock.checked) chip('В наличии',()=>stock.checked=false);
      const url = new URL(location.href);
      ['q','chassis','water','formula','stock'].forEach(key=>url.searchParams.delete(key));
      if (query) url.searchParams.set('q',search.value.trim());
      brands.forEach(brand=>url.searchParams.append('chassis',brand));
      if(water.value) url.searchParams.set('water',water.value);
      if(formula.value) url.searchParams.set('formula',formula.value);
      if(stock.checked) url.searchParams.set('stock','1');
      history.replaceState(null,'',url);
    };
    fields.forEach(field=>field.addEventListener(field.type==='search'?'input':'change',()=>{shown=12;update();}));
    sort.addEventListener('change',update);
    more.addEventListener('click',()=>{shown+=12;update();});
    $('.filter-reset',panel).addEventListener('click',()=>{fields.forEach(field=>field.type==='checkbox'?field.checked=false:field.value='');shown=12;update();});
    $('.filter-toggle')?.addEventListener('click',event=>{const open=event.currentTarget.getAttribute('aria-expanded')!=='true';event.currentTarget.setAttribute('aria-expanded',String(open));panel.classList.toggle('open',open);});
    const syncPosition = () => panel.classList.toggle('filters-too-tall',panel.offsetHeight>innerHeight-135);
    new ResizeObserver(syncPosition).observe(panel);addEventListener('resize',syncPosition,{passive:true});syncPosition();
    const params = new URLSearchParams(location.search);
    search.value = params.get('q') || '';
    $$('input[name=chassis]',panel).forEach(field=>field.checked=params.getAll('chassis').includes(field.value));
    for (const [field,key] of [[water,'water'],[formula,'formula']]) if([...field.options].some(option=>option.value===params.get(key))) field.value=params.get(key);
    stock.checked=params.get('stock')==='1';
    update();
  }
  const photo = $('.model-photo-open');
  if (photo) {
    const gallery = photo.closest('.model-gallery'), thumbs = $$('.model-thumb', gallery);
    let index = 0, touch = null, suppressClickUntil = 0;
    const selectPhoto = next => {
      if (!thumbs.length) return;
      index = (next + thumbs.length) % thumbs.length;
      const button = thumbs[index], image = $('img', photo);
      image.src = button.dataset.gallerySrc;
      photo.dataset.lightbox = button.dataset.gallerySrc;
      photo.dataset.galleryIndex = String(index);
      thumbs.forEach((thumb, i) => {const active = i === index;thumb.classList.toggle('is-active', active);thumb.setAttribute('aria-pressed', String(active));});
    };
    thumbs.forEach((button, i) => button.addEventListener('click', () => selectPhoto(i)));
    $$('[data-gallery-direction]', gallery).forEach(button => button.addEventListener('click', () => selectPhoto(index + Number(button.dataset.galleryDirection))));
    const stage = photo.closest('.model-photo');
    stage.addEventListener('pointerdown', event => {if (event.pointerType === 'touch') touch = {x:event.clientX,y:event.clientY};});
    stage.addEventListener('pointerup', event => {
      if (!touch) return;
      const dx = event.clientX-touch.x, dy = event.clientY-touch.y;touch = null;
      if (Math.abs(dx)>50 && Math.abs(dx)>Math.abs(dy)*1.3) {selectPhoto(index+(dx<0?1:-1));suppressClickUntil=Date.now()+450;}
    });
    stage.addEventListener('pointercancel', () => touch=null);
    stage.addEventListener('click', event => {if(Date.now()<suppressClickUntil){event.preventDefault();event.stopImmediatePropagation();}},true);
  }
  $$('.vehicle-player').forEach(player=>{
    const video=$('video',player),button=$('[data-video-play]',player);
    if(video&&button){
      button.hidden=false;
      button.addEventListener('click',async()=>{button.hidden=true;try{await video.play();}catch(_){video.controls=true;}});
      video.addEventListener('play',()=>button.hidden=true);
      video.addEventListener('ended',()=>button.hidden=false);
      video.addEventListener('error',()=>{button.hidden=true;const error=$('.video-error',player.parentElement);if(error) error.hidden=false;});
    }
    $('[data-iframe-play]',player)?.addEventListener('click',event=>{const frame=$('iframe',player);frame.src=frame.dataset.videoSrc;event.currentTarget.hidden=true;});
  });
})();
