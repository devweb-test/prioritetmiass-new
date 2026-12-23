#!/usr/bin/env python3
"""Build the static redesign from the captured source content. No network required."""
import json,re,html,os,datetime,hashlib
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from home_sections import render_home, Homepage
from commerce_sections import render_catalog, render_product, media_player
from logistics_sections import render_logistics
from form_components import request_dialog, request_fields, request_consent, attachment_note, delivery_note
from content_sections import render_company_content, render_buyers, render_contacts
ROOT=Path(__file__).resolve().parents[1]
PAGES=json.loads((ROOT/'data/pages.json').read_text());ASSETS=json.loads((ROOT/'data/assets.json').read_text());BY_PATH={p['path']:p for p in PAGES}
PAGE=None
BRAND_VERSION=hashlib.sha256((ROOT/'assets/brand-horizontal.svg').read_bytes()).hexdigest()[:12]
ASSET_VERSION=hashlib.sha256((ROOT/'assets/site.js').read_bytes()+(ROOT/'assets/chrome.css').read_bytes()+(ROOT/'assets/site.css').read_bytes()+(ROOT/'assets/forms.css').read_bytes()).hexdigest()[:12]
COMMERCE_VERSION=hashlib.sha256((ROOT/'assets/commerce.css').read_bytes()+(ROOT/'assets/commerce.js').read_bytes()).hexdigest()[:12]
CONTENT_VERSION=hashlib.sha256((ROOT/'assets/content.css').read_bytes()).hexdigest()[:12]
HOME_VERSION=hashlib.sha256((ROOT/'assets/home.css').read_bytes()+(ROOT/'assets/home.js').read_bytes()).hexdigest()[:12]
UI_TRANSLATIONS=json.loads((ROOT/'data/ui-translations.json').read_text())
COMPANY_FILM=json.loads((ROOT/'data/company-film.json').read_text())
ESC=lambda s:html.escape(str(s or ''),quote=True)
STRINGS={
'en':{'Главная':'Home','Каталог':'Catalog','Компания':'Company','В наличии':'In stock','Покупателям':'For buyers','Пресс-центр':'Press center','Контакты':'Contact','Получить предложение':'Request a quote','Смотреть каталог':'Explore the catalog','Подобрать технику':'Find your vehicle','Производитель пожарной техники':'Fire and rescue vehicles manufacturer','Пожарная техника,':'Fire equipment','которой доверяют':'you can rely on','Продукция завода':'Factory products','Техника для ваших задач':'Equipment for your mission','Весь каталог':'Full catalog','Модельный ряд':'Our range','Готовы к работе':'Ready for action','Вся техника в наличии':'All in-stock vehicles','Собственное производство':'Our manufacturing','Технологии, которые\nспасают жизни':'Technology that\nsaves lives','Путь к вашей технике':'Your next vehicle','От задачи —\nк готовому решению':'From your mission\nto a complete solution','События компании':'Company news','Новости «Приоритета»':'PRIORITET news','Все публикации':'All publications','Есть задача?\nНайдём решение.':'Have a challenge?\nWe have a solution.','Обсудить задачу':'Discuss your project','Навигация':'Navigation','Производим технику\nдля пожарных':'We build vehicles\nfor firefighters','Бесплатно по России':'Free within Russia','Миасс, Челябинская область':'Miass, Russia','С 1999 года на страже пожарной безопасности':'Protecting people since 1999','Напишите или позвоните':'Get in touch','Принимаем заявки на 2027 год':'Taking orders for 2027','Политика конфиденциальности':'Privacy policy','Поиск':'Search','Фильтры':'Filters','Найти модель':'Find a model','Шасси':'Chassis','Объём воды':'Water capacity','Все объёмы':'All capacities','Только в наличии':'In stock only','Сбросить фильтры':'Reset filters','Нужна помощь с выбором?':'Need help choosing?','Получить консультацию':'Ask our specialists','моделей':'models','По умолчанию':'Default order','По названию':'Name','Сначала в наличии':'In stock first','Цена по запросу':'Price on request','Вода':'Water','Расчёт':'Crew','В наличии':'In stock','Характеристики':'Specifications','Описание':'Description','Гарантия и сервис':'Warranty and service','Похожие модели':'Related vehicles','Связаться с нами':'Get in touch','Производство':'Manufacturing','Обслуживание и ремонт':'Service and repair','Доставка и оплата':'Delivery and payment','Каталог техники':'Vehicle catalog'},
'es':{'Главная':'Inicio','Каталог':'Catálogo','Компания':'Empresa','В наличии':'Disponible','Покупателям':'Para clientes','Пресс-центр':'Prensa','Контакты':'Contactos','Получить предложение':'Solicitar oferta','Смотреть каталог':'Ver catálogo','Подобрать технику':'Elegir vehículo','Производитель пожарной техники':'Fabricante de vehículos contra incendios','Пожарная техника,':'Vehículos de bomberos','которой доверяют':'en los que confiar','Продукция завода':'Nuestros productos','Техника для ваших задач':'Equipos para cada misión','Весь каталог':'Catálogo completo','Модельный ряд':'Nuestros vehículos','Готовы к работе':'Listos para trabajar','Вся техника в наличии':'Todos los vehículos disponibles','Собственное производство':'Producción propia','Технологии, которые\nспасают жизни':'Tecnología que\nsalva vidas','Путь к вашей технике':'Su próximo vehículo','От задачи —\nк готовому решению':'De su misión\na una solución completa','События компании':'Noticias de la empresa','Новости «Приоритета»':'Noticias de PRIORITET','Все публикации':'Todas las publicaciones','Есть задача?\nНайдём решение.':'¿Tiene un desafío?\nTenemos la solución.','Обсудить задачу':'Consultar proyecto','Навигация':'Navegación','Производим технику\nдля пожарных':'Fabricamos vehículos\npara bomberos','Бесплатно по России':'Llamada gratuita en Rusia','Миасс, Челябинская область':'Miass, Rusia','С 1999 года на страже пожарной безопасности':'Protegiendo vidas desde 1999','Напишите или позвоните':'Contáctenos','Принимаем заявки на 2027 год':'Pedidos para 2027','Политика конфиденциальности':'Política de privacidad','Поиск':'Buscar','Каталог техники':'Catálogo de vehículos','Производство':'Producción','Обслуживание и ремонт':'Servicio y reparación','Доставка и оплата':'Entrega y pago'}
}
def tr(s):
 if PAGE['lang']=='ru':return s
 return STRINGS.get(PAGE['lang'],{}).get(s,UI_TRANSLATIONS.get(s,[s,s])[0 if PAGE['lang']=='en' else 1])
