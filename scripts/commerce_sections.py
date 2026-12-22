"""Catalog and product modules based on the original Prioritet page content."""
import json
import re
from home_sections import Homepage


def media_player(c, records, poster='', title='Видео о технике'):
    e, t = c['ESC'], c['t']
    result = ''
    for i, record in enumerate(records):
        if record['type'] == 'video':
            player = (f'<video controls playsinline preload="none" poster="{e(poster)}" aria-label="{e(title)}">'
                      f'<source src="{e(record["url"])}" type="video/mp4"><a href="{e(record["url"])}">{t("Открыть видео")}</a></video>'
                      f'<button type="button" class="vehicle-play" data-video-play hidden aria-label="{t("Смотреть видео")}">{c["icon"]("triangle")}<span>{t("Смотреть видео")}</span></button>')
        else:
            player = (f'<iframe data-video-src="{e(record["url"])}" title="{e(title)}" loading="lazy" allow="fullscreen; picture-in-picture" allowfullscreen></iframe>'
                      f'<button type="button" class="vehicle-play" data-iframe-play>{c["icon"]("triangle")}<span>{t("Загрузить видео")}</span></button>')
        result += (f'<figure class="vehicle-video"><div class="vehicle-player">{player}</div><figcaption><span>{e(title)}</span>'
                   f'<a href="{e(c["local"](record["sourcePage"]))}">{t("Страница видеоролика")}{c["icon"]("arrow-up-right")}</a></figcaption>'
                   f'<p class="video-error" hidden>{t("Видео не удалось загрузить.")} <a href="{e(record["sourcePage"])}" target="_blank" rel="noopener">{t("Смотреть на исходном сайте")}</a></p></figure>')
    return result