def t(s):return ESC(tr(s)).replace('\n','<br>')
def local(path):
 if path.startswith(('mailto:','tel:','#')):return path
 u=urlsplit('https:'+path if path.startswith('//') else path)
 if u.netloc and u.hostname not in ['prioritetmiass.ru','www.prioritetmiass.ru']:return path
 target=unquote(u.path or '/')
 if not target.endswith('/') and (target+'/') in BY_PATH:target+='/'
 if target in BY_PATH or target in ['/search/','/404.html']:
  depth=len([s for s in PAGE['path'].strip('/').split('/') if s]);prefix='../'*depth or './'
  return prefix+target.lstrip('/')+('?' +u.query if u.query else '')+('#'+u.fragment if u.fragment else '')
 return path if u.netloc else 'https://prioritetmiass.ru'+path

def asset(u):
 name=ASSETS.get(u)
 if not name:return ''
 depth=len([s for s in PAGE['path'].strip('/').split('/') if s]);return ('../'*depth or './')+'assets/'+name

def img(u,alt='',cls='',eager=False):
 src=asset(u)
 if not src:return ''
 return f'<img src="{ESC(src)}" alt="{ESC(alt)}" class="{ESC(cls)}" loading="{"eager" if eager else "lazy"}" decoding="async"'+(' fetchpriority="high"' if eager else '')+'>'

def clean_markup(raw,remove_h1=False):
 s=BeautifulSoup(raw,'html.parser')
 for x in s.select('img'):
  src=asset(x.get('src',''))
  if src:x['src']=src
  else:x.decompose()
 for a in s.select('a[href]'):a['href']=local(a['href'])
 if remove_h1:
  for x in s.select('h1'):x.decompose()
 return '\n'.join(line.rstrip() for line in str(s).splitlines())

def routes():
 if PAGE['lang']=='en':return {'home':'/en/','catalog':'/en/catalog/','about':'/en/about-company/','stock':'/en/in-stock/','news':'/en/press-center/','customers':'/en/for-buyers/','contacts':'/en/contact/'}
 if PAGE['lang']=='es':return {'home':'/es/','catalog':'/es/catalog/','about':'/es/compania/','stock':'/es/disponible/','news':'/es/centro-de-prensa/','customers':'/es/para-clientes/','contacts':'/es/contactos/'}
 return {'home':'/','catalog':'/catalog/','about':'/about/','stock':'/specpred/','news':'/press-centr/','customers':'/customers/','contacts':'/contacts/'}

def href(key):
 p=routes()[key]
 if p not in BY_PATH:
  p=next((x['path'] for x in PAGES if x['kind']=={'about':'about','catalog':'catalog','stock':'stock','news':'news','customers':'customers','contacts':'contacts','home':'home'}[key] and x['lang']==PAGE['lang']),p)
 return ESC(local(p))

ICONS={
 'home':'<path d="m3 10 9-7 9 7v11h-6v-8H9v8H3Z"/>',
 'chevron-right':'<path d="m9 5 7 7-7 7"/>',
 'triangle':'<path d="m5 3 16 9-16 9Z"/>',
 'tank':'<path d="M4 5c0-2 16-2 16 0v13c0 3-16 3-16 0V5ZM4 5c0 3 16 3 16 0M4 17c0 3 16 3 16 0M8 2v3m8-3v3"/>',
 'pump':'<circle cx="11" cy="13" r="7"/><path d="M8 13h6m-3-3v6M11 6V3h8v4h-5M4 13H1v5h5m5 2v3M5 23h12"/>',
 'body':'<path d="M3 5h18v14H3zM7 5v14m10-14v14M3 9h18M10 15h4M5 19v3m14-3v3"/>',
 'paint':'<path d="m10 3 5 5-5 5-5-5 5-5Zm2 7 6 6-4 4-5-5m6-2 4-4M2 3h3m12 0h3m0 4h3M3 13v4M2 21h5"/>',
 'chassis':'<path d="M3 9h18M3 15h18M8 9v6m8-6v6M3 7v4m0 2v4m18-10v4m0 2v4M10 7V5h4v2m-4 10v2h4v-2"/>',
 'rail':'<rect x="5" y="3" width="14" height="15" rx="3"/><path d="M5 10h14m-7-7v7M8 18l-3 4m11-4 3 4M7 21h10"/><circle cx="8.5" cy="14.5" r=".7"/><circle cx="15.5" cy="14.5" r=".7"/>',
 'warehouse':'<path d="M3 22V8l9-6 9 6v14M1 22h22M7 22V11h10v11M7 15h10m-10 4h10"/>',
 'career':'<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a7 7 0 0 1 11-6M18 10v10m-5-5h10"/>',
 'partnership':'<path d="m3 8 4-4 5 2 5-2 4 4-4 8-5 4-5-3-4-9Z"/><path d="m7 4 4 5 3-2 6 6M7 12l5 4M9 16l3 2"/>',
 'route':'<circle cx="5" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 5h10a4 4 0 0 1 0 8H7a3 3 0 0 0 0 6h10"/>',

 'person':'<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a7 7 0 0 1 7-7h2a7 7 0 0 1 7 7v2"/>',
 'comment':'<path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z"/><path d="M7 8h10M7 12h6"/>',
 'paperclip':'<path d="m21 11-8.5 8.5a6 6 0 0 1-8.5-8.5l9-9a4 4 0 0 1 5.7 5.7L10 16.4a2 2 0 0 1-2.8-2.8L15 5.8"/>',

 'document':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
 'settings':'<path d="m14 3 1 3 3 1 3-1 1 4-2 2 1 3-3 3-3-1-2 2-4-1 1-3-3-1-3 1-1-4 2-2-1-3 3-3 3 1 2-2Z"/><circle cx="12" cy="12" r="3"/>',

 'grid':'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 'arrow-up-right':'<path d="M7 17 17 7M7 7h10v10"/>',
 'arrow-right':'<path d="M4 12h16m-6-6 6 6-6 6"/>',
 'arrow-up':'<path d="M12 20V4m-6 6 6-6 6 6"/>',
 'chevron':'<path d="m5 8.5 7 7 7-7"/>',
 'phone':'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.1-8.7A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .3 2 .7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.4 1.8.6 2.8.7a2 2 0 0 1 1.8 2.1Z"/>',
 'pin':'<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
 'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'shield':'<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Z"/><path d="m8 12 3 3 5-6"/>',
 'menu':'<path d="M4 6h16M4 12h16M4 18h16"/>',
 'close':'<path d="m6 6 12 12M6 18 18 6"/>',
 'search':'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
 'plus':'<path d="M12 5v14M5 12h14"/>',
 'filter':'<path d="M4 7h9m4 0h3M4 17h3m4 0h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
 'truck':'<path d="M3 5h11v12H3zM14 9h4l3 4v4h-7"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="18" r="2.5"/>',
 'play':'<defs><linearGradient id="film-play-paint" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ff7795"/><stop offset=".5" stop-color="#ee3c62"/><stop offset="1" stop-color="#b61a43"/></linearGradient></defs><path d="M4 2.5 22 12 4 21.5Z" fill="url(#film-play-paint)" stroke="#ffb5c8" stroke-width=".35"/>',
 'people':'<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
 'globe':'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a17 17 0 0 1 0 18 17 17 0 0 1 0-18Z"/>',
 'factory':'<path d="M3 21V10l6 4V8l6 4V3h5v18H3Z"/><path d="M6 17h1m4 0h1m4 0h1"/>'
}
def icon(name,cls=''):
 return f'<svg class="svg-icon {ESC(cls)}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'
ARROW=icon('arrow-up-right','arrow')

def btn(label,key=None,cls='',context='Общий запрос',model=''):
 mode='callback' if label=='Заказать звонок' or 'звонок' in context.lower() else 'proposal'
 return f'<a class="btn {cls}" href="{href(key)}">{t(label)}{icon("arrow-right","arrow")}</a>' if key else f'<button type="button" class="btn {cls}" data-quote="{ESC(context)}" data-quote-mode="{mode}"{f' data-quote-model="{ESC(model)}"' if model else ''}>{t(label)}{icon("arrow-right","arrow")}</button>'

def brand():
 depth=len([s for s in PAGE['path'].strip('/').split('/') if s]);prefix='../'*depth or './';logo=prefix+'assets/brand-horizontal.svg?v='+BRAND_VERSION
 return f'<a class="brand" href="{href("home")}" aria-label="Приоритет — {t("Главная")}"><img class="brand-logo" src="{logo}" alt="ПРИОРИТЕТ — фирменный логотип" width="280" height="64"></a>'

def menu_link(label,path,with_arrow=False):
 return f'<a class="mega-link" href="{ESC(local(path))}">{icon("arrow-right") if with_arrow else ""}<span>{t(label)}</span></a>'
def menu_card(category,title=None):
 product=next((pr for pr in category['products'] if '.png' in pr['image'].lower()),category['products'][0])
 return f'<a class="mega-card" href="{ESC(local(category["path"]))}">{img(product["image"],category["h1"])}<span class="mega-card-copy"><strong>{t(title or category["h1"])}</strong><span class="mega-card-count">{len(category["products"])} моделей</span></span>{icon("arrow-right","mega-card-arrow")}</a>'
def mega_catalog():
 by={p['path'].strip('/').split('/')[-1]:p for p in CATS}
 tanks=by['pozharnye-avtocisterny'];rescue=by['pozharnye-i-avarijno-spasatelnye-avtomobili'];aerial=by['pozharnaya-vysotnaya-tehnika']
 tank_links=''.join(menu_link(label,tanks['path']+'?chassis='+value) for label,value in [('На шасси КАМАЗ','КАМАЗ'),('На шасси УРАЛ','УРАЛ'),('На шасси JAC','JAC'),('На шасси ГАЗ','ГАЗ')])
 special_links=''.join(menu_link(by[slug]['h1'],by[slug]['path']) for slug in ['malye-pozharnye-mashiny','nasosno-rukavnye-kompleksy','aerodromnye-pozharnye-avtomobili','avtomobili-poroshkovogo-tusheniya','emkostnaya-tehnika'])
 return f'''<div class="wrap mega-grid"><div class="mega-column">{menu_card(tanks)}{tank_links}<a class="mega-all" href="{ESC(local(tanks['path']))}">{t('Все автоцистерны')}{icon('arrow-right')}</a></div><div class="mega-column">{menu_card(rescue)}{special_links}</div><div class="mega-column">{menu_card(aerial)}{menu_link('Автоцистерны с лестницей',aerial['path']+'?q=АЦЛ')}{menu_link('Пожарные автолестницы',aerial['path']+'?q=АЛ')}<div class="mega-subtitle">{t('Покупателям')}</div>{menu_link('Гарантия и сервис',routes()['customers']+'#warranty',True)}{menu_link('Доставка и оплата',routes()['customers']+'#delivery',True)}{menu_link('Приобретение в лизинг',routes()['customers']+'#leasing',True)}</div><aside class="mega-sidebar"><a class="mega-promo" href="{href('stock')}">{img('@kamaz-scene','Пожарная автоцистерна «Приоритет»')}<span class="mega-promo-tag">{t('Приём заявок на 2027 год')}</span><span class="mega-promo-copy"><small>ПРИОРИТЕТ</small><strong>{t('Техника в наличии\nи под заказ')}</strong><span>{t('Смотреть модели')}{icon('arrow-right')}</span></span></a><div class="mega-advice"><h3>{t('Техника под ваши требования')}</h3><p>Поможем подобрать шасси и комплектацию или разработаем индивидуальное решение.</p>{btn('Отправить ТЗ',context='Индивидуальная комплектация и техническое задание')}<a href="{href('catalog')}">{t('Весь каталог с фильтром')}{icon('arrow-right')}</a></div></aside></div>'''