class Commerce:
    def __init__(self, c):
        self.c = c
        self.e, self.t, self.img = c['ESC'], c['t'], c['img']
        self.icon, self.btn, self.local = c['icon'], c['btn'], c['local']
        self.p = c['PAGE']
        self.data = json.loads((c['ROOT'] / 'data/product-content.json').read_text())
        self.home = Homepage(c)

    def section(self, anchor, title, body, kicker='', cls=''):
        return f'<section class="commerce-section {cls}" id="{anchor}"><div class="wrap">{self.home.head(kicker,title)}{body}</div></section>'

    def facts(self, pr):
        row = self.data.get(pr['path'], {})
        params = row.get('parameters', [])
        water, crew = self.c['specvals'](pr)
        formula = re.search(r'\b([248])\s*[xх×]\s*([248])\b', ' '.join(x['value'] for x in params[:1]), re.I)
        return row, water, crew, (formula[1]+'×'+formula[2]) if formula else ''

    def card(self, pr):
        row, water, crew, formula = self.facts(pr)
        price = row.get('price') or pr.get('price') or self.c['tr']('Цена по запросу')
        image = next(iter(row.get('gallery', [])), pr['image'])
        pills = (f'<span class="sales-badge">{self.t("В наличии")}</span>' if pr.get('available') else '')
        if row.get('videos'):
            pills += f'<a class="sales-badge video-badge" href="{self.e(self.local(pr["path"]))}#model-video">{self.icon("triangle")}{self.t("Видео")}</a>'
        params = [('Шасси', pr['chassis'])] + ([('Запас воды', water.replace('.',',')+' м³')] if water else []) + ([('Экипаж',crew+' чел.')] if crew else [])
        return (f'<article class="sales-model" data-name="{self.e(pr["name"])}" data-path="{self.e(pr["path"])}" data-chassis="{self.e(pr["chassis"])}" data-water="{self.e(water)}" data-formula="{self.e(formula)}" data-stock="{int(bool(pr.get("available")))}">'
                f'<div class="sales-model-labels">{pills}</div><a class="sales-model-image" href="{self.e(self.local(pr["path"]))}">{self.img(image,pr["name"])}</a>'
                f'<div class="sales-model-copy"><span class="sales-brand">{self.e(pr["chassis"])} / ПРИОРИТЕТ</span><h3><a href="{self.e(self.local(pr["path"]))}">{self.e(pr["name"])}</a></h3>'
                + '<dl>'+''.join(f'<div><dt>{self.t(k)}</dt><dd>{self.e(v)}</dd></div>' for k,v in params)+'</dl>'
                + f'<p class="sales-price">{self.e(price)}</p><div class="sales-model-actions">{self.btn("Получить предложение",cls="small",context=pr["name"])}'
                f'<a class="sales-model-open" href="{self.e(self.local(pr["path"]))}" aria-label="{self.t("Подробнее")}: {self.e(pr["name"])}">{self.icon("arrow-up-right")}</a></div></div></article>')

    def technical_request(self, subject='Индивидуальная комплектация техники'):
        return self.section('technical-request','Нет точного совпадения с вашей задачей?',
            f'<div class="technical-request-body"><p>{self.t("Передайте требования к шасси, оборудованию и условиям работы. Специалисты завода рассмотрят подходящее исполнение.")}</p>{self.btn("Обсудить комплектацию",context=subject)}<a href="{self.e(self.local("/#podbor"))}">{self.t("Пройти подбор техники")}{self.icon("arrow-right")}</a></div>',
            'Решение по вашим требованиям','technical-request')

    def faq(self):
        items = [
            ('Как выбрать шасси и комплектацию?','Начните с назначения автомобиля, запаса воды и условий эксплуатации. В каталоге можно уточнить шасси, а в подборе — передать пожелания специалистам завода.'),
            ('Где уточнить стоимость и срок поставки?','Цена зависит от исполнения и состава оборудования. Отправьте заявку на интересующую модель: отдел продаж уточнит стоимость и условия поставки.'),
            ('Как получить автомобиль и организовать обслуживание?','В разделе для покупателей собраны условия гарантии, ремонта, доставки и оплаты. Способ получения техники и состав сервисных работ согласуются с заводом.')]
        cards = ''.join(f'<article class="catalog-answer"><span>{self.icon(ic)}</span><div><h3>{self.t(title)}</h3><p>{self.t(text)}</p></div></article>' for (title,text),ic in zip(items,['settings','document','truck']))
        return self.section('catalog-help','О выборе и приобретении техники',f'<div class="catalog-answer-grid">{cards}</div>','Полезно перед заказом')

    def catalog(self):
        c, kind = self.c, self.p['kind']
        if kind in ['category','stock']:
            products = self.p['products']
        elif self.p['lang']=='en':
            products = [v for k,v in c['ALL_PRODUCTS'].items() if k.startswith('/en/')]
        else:
            products = [v for k,v in c['ALL_PRODUCTS'].items() if not k.startswith(('/en/','/es/'))]
        if not products:
            products = [v for k,v in c['ALL_PRODUCTS'].items() if not k.startswith(('/en/','/es/'))]
        chassis = sorted({p['chassis'] for p in products})
        waters = sorted({c['specvals'](p)[0] for p in products if c['specvals'](p)[0]},key=float)
        formulas = sorted({self.facts(p)[3] for p in products if self.facts(p)[3]})
        heroimage = products[0]['image'] if kind=='category' else '@kamaz-scene'
        intro = 'Выберите назначение, шасси и основные параметры. Сравните серийные модели и обсудите с заводом комплектацию под ваши условия работы.'
        hero = (f'<section class="catalog-intro"><div class="wrap catalog-intro-grid"><div><div class="eyebrow">{self.t("Каталог продукции")}</div><h1>{self.e(self.p["h1"])}</h1><p>{self.t(intro)}</p>'
                f'<div class="catalog-intro-actions"><a class="btn" href="#catalog-results">{self.t("Выбрать модель")}{self.icon("arrow-right")}</a><a href="#podbor">{self.t("Помочь с подбором")}{self.icon("settings")}</a></div>'
                f'<div class="catalog-intro-meta"><span><b>{len(products)}</b>{self.t("моделей в разделе")}</span><span>{self.icon("factory")}{self.t("Прямой диалог с производителем")}</span></div></div><div class="catalog-intro-visual">{self.img(heroimage,self.p["h1"],eager=True)}</div></div></section>')
        chips = f'<a href="{c["href"]("catalog")}" class="chip {"active" if kind=="catalog" else ""}">{self.t("Вся техника")}</a>'+''.join(f'<a class="chip {"active" if self.p["path"]==p["path"] else ""}" href="{self.e(self.local(p["path"]))}">{self.e(p["h1"])}</a>' for p in c['CATS'])
        rail = f'<div class="category-switcher"><nav class="category-chips" id="catalog-categories" aria-label="{self.t("Категории каталога")}" tabindex="0">{chips}</nav><div class="category-scroll-controls" hidden>'+''.join(f'<button type="button" class="category-scroll-btn" data-category-direction="{d}" aria-controls="catalog-categories" aria-label="{self.t(label)}">{self.icon("arrow-right")}</button>' for d,label in [(-1,'Предыдущие категории'),(1,'Следующие категории')])+'</div></div>'
        def select(key,label,values,unit=''):
            return f'<div class="filter-group"><label for="{key}">{self.t(label)}</label><select id="{key}"><option value="">{self.t("Все варианты")}</option>'+''.join(f'<option value="{self.e(v)}">{self.e(v.replace(".",","))}{unit}</option>' for v in values)+'</select></div>'
        filters = (f'<aside class="filters" id="catalog-filters"><div class="filters-heading">{self.icon("filter")}<h2>{self.t("Параметры техники")}</h2></div><div class="filter-group"><label for="model-search">{self.t("Название модели")}</label><input id="model-search" type="search" placeholder="АЦ, КАМАЗ, JAC…" autocomplete="off"></div>'
                   f'<fieldset class="filter-group"><legend>{self.t("Базовое шасси")}</legend>'+''.join(f'<label class="check"><input type="checkbox" name="chassis" value="{self.e(x)}">{self.e(x)}</label>' for x in chassis)+'</fieldset>'
                   + select('water-filter','Запас воды',waters,' м³')+select('formula-filter','Колёсная формула',formulas)
                   +f'<div class="filter-group"><label class="check"><input type="checkbox" id="stock-filter">{self.t("Только в наличии")}</label></div><button type="button" class="filter-reset">{self.t("Сбросить фильтры")}</button><div class="filter-help">{self.icon("comment")}<b>{self.t("Разберём вашу задачу вместе")}</b><p>{self.t("Поможем уточнить параметры и исполнение.")}</p>{self.btn("Получить консультацию",cls="small filter-consult",context=self.p["h1"])}</div></aside>')
        listing = (f'<section class="commerce-section catalog-listing" id="catalog-results"><div class="wrap">{rail}<button class="filter-toggle" type="button" aria-expanded="false" aria-controls="catalog-filters">{self.t("Параметры техники")}{self.icon("filter")}</button><div class="catalog-layout">{filters}<div class="catalog-results"><div class="results-top"><span aria-live="polite">{self.t("Подходит моделей")}: <b id="result-count">{len(products)}</b></span><label for="catalog-sort">{self.t("Сортировка")}<select id="catalog-sort"><option value="default">{self.t("По умолчанию")}</option><option value="name">{self.t("По названию")}</option><option value="stock">{self.t("Сначала в наличии")}</option></select></label></div><div id="active-filters" class="active-filters" aria-label="{self.t("Выбранные параметры")}"></div><div class="sales-grid" id="product-grid">'
                   +''.join(self.card(pr) for pr in products)+f'<div class="empty-results" hidden><h3>{self.t("Нужна другая комплектация?")}</h3><p>{self.t("Измените параметры или передайте требования специалистам завода.")}</p>{self.btn("Обсудить задачу")}</div></div><div class="catalog-pagination"><span id="catalog-shown" aria-live="polite"></span><button class="btn outline" type="button" id="catalog-more" hidden>{self.t("Показать ещё модели")}{self.icon("plus")}</button></div><p class="product-note">{self.t("Стоимость указана по данным производителя. Актуальные цены, наличие и состав оборудования уточняйте в отделе продаж.")}</p></div></div></div></section>')
        prose = self.section('catalog-description','О технике раздела',c['clean_markup'](self.p.get('html',''))) if self.p.get('html') else ''
        return '<div class="home-page sales-page">'+c['breadcrumbs']()+hero+listing+prose+self.technical_request()+self.home.quiz()+self.home.process()+self.home.advantages()+self.faq()+self.home.reviews()+self.home.contacts()+self.home.proposal(subject='Подбор и расчёт: '+self.p['h1'])+self.home.runtime_data()+'</div>'

    def warranty(self, row):
        cards = ''
        for w in row.get('warranty',[]):
            brand = next((slug for key,slug in [('КАМАЗ','kamaz'),('УРАЛ','ural'),('ГАЗ','gaz'),('JAC','jac'),('IVECO','iveco'),('SOLLERS','sollers')] if key in w['brand'].upper()),'')
            logo = self.img('@chassis-'+brand,w['brand']) if brand else self.img('@brand-vertical',w['brand'])
            cards += (f'<article class="model-warranty"><div class="model-warranty-logo">{logo}</div><div><span>{self.e(w["label"])}</span><h3>{self.e(w["brand"])}</h3></div><dl><div><dd>{self.e(w["period"])}</dd><dt>{self.e(w["periodLabel"])}</dt></div><div><dd>{self.e(w["resource"])}</dd><dt>{self.e(w["resourceLabel"])}</dt></div></dl></article>')
        text = f'<p class="commerce-lead">{self.t("Гарантийный срок исчисляется с даты продажи автотехники. Право на гарантийное обслуживание действует при соблюдении условий производителя.")}</p>'
        return self.section('warranty','Гарантия и сопровождение',text+f'<div class="model-warranty-grid">{cards}</div><a class="link-arrow" href="{self.e(self.local("/customers/#warranty"))}">{self.t("Условия гарантии и обслуживания")}{self.icon("arrow-right")}</a>','Поддержка после поставки')

    def product(self):
        c, p = self.c, self.p
        pr = c['ALL_PRODUCTS'][p['path']]
        row = self.data.get(p['path'],{})
        images = [u for u in row.get('gallery',p['images'][:1]) if c['asset'](u)]
        main = images[0] if images else pr['image']
        thumbs = ''.join(f'<button type="button" class="model-thumb {"is-active" if i==0 else ""}" data-gallery-src="{self.e(c["asset"](u))}" data-gallery-index="{i}" aria-pressed="{str(i==0).lower()}" aria-label="{self.t("Фотография")} {i+1}">{self.img(u,p["h1"])}</button>' for i,u in enumerate(images))
        params = row.get('parameters',[])
        summary = '<dl class="model-key-specs">'+''.join(f'<div><dt>{self.e(x["label"])}</dt><dd>{self.e(x["value"])}</dd></div>' for x in params)+'</dl>'
        price = row.get('price') or pr.get('price') or c['tr']('Цена по запросу')
        actions = self.btn('Получить предложение',context=p['h1'])+self.btn('Передать требования',cls='outline',context='Техническое задание: '+p['h1'])
        gallery = (f'<div class="model-gallery"><div class="model-photo"><button type="button" class="model-photo-open" data-lightbox="{self.e(c["asset"](main))}" aria-label="{self.t("Увеличить фотографию")}">{self.img(main,p["h1"],eager=True)}</button><span class="model-zoom">{self.icon("search")}{self.t("Рассмотреть технику")}</span>'
                   f'<span class="model-photo-count" aria-live="polite"><b id="gallery-current">1</b> / {len(images)}</span></div><div class="model-thumbnails" role="group" aria-label="{self.t("Фотографии модели")}">{thumbs}</div>'
                   +(f'<a class="model-video-link" href="#model-video">{self.icon("triangle")}{self.t("Видеообзор этой техники")}{self.icon("arrow-right")}</a>' if row.get('videos') else '')+'</div>')
        hero = (f'<section class="model-intro"><div class="wrap model-intro-grid">{gallery}<div class="model-summary"><div class="eyebrow">{self.t("Пожарная и специальная техника")} / ПРИОРИТЕТ</div><h1>{self.e(p["h1"])}</h1>{summary}<div class="model-order"><p class="model-price">{self.e(price)}</p><p>{self.t("Точная стоимость зависит от исполнения и комплектации.")}</p><div class="model-order-actions">{actions}</div><a href="tel:88003338896">{self.icon("phone")}8 800 333 88 96<span>{self.t("Отдел продаж завода")}</span></a></div></div></div></section>')
        links = [('description','О модели'),('specifications','Характеристики')]+([('model-video','Видеообзор')] if row.get('videos') else [])+[('warranty','Гарантия'),('model-documents','Документация')]
        nav = '<div class="wrap"><nav class="model-section-nav" aria-label="'+self.t('Информация о модели')+'">'+''.join(f'<a href="#{key}">{self.t(label)}{self.icon("arrow-right")}</a>' for key,label in links)+'</nav></div>'
        description = self.section('description','Назначение и возможности',f'<div class="model-description"><div class="rich-content"><p>{self.e(row.get("description") or p.get("intro",""))}</p></div><aside>{self.icon("settings")}<h3>{self.t("Исполнение под вашу задачу")}</h3><p>{self.t("Состав оборудования и условия поставки согласуем при подготовке предложения.")}</p>{self.btn("Обсудить исполнение",cls="small",context=p["h1"])}</aside></div>','О модели')
        specs = ''.join(c['clean_markup'](x) for x in row.get('tables',[])) or c['clean_markup'](p.get('html',''))
        if not specs:
            specs = '<table>'+''.join(f'<tr><th scope="row">{self.e(x["label"])}</th><td>{self.e(x["value"])}</td></tr>' for x in params)+'</table>'
        specifications = self.section('specifications','Технические характеристики',f'<div class="model-specifications rich-content">{specs}</div><p class="product-note">{self.t("Характеристики приведены для исполнения, представленного производителем. Параметры конкретной поставки фиксируются в согласованной спецификации.")}</p>','Конструкция и оборудование','model-spec-section')
        video = self.section('model-video','Техника в деталях',media_player(c,row['videos'],c['asset'](images[-1]) if images else '',p['h1']),'Видеообзор модели','model-video-section') if row.get('videos') else ''
        docs = ''.join(f'<a class="model-document" href="{self.e(d["url"])}" target="_blank" rel="noopener">{self.icon("document")}<div><h3>{self.e(d["label"])}</h3><span>{self.t("Открыть документ производителя")}</span></div>{self.icon("arrow-up-right")}</a>' for d in row.get('documents',[]))
        docs += f'<article class="model-document">{self.icon("document")}<div><h3>{self.t("Подробная спецификация")}</h3><p>{self.t("Запросите документ для выбранного исполнения у специалистов завода.")}</p>{self.btn("Запросить спецификацию",cls="small",context="Подробная техническая спецификация: "+p["h1"])}</div></article>'
        docs += f'<a class="model-document" href="{self.e(self.local("/about/#company_documents"))}">{self.icon("shield")}<div><h3>{self.t("Сертификаты и документы")}</h3><span>{self.t("Документы компании «Приоритет»")}</span></div>{self.icon("arrow-up-right")}</a>'
        documents = self.section('model-documents','Документы для выбора и закупки',f'<div class="model-document-grid">{docs}</div>','Техническая информация')
        related = [c['ALL_PRODUCTS'][path] for path in row.get('relatedPaths',[]) if path in c['ALL_PRODUCTS']][:3]
        if not related:
            related = p.get('products',[])[:3]
        alternatives = self.section('related-models','Другие варианты техники','<div class="sales-grid">'+''.join(self.card(x) for x in related)+'</div>','Сравните комплектации') if related else ''
        same = [x for x in c['ALL_PRODUCTS'].values() if x['chassis']==pr['chassis'] and x['path']!=p['path'] and x['path'] not in {r['path'] for r in related} and not x['path'].startswith(('/en/','/es/'))][:3]
        same_section = self.section('same-chassis','На том же базовом шасси','<div class="sales-grid">'+''.join(self.card(x) for x in same)+'</div>',pr['chassis']) if same else ''
        return '<div class="home-page sales-page model-page">'+c['breadcrumbs'](catalog=True)+hero+nav+description+specifications+video+self.warranty(row)+documents+alternatives+same_section+self.technical_request(subject='Комплектация: '+p['h1'])+self.home.process()+self.home.advantages()+self.home.reviews()+self.home.contacts()+self.home.proposal(subject='Предложение на '+p['h1'])+self.home.runtime_data()+'</div>'


def render_catalog(c):
    return Commerce(c).catalog()


def render_product(c):
    return Commerce(c).product()