def small_menu(kind):
 if kind=='customers':
  groups=[('Приобретение техники',[('Доставка и оплата',routes()['customers']+'#delivery'),('Приобретение в лизинг',routes()['customers']+'#leasing'),('Техника в наличии',routes()['stock'])]),('Поддержка производителя',[('Гарантия и сервис',routes()['customers']+'#warranty'),('Обслуживание и ремонт',routes()['customers']+'#service'),('Связаться с нами',routes()['contacts'])])]
 elif kind=='about':
  groups=[('О компании',[('О компании',routes()['about']),('История компании',routes()['about']+'#company_history'),('Производство','/novye-tehnologii-proizvodstva/')]),('Надёжность в деталях',[('Наши клиенты',routes()['about']+'#company_clients'),('Наши награды',routes()['about']+'#company_awards'),('Сертификаты и документы',routes()['about']+'#company_documents')])]
 else:
  groups=[('События компании',[('Все публикации',routes()['news']),('Фильм о компании','/videofilm/')]),('Узнайте больше',[('О компании',routes()['about']),('Каталог техники',routes()['catalog']),('Контакты',routes()['contacts'])])]
 columns=''.join(f'<div class="dropdown-column"><h3>{t(title)}</h3>'+''.join(menu_link(label,path) for label,path in links)+'</div>' for title,links in groups)
 return f'<div class="wrap dropdown-grid">{columns}<div class="dropdown-contact">{icon("factory")}<h3>{t("Собственное производство")}</h3><p>Пожарная и специальная техника. С 1999 года.</p>{btn("Получить консультацию",cls="small")}</div></div>'
def burger_icon():
 return '<svg class="svg-icon burger-symbol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><path class="burger-line burger-line-top" d="M4 6h16"/><path class="burger-line burger-line-middle" d="M4 12h16"/><path class="burger-line burger-line-bottom" d="M4 18h16"/></svg>'

def mobile_menu_contact():
 return f'''<section class="mobile-menu-contact" aria-label="{t('Связаться с заводом')}">{btn('Получить предложение',cls='mobile-menu-proposal',context='Коммерческое предложение')}<a class="mobile-contact-row mobile-menu-phone" href="tel:88003338896">{icon('phone')}<span><b>8 800 333 88 96</b><small>{t('Бесплатно по России')}</small></span></a><a class="mobile-contact-row" href="mailto:support@prioritetmiass.ru">{icon('mail')}<span>support@prioritetmiass.ru</span></a><a class="mobile-contact-row mobile-menu-address" href="{href('contacts')}">{icon('pin')}<span>456317, Челябинская область,<br>г. Миасс, ул. 8 Марта, 4</span></a><p class="mobile-contact-row mobile-menu-hours">{icon('clock')}<span>{t('Пн–Пт: 08:15–17:30')}</span></p></section>'''

def header():
 nav=''
 symbols={'catalog':'grid','customers':'partnership','about':'factory','news':'document'}
 for label,key,kinds in [('Каталог','catalog',['catalog','category','product']),('Покупателям','customers',['customers']),('Компания','about',['about']),('Пресс-центр','news',['news'])]:
  active=' active' if PAGE['kind'] in kinds else ''
  content=mega_catalog() if key=='catalog' else small_menu(key)
  nav+=f'<div class="nav-item{active}"><button class="nav-trigger" type="button" data-menu="{key}" aria-controls="menu-{key}" aria-expanded="false"><span class="nav-trigger-label">{icon(symbols[key],"nav-leading-icon")}<span>{t(label)}</span></span>{icon("chevron")}</button><div class="mega-panel" id="menu-{key}" data-panel="{key}" hidden>{content}</div></div>'
 nav+=f'<a class="nav-direct {"active" if PAGE["kind"]=="stock" else ""}" href="{href("stock")}"><span class="nav-trigger-label">{icon("truck","nav-leading-icon")}<span>{t("В наличии")}</span></span></a><a class="nav-direct {"active" if PAGE["kind"]=="contacts" else ""}" href="{href("contacts")}"><span class="nav-trigger-label">{icon("pin","nav-leading-icon")}<span>{t("Контакты")}</span></span></a>'
 languages=''.join(f'<a href="{ESC(local(path))}" lang="{lang}" aria-label="{name}" class="{"active" if PAGE["lang"]==lang else ""}"><img class="lang-flag" src="{ESC(asset("@flag-"+lang))}" alt="" width="18" height="12"><span>{lang.upper()}</span></a>' for lang,path,name in [('ru','/','Русский'),('en','/en/','English'),('es','/es/','Español')])
 return f'''<a href="#main" class="skip">{t('К содержимому')}</a><div class="topbar"><div class="wrap"><span class="topbar-hours">{icon('clock')}<span>{t('Пн–Пт: 08:15–17:30')}</span></span><a class="topbar-address" href="{href('contacts')}">{icon('pin')}<span>г. Миасс, ул. 8 Марта, 4</span></a><div class="topbar-right"><a class="topbar-email" href="mailto:support@prioritetmiass.ru">{icon("mail")}<span>support@prioritetmiass.ru</span></a><a class="topbar-local-phone" href="tel:+73513289969">+7 (3513) 28-99-69</a><button type="button" class="topbar-callback" data-quote="Заказать звонок" data-quote-mode="callback">{t('Заказать звонок')}{icon("arrow-up-right")}</button><span class="lang-switch">{languages}</span></div></div></div><header class="site-header"><div class="wrap header-inner">{brand()}<nav class="main-nav" id="main-nav" aria-label="Основная навигация">{nav}<a class="mobile-nav-catalog" href="{href('catalog')}">{t('Весь каталог')}{icon('arrow-right')}</a>{mobile_menu_contact()}</nav><div class="header-actions"><a class="header-phone" href="tel:88003338896"><span class="phone-symbol">{icon('phone')}</span><span class="header-phone-copy"><b>8 800 333 88 96</b><small><span class="phone-accent-dot" aria-hidden="true"></span><span class="phone-caption">{t('Бесплатно по России')}</span></small></span></a><button class="btn header-quote" type="button" data-quote="Коммерческое предложение">{t('Получить предложение')}{icon('arrow-right')}</button><a class="icon-btn header-search" href="{ESC(local('/search/'))}" aria-label="{t('Поиск')}">{icon('search')}</a><button type="button" class="icon-btn menu-toggle" aria-label="{t('Открыть меню')}" data-open-label="{t('Открыть меню')}" data-close-label="{t('Закрыть меню')}" aria-expanded="false" aria-controls="main-nav">{burger_icon()}</button></div></div></header><div class="menu-backdrop" hidden></div>'''

def cta():
 return f'<section class="cta-section cta-illustrated"><div class="cta-illustration" aria-hidden="true">{img("@engineer","","cta-person")}</div><div class="wrap cta-inner"><div class="cta-copy"><div class="eyebrow">{t("Решение начинается с диалога")}</div><h2>{t("Есть задача?\nНайдём решение.")}</h2><p>Поможем подобрать шасси, комплектацию и оборудование под ваши условия эксплуатации.</p></div><div class="cta-actions">{btn("Обсудить задачу")}<a class="cta-phone" href="tel:88003338896">8 800 333 88 96</a></div></div></section>'


def mobile_navigation():
 items=[('Главная','home','home',['home']),('Каталог','catalog','grid',['catalog','category','product']),('В наличии','stock','truck',['stock']),('Контакты','contacts','pin',['contacts'])]
 links=''
 for label,key,symbol,kinds in items:
  active=' is-active' if PAGE['kind'] in kinds else ''
  current=' aria-current="page"' if PAGE['path']==routes()[key] else ''
  links+=f'<a class="mobile-bottom-link{active}" href="{href(key)}"{current}>{icon(symbol)}<span>{t(label)}</span></a>'
 return f'<nav class="mobile-bottom-nav" aria-label="{t("Основные разделы")}">{links}</nav>'

def footer():
 catalog_links=''.join(f'<li><a href="{ESC(local(p["path"]))}">{t(p["h1"])}</a></li>' for p in CATS)
 return f'''<footer class="footer"><div class="wrap"><div class="footer-top">{brand()}<p>{t('Пожарная безопасность — наш приоритет')}</p></div><div class="footer-grid"><div class="footer-catalog"><h3>{t('Каталог техники')}</h3><ul>{catalog_links}</ul><a class="footer-all" href="{href('catalog')}">{t('Весь каталог')}{icon('arrow-right')}</a></div><div><h3>{t('Покупателям')}</h3><ul><li><a href="{href('stock')}">{t('В наличии')}</a></li><li><a href="{href('customers')}#warranty">{t('Гарантия и сервис')}</a></li><li><a href="{href('customers')}#service">{t('Обслуживание и ремонт')}</a></li><li><a href="{href('customers')}#delivery">{t('Доставка и оплата')}</a></li><li><a href="{href('customers')}#leasing">{t('Приобретение в лизинг')}</a></li></ul></div><div><h3>{t('Компания')}</h3><ul><li><a href="{href('about')}">{t('О компании')}</a></li><li><a href="{ESC(local('/novye-tehnologii-proizvodstva/'))}">{t('Производство')}</a></li><li><a href="{href('about')}#company_documents">{t('Документы')}</a></li><li><a href="{href('news')}">{t('Пресс-центр')}</a></li><li><a href="{href('contacts')}">{t('Контакты')}</a></li></ul></div><div class="footer-contact"><h3>{t('Связаться с заводом')}</h3><a class="footer-phone" href="tel:88003338896">{icon('phone')}<span class="footer-phone-copy"><b>8 800 333 88 96</b><small>{t('Бесплатно по России')}</small></span></a><a class="footer-email" href="mailto:support@prioritetmiass.ru">{icon('mail')}support@prioritetmiass.ru</a><p class="footer-address">{icon('pin')}<span>456317, Челябинская область,<br>г. Миасс, ул. 8 Марта, 4</span></p><p class="footer-hours">{icon('clock')}<span>{t('Пн–Пт: 08:15–17:30')}</span></p>{btn('Получить предложение',cls='small')}</div></div><div class="footer-bottom"><span>© 2026 ООО «Приоритет». Все права защищены.</span><a href="{ESC(local('/privacy-policy/'))}">{t('Политика конфиденциальности')}</a><span>{t('Производитель пожарной техники')}</span></div><p class="footer-notice">{t('Не является публичной офертой. Информация на сайте носит информационный характер.')}</p></div></footer>{mobile_navigation()}<div class="mobile-cta"><a class="btn outline" href="tel:88003338896">{icon('phone')}8 800 333 88 96</a>{btn('Получить предложение',cls='small')}</div><a class="back-top" href="#top" aria-label="Наверх" aria-hidden="true" tabindex="-1" hidden>{icon('arrow-up')}</a>'''

def modals():
 return request_dialog(globals())+f'<dialog class="modal lightbox" id="image-dialog" aria-label="Просмотр изображения"><div class="modal-inner"><button class="modal-close" data-close type="button" aria-label="Закрыть">{icon("close")}</button><button type="button" class="lightbox-nav" data-lightbox-direction="-1" aria-label="{t('Предыдущая фотография')}" hidden>{icon("arrow-right")}</button><img alt=""><button type="button" class="lightbox-nav" data-lightbox-direction="1" aria-label="{t('Следующая фотография')}" hidden>{icon("arrow-right")}</button></div></dialog>'

def breadcrumbs(name=None,catalog=False):
 separator=f'<span class="breadcrumb-separator" aria-hidden="true">{icon("chevron-right")}</span>'
 current=ESC(name or PAGE['h1'])
 items=f'<li><a href="{href("home")}">{icon("home")}<span>{t("Главная")}</span></a></li>'
 if catalog:items+=f'<li>{separator}<a href="{href("catalog")}">{t("Каталог")}</a></li>'
 items+=f'<li class="breadcrumb-current">{separator}<span aria-current="page" title="{current}">{current}</span></li>'
 return f'<nav class="wrap breadcrumbs" aria-label="{t("Хлебные крошки")}"><ol>{items}</ol></nav>'

def heading(title=None,eyebrow=None,intro=None):
 return f'<div class="wrap page-heading">'+(f'<div class="eyebrow">{t(eyebrow)}</div>' if eyebrow else '')+f'<h1>{ESC(title or PAGE["h1"])}</h1>'+(f'<p>{ESC(intro)}</p>' if intro else '')+'</div>'

CATS=[p for p in PAGES if p['kind']=='category' and p['lang']=='ru']
ORDER=['pozharnye-avtocisterny','pozharnye-i-avarijno-spasatelnye-avtomobili','pozharnaya-vysotnaya-tehnika','malye-pozharnye-mashiny','nasosno-rukavnye-kompleksy','aerodromnye-pozharnye-avtomobili','avtomobili-poroshkovogo-tusheniya','emkostnaya-tehnika']
CATS.sort(key=lambda p:ORDER.index(p['path'].strip('/').split('/')[-1]))
ALL_PRODUCTS={}
for p in PAGES:
 for pr in p['products']:
  if pr['path'] not in ALL_PRODUCTS:ALL_PRODUCTS[pr['path']]=pr
for p in PAGES:
 if p['kind']=='product' and p['path'] not in ALL_PRODUCTS:
  ALL_PRODUCTS[p['path']]={'path':p['path'],'name':p['h1'].replace('Автоцистерна пожарная ',''),'image':p['images'][0] if p['images'] else '', 'price':'','spec':' '.join(' '.join(r) for r in p.get('table',[])),'chassis':next((x for x in ['КАМАЗ','УРАЛ','JAC','SOLLERS','МАЗ','ГАЗ','IVECO','AMT','HONGYAN'] if x in p.get('intro','').upper()),'Другое'),'capacity':'','available':False}
MONTHS={'января':1,'февраля':2,'марта':3,'апреля':4,'мая':5,'июня':6,'июля':7,'августа':8,'сентября':9,'октября':10,'ноября':11,'декабря':12}
def dateval(p):
 try:
  parts=p.get('date','').split();return int(parts[-1])*10000+MONTHS.get(parts[1],1)*100+int(parts[0])
 except:return 0
NEWS=sorted([p for p in PAGES if p['kind']=='article' and p.get('date') and p['lang']=='ru'],key=dateval,reverse=True)

def specvals(pr):
 raw=pr['spec'];water=''
 m=re.search(r'(?:цистерна с водой|цистерна для воды|water tank|water capacity)\D{0,30}([0-9][0-9 ]*(?:[.,][0-9]+)?)\s*(м3|м³|m3|m³|л|l\b|liters?|litres?)?',raw,re.I)
 if m:
  value=float(m[1].replace(' ','').replace(',','.'));unit=(m[2] or '').lower()
  if unit in ['л','l','liter','liters','litre','litres'] or (value>100 and not unit):value/=1000
  if value>0:water=f'{value:g}'
 crew=re.search(r'(?:боевой расч[её]т|crew)\s*[-–:]?\s*(\d+)',raw,re.I)
 return water,crew[1] if crew else ''

def card(pr):
 water,crew=specvals(pr);price=pr['price'] or tr('Цена по запросу')
 return f'''<article class="product-card" data-name="{ESC(pr['name'].lower())}" data-chassis="{ESC(pr['chassis'])}" data-water="{ESC(water)}" data-stock="{int(pr['available'])}"><a class="product-image" href="{ESC(local(pr['path']))}" aria-label="{ESC(pr['name'])}">{img(pr['image'],pr['name'])}</a>{f'<span class="badge">{t("В наличии")}</span>' if pr['available'] else ''}<div class="product-info"><span class="model-brand">{ESC(pr['chassis'])} / PRIORITET</span><h3><a href="{ESC(local(pr['path']))}">{ESC(pr['name'])}</a></h3><div class="mini-spec"><span>{t('Шасси')}<b>{ESC(pr['chassis'])}</b></span>{f'<span>{t("Вода")}<b>{ESC(water)} м³</b></span>' if water else ''}{f'<span>{t("Расчёт")}<b>{crew} чел.</b></span>' if crew else ''}</div><a class="product-bottom" href="{ESC(local(pr['path']))}"><strong>{ESC(price)}</strong>{ARROW}</a></div></article>'''

def catcard(p,i):
 pr=p['products'][0] if p['products'] else {};image=pr.get('image','');name=p['h1']
 return f'<a class="category-card" href="{ESC(local(p["path"]))}"><h3>{ESC(name)}</h3><p>{len(p["products"])} моделей</p>{img(image,name)}<span class="cat-link">Характеристики и комплектации <b aria-hidden="true">{icon("arrow-up-right")}</b></span></a>'

def newscard(p):
 image=next((u for u in p['images'] if asset(u)),'@company')
 return f'<a class="news-card" href="{ESC(local(p["path"]))}"><div class="news-img">{img(image,p["h1"])}</div><div class="news-meta"><span>{ESC(p.get("date",""))}</span><span>Новости</span></div><h3>{ESC(p["h1"])}</h3>{ARROW}</a>'

def stats():
 items=[('factory','1999','Год основания компании','@metric-factory'),('people','350','Сотрудников компании','@metric-team'),('truck','500<span>+</span>','Модификаций спецтехники','@metric-range'),('globe','25','Стран поставки техники','@metric-geography')]
 cards=''.join(f'<div class="stat" data-metric="{photo.removeprefix("@metric-")}">{img(photo,"","stat-photo")}<div class="stat-top"><span class="stat-icon">{icon(symbol)}</span></div><b>{value}</b><p>{t(label)}</p></div>' for symbol,value,label,photo in items)
 return f'<div class="wrap stats" aria-label="{t("Приоритет в цифрах")}">{cards}</div>'


def home_hero():
 count=sum(p['kind']=='product' and p['lang']=='ru' for p in PAGES)
 return f'''<section class="hero hero-factory"><img src="{ESC(asset('@hero-original'))}" alt="Пожарная автоцистерна «Приоритет» на шасси КАМАЗ" class="hero-photo" width="2400" height="1086" loading="eager" decoding="async" fetchpriority="high"><div class="wrap"><div class="hero-copy"><div class="hero-kicker"><span></span>ПРИОРИТЕТ · {t('Завод пожарной техники')}</div><h1>{t('Пожарные автомобили')}<span>{t('напрямую от производителя')}</span></h1><p>{t('С 1999 года создаём пожарную и аварийно-спасательную технику. Серийные автомобили и индивидуальные решения для ваших задач.')}</p><div class="hero-buttons">{btn('Подобрать технику')}<a class="hero-catalog-link" href="{href('catalog')}"><span><strong>{t('Открыть каталог')}</strong><small>{count} {t('модели техники')}</small></span>{icon('arrow-right')}</a></div><a class="hero-orders" href="{href('stock')}"><span class="live-dot"></span>{t('Принимаем заявки на 2027 год')}{icon('arrow-right')}</a></div></div></section>'''

def chassis_logos():
 brands=[('kamaz','КАМАЗ'),('ural','УРАЛ'),('jac','JAC'),('gaz','ГАЗ'),('sollers','SOLLERS'),('iveco','IVECO')]
 marks=''.join(f'<figure class="brand-mark" data-brand="{slug}">{img("@chassis-"+slug,name)}</figure>' for slug,name in brands)
 return f'<div class="wrap brand-line"><span class="brand-label">{t("Работаем на ведущих шасси")}</span><div class="brand-marks">{marks}</div></div>'

def company_video():
 poster=asset('@film-poster') or asset('@company')
 return f'<section class="section company-film" aria-labelledby="film-title"><div class="wrap film-layout"><div class="film-copy"><div class="film-heading"><div class="eyebrow">{t("Завод изнутри")}</div><h2 id="film-title">{t("Фильм о компании «Приоритет»")}</h2></div><p>{t("Посмотрите на производство и технику «Приоритета» в фильме о компании.")}</p><div class="film-caption"><span>{t("Производство. Команда. Пожарная техника.")}</span><a class="link-arrow" href="{ESC(local("/videofilm/"))}">{t("Открыть страницу фильма")}{ARROW}</a></div></div><div class="film-media"><div class="film-player"><video id="company-film-video" controls playsinline preload="none" poster="{ESC(poster)}" aria-label="{t("Фильм о компании «Приоритет»")}"><source src="{ESC(COMPANY_FILM["url"])}" type="{ESC(COMPANY_FILM["type"])}"><a href="{ESC(COMPANY_FILM["url"])}">{t("Смотреть фильм")}</a></video><button class="film-play" id="film-play" type="button" aria-label="{t("Смотреть фильм")}" hidden><span class="film-play-icon">{icon("play")}</span><span>{t("Смотреть фильм")}</span></button></div><p id="film-fallback" class="film-fallback" hidden><a href="{ESC(COMPANY_FILM["sourcePage"])}" target="_blank" rel="noopener">{t("Открыть фильм на основном сайте")}{ARROW}</a></p></div></div></section>'


def home():
 return render_home(globals())

def catalog():
 return render_catalog(globals())

def product():
 return render_product(globals())

def company_content():
 return render_company_content(globals())

def about():
 return breadcrumbs()+heading(eyebrow='Собственное производство',intro='Российский производитель пожарной, аварийно-спасательной и специальной техники. Работаем с 1999 года.')+f'''<section class="content-section"><div class="wrap feature-split"><div class="feature-visual">{img('@company','Пожарно-спасательная техника компании «Приоритет»',eager=True)}</div><div class="feature-copy"><h2>Создаём технику.<br>Сохраняем жизни.</h2><p>Компания «Приоритет» — сплочённая профессиональная команда высококлассных специалистов. Мы создаём удобную, функциональную и надёжную специальную технику.</p><ul class="feature-list"><li>Современные технологии и оборудование</li><li>Контроль качества на каждом этапе</li><li>Индивидуальное исполнение под задачи заказчика</li></ul>{btn('Обсудить задачу')}</div></div></section>'''+stats()+company_content()+cta()

def customers():
 return breadcrumbs()+heading(eyebrow='Поддержка на каждом этапе',intro='От выбора комплектации до обслуживания автомобиля. Решаем вопросы приобретения, доставки и эксплуатации техники.')+render_buyers(globals())+cta()

def contacts():
 return breadcrumbs()+heading(eyebrow='Остаёмся на связи',intro='Обсудим вашу задачу, подберём технику и ответим на вопросы о комплектации, поставке и сервисе.')+render_contacts(globals())+cta()

def news():
 items=[p for p in PAGES if p['kind']=='article' and p.get('date') and p['lang']==PAGE['lang']]
 items.sort(key=dateval,reverse=True)
 shared=Homepage(globals())
 cards=''.join(shared.news_card(p,i==0,'press-news-card') for i,p in enumerate(items))
 return breadcrumbs()+heading(title=tr('Пресс-центр'),eyebrow='События компании',intro='Новые разработки, поставки техники, выставки и жизнь нашего производства.')+f'<div class="home-page press-page"><section class="home-section home-news press-news"><div class="wrap"><div class="press-news-toolbar"><span>{t("Публикации компании")}</span></div><div class="home-news-layout" id="news-grid">'+cards+f'</div><div class="pagination-more"><button class="btn outline" type="button" id="news-more" hidden>{t("Показать ещё новости")}{ARROW}</button></div></div></section></div>'+cta()

def article():
 if PAGE['path']=='/perevozka-negabaritnyh-gruzov/':return render_logistics(globals())
 image=next((u for u in PAGE['images'] if asset(u)),'');raw=PAGE['html'];s=BeautifulSoup(raw,'html.parser')
 # The page title is already rendered in the page heading.
 for h in list(s.select('h2')):
  if h.get_text(' ',strip=True)==PAGE['h1']:h.decompose()
 for x in list(s.select('p')):
  if x.get_text(' ',strip=True)==PAGE.get('date') and PAGE.get('date'):x.decompose()
 media=''.join(f'<p><a class="btn outline" href="{ESC(u)}" target="_blank" rel="noopener">{t('Смотреть видео')}{icon('arrow-up-right')}</a></p>' for u in PAGE.get('media',[]))
 records=json.loads((ROOT/'data/article-media.json').read_text()).get(PAGE['path'],[])
 if records:media=media_player(globals(),records,asset(image),PAGE['h1'])
 return breadcrumbs()+f'<div class="wrap page-heading article-head"><div class="eyebrow">{t("Пресс-центр") if PAGE.get("date") else t("Компания")}</div><h1>{ESC(PAGE["h1"])}</h1>'+ (f'<p class="article-meta">{ESC(PAGE["date"])}</p>' if PAGE.get('date') else '')+'</div>'+ (f'<div class="wrap">{img(image,PAGE["h1"],"article-hero",True)}</div>' if image else '')+f'<section class="article-body"><div class="wrap"><div class="rich-content">{clean_markup(str(s))}{media}</div>'+ (f'<div class="gallery">'+''.join(f'<button data-lightbox="{ESC(asset(u))}" type="button" aria-label="Увеличить фото">{img(u,PAGE["h1"])}</button>' for u in PAGE['images'][1:9] if asset(u))+'</div>' if len(PAGE['images'])>1 else '')+f'<div style="margin-top:40px"><a class="link-arrow" href="{href("news")}">Все публикации{ARROW}</a></div></div></section>'+cta()

def search():
 return breadcrumbs('Поиск')+heading(title='Поиск по сайту',intro='Найдите модель техники, раздел или публикацию.')+f'<div class="wrap" style="padding-bottom:100px"><form class="search-form" id="site-search"><label for="site-query" class="sr-only" hidden>Поисковый запрос</label><input type="search" id="site-query" name="q" placeholder="Например: АЦ-6,0 или гарантия" required><button class="btn">Найти</button></form><p id="search-count" class="muted" aria-live="polite"></p><div class="search-results" id="search-results"></div></div>'

def localize_ui(markup):
 if PAGE['lang']=='ru':return markup
 translations=json.loads((ROOT/'data/ui-translations.json').read_text());lang_index=0 if PAGE['lang']=='en' else 1
 soup=BeautifulSoup(markup,'html.parser')
 for node in list(soup.find_all(string=True)):
  original=str(node);st=original.strip()
  if st in translations:node.replace_with(original.replace(st,translations[st][lang_index]))
  elif re.fullmatch(r'\d+ моделей',st):node.replace_with(re.sub('моделей','models' if lang_index==0 else 'modelos',original))
  elif 'чел.' in st:node.replace_with(original.replace('чел.','people' if lang_index==0 else 'personas'))
 for e in soup.select('[aria-label],[placeholder]'):
  for attr in ['aria-label','placeholder']:
   if e.get(attr) in translations:e[attr]=translations[e[attr]][lang_index]
 return str(soup)

def render(p):
 global PAGE;PAGE=p
 kind=p['kind'];body={'home':home,'catalog':catalog,'category':catalog,'stock':catalog,'product':product,'about':about,'customers':customers,'contacts':contacts,'news':news,'article':article,'search':search}.get(kind,article)()
 depth=len([s for s in p['path'].strip('/').split('/') if s]);prefix='../'*depth or './'
 home_assets=(f'<link rel="stylesheet" href="{prefix}assets/home.css?v={HOME_VERSION}"><script src="{prefix}assets/home.js?v={HOME_VERSION}" defer></script>' if kind in ['home','catalog','category','stock','product'] else '')
 if kind=='news':home_assets=f'<link rel="stylesheet" href="{prefix}assets/home.css?v={HOME_VERSION}">'
 content_assets=(f'<link rel="stylesheet" href="{prefix}assets/content.css?v={CONTENT_VERSION}">' if kind in ['about','customers','contacts'] or p['path']=='/perevozka-negabaritnyh-gruzov/' else '')
 commerce_assets=(f'<link rel="stylesheet" href="{prefix}assets/commerce.css?v={COMMERCE_VERSION}"><script src="{prefix}assets/commerce.js?v={COMMERCE_VERSION}" defer></script>' if kind in ['catalog','category','stock','product'] or p['path'] in json.loads((ROOT/'data/article-media.json').read_text()) else '')
 if kind=='home':commerce_assets=f'<link rel="stylesheet" href="{prefix}assets/commerce.css?v={COMMERCE_VERSION}">'
 # Preserve original title and description verbatim; omit absent descriptions.
 metadata=f'<title>{ESC(p["title"])}</title>'+(f'<meta name="description" content="{ESC(p["description"])}">' if p['description'] is not None else '')
 return f'''<!doctype html><html lang="{p['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{metadata}<meta name="robots" content="noindex, nofollow"><meta name="googlebot" content="noindex, nofollow"><meta name="yandex" content="noindex, nofollow"><meta name="theme-color" content="#e32629"><link rel="canonical" href="{ESC(p.get('source','https://prioritetmiass.ru'+p['path']))}"><link rel="icon" type="image/svg+xml" href="{prefix}assets/brand.svg"><link rel="stylesheet" href="{prefix}assets/site.css?v={ASSET_VERSION}"><link rel="stylesheet" href="{prefix}assets/chrome.css?v={ASSET_VERSION}"><script src="{prefix}assets/site.js?v={ASSET_VERSION}" defer></script>{home_assets}{content_assets}{commerce_assets}<link rel="stylesheet" href="{prefix}assets/forms.css?v={ASSET_VERSION}"></head><body id="top" data-depth="{depth}" data-kind="{kind}">{localize_ui(header())}<main id="main">{localize_ui(body)}</main>{localize_ui(footer())}{localize_ui(modals())}</body></html>'''

if __name__=='__main__':
 for p in PAGES:
  out=ROOT/p['path'].lstrip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text('\n'.join(re.sub(r'^[ \t]+',lambda m:m[0].expandtabs(2),line.rstrip()) for line in render(p).splitlines())+'\n')
 p={'path':'/search/','lang':'ru','kind':'search','h1':'Поиск по сайту','title':'Поиск — ПРИОРИТЕТ','description':None};out=ROOT/'search/index.html';out.parent.mkdir(exist_ok=True);out.write_text('\n'.join(re.sub(r'^[ \t]+',lambda m:m[0].expandtabs(2),line.rstrip()) for line in render(p).splitlines())+'\n')
 p={'path':'/','lang':'ru','kind':'article','h1':'Страница не найдена','title':'Страница не найдена — ПРИОРИТЕТ','description':None,'html':'<p>Проверьте адрес или воспользуйтесь каталогом и поиском по сайту.</p>','images':[]};(ROOT/'404.html').write_text(render(p).replace('<head>','<head><base href="/prioritetmiass-new/">'))
 (ROOT/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
 (ROOT/'.nojekyll').write_text('')
 searchdata=[{'path':p['path'],'title':p['h1'],'kind':p['kind'],'text':BeautifulSoup(p.get('html',''),'html.parser').get_text(' ',strip=True)[:3500]} for p in PAGES if p['lang']=='ru']
 (ROOT/'assets/search-index.json').write_text(json.dumps(searchdata,ensure_ascii=False))
 manifest=[{'path':p['path'],'source':p['source'],'title':p['title'],'description':p['description'],'kind':p['kind']} for p in PAGES]
 (ROOT/'data/routes.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 print('Built',len(PAGES)+2,'HTML pages; original titles/descriptions retained; all pages noindex, nofollow.')
