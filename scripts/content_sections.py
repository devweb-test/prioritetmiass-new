"""Open information sections rendered from the captured company and buyer pages."""
import json
import re
from bs4 import BeautifulSoup
from form_components import inline_request


def groups(raw):
    result = []
    for node in BeautifulSoup(raw, 'html.parser').children:
        if getattr(node, 'name', None) == 'h2':
            result.append({'title': node.get_text(' ', strip=True), 'nodes': []})
        elif result and getattr(node, 'name', None):
            result[-1]['nodes'].append(node)
    return result


class Content:
    def __init__(self, c):
        self.c = c
        self.e, self.t, self.img = c['ESC'], c['t'], c['img']
        self.icon, self.btn, self.local = c['icon'], c['btn'], c['local']
        self.data = json.loads((c['ROOT'] / 'data/home-content.json').read_text())

    def heading(self, title, kicker='', intro=''):
        return (f'<div class="info-heading"><div>'
                + (f'<div class="eyebrow">{self.t(kicker)}</div>' if kicker else '')
                + f'<h2>{self.t(title)}</h2></div>'
                + (f'<p>{self.t(intro)}</p>' if intro else '') + '</div>')

    def section(self, anchor, title, body, cls='', kicker='', intro=''):
        return (f'<section class="info-section {cls}" id="{anchor}"><div class="wrap">'
                + self.heading(title, kicker, intro) + body + '</div></section>')

    def prose(self, nodes):
        markup = self.c['clean_markup'](''.join(str(n) for n in nodes))
        return '<div class="info-prose">' + '\n'.join(line.rstrip() for line in markup.splitlines()) + '</div>'

    def mail(self, email, cls='contact-link'):
        return f'<a class="{cls}" href="mailto:{self.e(email)}">{self.icon("mail")}<span>{self.e(email)}</span>{self.icon("arrow-up-right")}</a>'

    def identity_cards(self, key):
        return '<div class="identity-grid">' + ''.join(
            f'<article class="identity-card"><div class="identity-logo">{self.img(x["image"],x["name"])}</div>'
            f'<div><h3>{self.e(x["name"])}</h3><p>{self.e(x["description"])}</p></div></article>'
            for x in self.data[key]) + '</div>'

    def documents(self, key):
        cards = ''
        for item in self.data[key]:
            full = self.e(self.c['asset'](item['image']))
            cards += (f'<article class="document-card"><button class="document-preview" type="button" data-lightbox="{full}" '
                      f'aria-label="{self.t("Открыть документ")}: {self.e(item["title"])}">'
                      f'{self.img(item.get("thumbnail",item["image"]),item["title"])}'
                      f'<span>{self.icon("search")}</span></button><h3>{self.e(item["title"])}</h3>'
                      f'<button class="document-open" type="button" data-lightbox="{full}" data-image-alt="{self.e(item["title"])}">{self.t("Открыть документ")}{self.icon("arrow-up-right")}</button></article>')
        return f'<div class="document-grid {"award-grid" if key=="awards" else ""}">{cards}</div>'

    def company(self):
        source = {g['title']: g for g in groups(self.c['PAGE']['html'])}
        raw_intro = source['О компании']['nodes']
        overview = (f'<div class="company-overview">{self.prose(raw_intro)}'
                    f'<div class="company-signature" aria-hidden="true">{self.img("@brand-vertical", "")}</div></div>')
        result = self.section('company_about', 'О компании', overview, 'company-overview-section', 'Работаем с 1999 года')
        geo = (f'<div class="company-geography"><div>{self.prose(source["География присутствия"]["nodes"])}</div>'
               f'{self.img("@metric-geography", "География присутствия компании «Приоритет»")}</div>')
        result += self.section('company_geography', 'География присутствия', geo, 'company-geography-section', 'Техника работает по всему миру')
        events = []
        for node in source['История компании']['nodes']:
            if node.name == 'label':
                break
            text = node.get_text(' ', strip=True)
            if node.name == 'p' and re.fullmatch(r'\d{4}', text):
                events.append({'year': text, 'nodes': []})
            elif events:
                events[-1]['nodes'].append(node)
        timeline = '<ol class="company-timeline">' + ''.join(
            f'<li><time datetime="{x["year"]}">{x["year"]}</time>{self.prose(x["nodes"])}</li>' for x in events) + '</ol>'
        brands = ''.join(f'<div>{self.img("@chassis-"+brand, name)}</div>' for brand, name in [('ural','УРАЛ'),('kamaz','КАМАЗ'),('gaz','ГАЗ'),('iveco','IVECO')])
        timeline += f'<div class="company-chassis"><h3>{self.t("Стратегическое партнёрство")}</h3><div>{brands}</div></div>'
        result += self.section('company_history', 'История компании', timeline, 'company-history-section', 'От первых машин к сложным комплексам')
        result += self.section('company_clients', 'Наши клиенты', self.identity_cards('clients'), 'company-clients-section', 'Доверие к нашей технике')
        result += self.section('company_partners', 'Наши партнёры', self.identity_cards('partners'), 'company-partners-section', 'Совместная работа')
        reviews = ''
        for x in self.data['reviews']:
            reviews += (f'<article class="company-review"><span class="review-mark" aria-hidden="true">«</span><blockquote>{self.e(x["quote"])}</blockquote>'
                        f'<div class="company-review-author"><b>{self.e(x["author"])}</b><p>{self.e(x["role"])}</p></div>'
                        f'<button type="button" class="company-review-letter" data-lightbox="{self.e(self.c["asset"](x["image"]))}">'
                        f'{self.img(x["image"],self.c["tr"]("Благодарственное письмо"))}<span>{self.t("Открыть письмо")}{self.icon("arrow-up-right")}</span></button></article>')
        result += self.section('company_reviews', 'Отзывы клиентов', f'<div class="company-reviews-grid">{reviews}</div>', 'company-reviews-section', 'Опыт сотрудничества')
        result += self.section('company_awards', 'Наши награды', self.documents('awards'), 'company-awards-section', 'Признание в отрасли')
        result += self.section('company_documents', 'Сертификаты и документы', self.documents('documents'), 'company-documents-section', 'Документы предприятия')
        return '<div class="company-open-content">' + result + '</div>'

    def buyer_groups(self):
        source = groups(self.c['PAGE']['html'])
        return {key: source[i] for i, key in enumerate(['warranty','conditions','service','advantages','delivery','shipping','payment']) if i < len(source)}

    @staticmethod
    def paragraphs(group):
        return [n.get_text(' ', strip=True) for n in group['nodes'] if n.name == 'p' and n.get_text(strip=True)]

    def warranty(self, group):
        cards, current, intro = [], None, []
        for n in group['nodes']:
            if n.name == 'img':
                current = {'image': n['src'], 'parts': []}
                cards.append(current)
            elif current is not None:
                current['parts'].append(n.get_text(' ', strip=True))
            else:
                intro.append(n)
        body = self.prose(intro) if intro else ''
        rendered = ''
        for i, item in enumerate(cards):
            p = item['parts']
            if len(p) < 6:
                continue
            logo = self.img('@chassis-'+['ural','kamaz','iveco','gaz'][i],p[1]) if i < 4 else f'<img src="{self.e(self.local("/"))}assets/brand-original.svg" alt="ПРИОРИТЕТ — фирменный логотип" loading="lazy">'
            rendered += (f'<article class="warranty-card {"manufacturer-warranty" if i==4 else ""}"><div class="warranty-brand">{logo}</div>'
                         f'<h3>{self.e(p[0])}<b>{self.e(p[1])}</b></h3><dl><div><dt>{self.e(p[3])}</dt><dd>{self.e(p[2])}</dd></div>'
                         f'<div><dt>{self.e(p[5])}</dt><dd>{self.e(p[4])}</dd></div></dl></article>')
        body += f'<div class="warranty-grid">{rendered}</div>'
        return self.section('warranty', group['title'], body, 'buyer-warranty-section', 'Ответственность производителя')

    def conditions(self, group):
        p = self.paragraphs(group)
        intro = [x for x in p[:1] if not re.fullmatch(r'\d+\.', x)]
        conditions = [x for x in p[len(intro):] if not re.fullmatch(r'\d+\.', x)]
        body = ''.join(f'<p class="info-lead">{self.e(x)}</p>' for x in intro)
        body += '<ul class="warranty-conditions">' + ''.join(f'<li>{self.icon("shield")}<p>{self.e(x)}</p></li>' for x in conditions) + '</ul>' if conditions else f'<p class="info-lead">{self.t("Полные условия гарантии уточняйте у специалистов завода.")}</p>'
        return self.section('warranty-conditions', group['title'], body, 'buyer-conditions-section')

    def service(self, group):
        p = self.paragraphs(group)
        intro, items = (p[0], p[1:]) if len(p) > 5 else ('',p)
        body = f'<p class="info-lead">{self.e(intro.split("Контакты:")[0].strip())}</p>' if intro else ''
        symbols=['tank','pump','body','paint','chassis']
        body += '<ul class="service-scope">' + ''.join(f'<li>{self.icon(symbols[i%len(symbols)])}<span>{self.e(x)}</span></li>' for i,x in enumerate(items)) + '</ul>'
        figures=''.join(f'<figure><div>{self.img("@repair-"+key,label)}<span>{self.t(label)}</span></div><figcaption><b>{self.t(label)}</b><button type="button" data-lightbox="{self.e(self.c["asset"]("@repair-"+key+"-original"))}" data-image-alt="{self.t("Оригинальная фотография")}: {self.t(label)}">{self.t("Посмотреть оригинал")}{self.icon("search")}</button></figcaption></figure>' for key,label in [('before','До ремонта'),('after','После восстановления')])
        body += f'<div class="repair-comparison">{figures}</div><p class="repair-image-note">{self.t("Качество фото улучшено с помощью ИИ. Оригинальные фотографии доступны для просмотра.")}</p>'
        if 'bol@prioritetmiass.ru' in intro:
            body += (f'<h3 class="service-contact-title">{self.t("Контакты сервисной службы")}</h3><div class="service-contact-grid"><article class="contact-person"><span class="contact-card-icon">{self.icon("people")}</span><h3>Болотских Денис Иванович</h3>'
                     f'{self.mail("bol@prioritetmiass.ru")}<a class="contact-link" href="tel:+79512469517">{self.icon("phone")}<span>+7 951 246 95 17</span></a></article>'
                     f'<article class="contact-person"><span class="contact-card-icon">{self.icon("people")}</span><h3>Князев Игорь</h3>{self.mail("knyazev@prioritetmiass.ru")}</article></div>')
        body += f'<div class="info-action">{self.btn("Получить консультацию",context="Комплексный ремонт и сервис")}</div>'
        return self.section('service', group['title'], body, 'buyer-service-section', 'Обслуживание у производителя')

    def pairs(self, group, cls, symbols):
        p = self.paragraphs(group)
        # A complete source has an introduction followed by title/description pairs.
        intro = p.pop(0) if len(p) % 2 and self.c['PAGE']['lang']!='es' else ''
        # The Spanish source contains only the source card headings.
        entries = [(x,'') for x in p] if self.c['PAGE']['lang']=='es' else list(zip(p[::2],p[1::2]))
        body = f'<p class="info-lead">{self.e(intro)}</p>' if intro else ''
        body += f'<div class="{cls}">' + ''.join(f'<article class="info-card"><span class="contact-card-icon">{self.icon(symbols[i%len(symbols)])}</span><h3>{self.e(title)}</h3><p>{self.e(text)}</p></article>' for i,(title,text) in enumerate(entries)) + '</div>'
        return body

    def payment(self, group):
        p = self.paragraphs(group)
        banks, intro, leasing = [], [], []
        current = None
        for text in p:
            if re.fullmatch(r'(?:Приобрести в Лизинг|Leasing)', text, re.I):
                current = None
                leasing.append(text)
            elif leasing:
                leasing.append(text)
            elif text.upper() in ['СБЕРБАНК','РАЙФФАЙЗЕНБАНК','УБРИР','SBERBANK','RAIFFEISENBANK','UBRIR']:
                current = {'name':text,'details':[]}
                banks.append(current)
            elif current is not None:
                current['details'].append(text)
            else:
                intro.append(text)
        body = ''.join(f'<p class="info-lead">{self.e(x)}</p>' for x in intro)
        body += '<div class="bank-grid">'
        for bank in banks:
            text = '\n'.join(bank['details'])
            text = re.sub(r'\s+(?=(?:к/счёт|БИК|ОКОНХ|ОКПО|ОГРН|ОКАТО|Corr\. acc\.|RCBIC|RCBI|OKONKh|OKPO|OGRN|OKATO)\b)', '\n', text)
            body += f'<article class="bank-card"><span class="contact-card-icon">{self.icon("document")}</span><h3>{self.e(bank["name"])}</h3><p>{self.e(text)}</p></article>'
        body += '</div>'
        return self.section('payment', group['title'], body, 'buyer-payment-section', 'Реквизиты для оплаты'), leasing

    def leasing(self, source):
        text = next((p for p in source if len(p)>90), '')
        phone = next((p for p in source if re.fullmatch(r'8\s*\(3513\).*',p)), '')
        top = (f'<div class="buyer-leasing-intro"><div>{self.heading("Приобретение в лизинг","Варианты приобретения")}'
               + (f'<p class="info-lead">{self.e(text)}</p>' if text else '') + '</div>'
               + (f'<a class="contact-link" href="tel:+73513557474">{self.icon("phone")}<span>{self.e(phone)}</span></a>' if phone else '') + '</div>')
        calculator = f'''<div class="leasing" id="leasing-calculator"><h3>{self.t('Предварительный расчёт лизинга')}</h3><div class="leasing-grid"><div><label for="lease-price">{self.t('Стоимость техники')}</label><output id="lease-price-out">15 000 000 ₽</output><input id="lease-price" type="range" min="5000000" max="50000000" step="500000" value="15000000"></div><div><label for="lease-advance">{self.t('Первоначальный взнос')}</label><output id="lease-advance-out">20 %</output><input id="lease-advance" type="range" min="10" max="50" step="5" value="20"></div><div><label for="lease-months">{self.t('Срок лизинга')}</label><output id="lease-months-out">36 мес.</output><input id="lease-months" type="range" min="12" max="60" step="12" value="36"></div></div><div class="leasing-result"><div><span>{self.t('Сумма финансирования без первого взноса')}</span><b id="lease-result">12 000 000 ₽</b></div>{self.btn('Получить консультацию',context='Приобретение техники в лизинг')}</div><p class="disclaimer">{self.t('Расчёт показывает только сумму финансирования без первоначального взноса. Проценты, комиссии, страхование и условия лизинговой компании не учтены. Точный график платежей рассчитывается индивидуально.')}</p></div>'''
        extra=''.join(f'<input type="hidden" name="lease-{key}" data-lease-value="{key}" data-mail-label="{self.t(label)}">' for key,label in [('price','Стоимость техники'),('advance','Первоначальный взнос'),('months','Срок лизинга'),('financing','Сумма финансирования')])
        form=inline_request(self.c,'lease-request','Обсудим приобретение в лизинг','Параметры расчёта попадут в заявку. Уточним технику и условия приобретения.','Запрос на приобретение техники в лизинг','Пожелания по лизингу','Модель, организация, планируемая дата приобретения',extra)
        return f'<section class="info-section buyer-leasing-section" id="leasing"><div class="wrap">{top}<div class="leasing-request-layout">{calculator}{form}</div></div></section>'

    def buyers(self):
        g = self.buyer_groups()
        nav = ''.join(f'<a href="#{anchor}">{self.t(label)}{self.icon("arrow-right")}</a>' for anchor,label in [('warranty','Гарантия'),('warranty-conditions','Условия гарантии'),('service','Сервис и ремонт'),('delivery','Доставка и оплата'),('payment','Оплата продукции'),('leasing','Лизинг')])
        result = f'<div class="buyers-page"><div class="wrap"><nav class="content-jump-links" aria-label="{self.t("Информация покупателям")}">{nav}</nav></div>'
        result += self.warranty(g['warranty']) + self.conditions(g['conditions']) + self.service(g['service'])
        service_form = inline_request(self.c,'service-request','Поможем вернуть технику в строй','Опишите автомобиль, неисправность или планируемые работы. Специалисты уточнят объём ремонта.','Заявка на ремонт и сервис','Техника и вид ремонта','Модель, год выпуска, состояние и что требуется сделать')
        service_banner=f'<div class="service-request-layout"><div><span class="contact-card-icon">{self.icon("settings")}</span><h3>{self.t("Есть вопросы по ремонту?")}</h3><p>{self.t("Обсудите восстановление, модернизацию и обслуживание техники с заводом. Фотографии состояния автомобиля добавьте к письму.")}</p><a href="tel:88003338896">{self.icon("phone")}8 800 333 88 96</a><small>{self.t("Бесплатно по России")}</small></div>{service_form}</div>'
        result += self.section('service-advantages',g['advantages']['title'],self.pairs(g['advantages'],'buyer-benefits-grid',['clock','shield','settings','factory'])+service_banner,'buyer-benefits-section')
        delivery = self.prose(g['delivery']['nodes']) + self.pairs(g['shipping'],'delivery-options',['truck','rail','warehouse'])
        delivery += f'<a class="delivery-logistics-link" href="{self.e(self.local("/perevozka-negabaritnyh-gruzov/"))}">{self.icon("route")}<div><h3>{self.t("Перевозка негабаритных и тяжеловесных грузов")}</h3><p>{self.t("Еврофуры, тралы и тягачи: параметры транспорта и запрос перевозки.")}</p></div>{self.icon("arrow-right")}</a>'
        result += self.section('delivery',g['delivery']['title'],delivery,'buyer-delivery-section','Поставки по России')
        payment, leasing = self.payment(g['payment'])
        result += payment + self.leasing(leasing)
        return result + '</div>'

    def contacts(self):
        route = 'https://yandex.ru/maps/?text=%D0%9C%D0%B8%D0%B0%D1%81%D1%81%2C%208%20%D0%9C%D0%B0%D1%80%D1%82%D0%B0%2C%204'
        m = self.data['map']
        lng, lat = m['longitude'], m['latitude']
        embed = f'https://www.openstreetmap.org/export/embed.html?bbox={lng-.012}%2C{lat-.007}%2C{lng+.012}%2C{lat+.007}&amp;layer=mapnik&amp;marker={lat}%2C{lng}'
        hotline = (f'<section class="contact-hotline"><div><span class="contact-card-icon">{self.icon("phone")}</span><div><span>{self.t("Бесплатная горячая линия по России")}</span><a href="tel:88003338896">8 800 333 88 96</a></div></div>'
                   f'<div class="contact-hotline-actions">{self.btn("Заказать звонок",context="Заказать звонок")}<a class="btn light" href="mailto:sale@prioritetmiass.ru">{self.icon("mail")}{self.t("Написать в отдел продаж")}</a></div></section>')
        info = [
            ('pin','Производство и офис','<p>456317, Челябинская область,<br>г. Миасс, ул. 8 Марта, дом 4</p>'),
            ('clock','Время работы',f'<p>{self.t("Пн–Пт: 08:15–17:30")}<br>{self.t("Обед: 12:30–13:15")}<br>{self.t("Сб, Вс: выходные")}</p>'),
            ('phone','Телефон / факс','<a class="contact-detail-value" href="tel:+73513289969">+7 (3513) 28-99-69</a>'),
            ('mail','Общая почта','<a class="contact-detail-value" href="mailto:info@prioritetmiass.ru">info@prioritetmiass.ru</a>'),
        ]
        cards = ''.join(f'<article class="contact-detail"><span class="contact-card-icon">{self.icon(ic)}</span><h3>{self.t(title)}</h3>{body}</article>' for ic,title,body in info)
        location = (f'<article class="contact-location"><iframe src="{embed}" title="{self.t("Расположение завода «Приоритет»")}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>'
                    f'<div><span class="contact-card-icon">{self.icon("pin")}</span><h3>ООО «Приоритет»</h3><p>{self.t("Миасс, улица 8 Марта, 4")}</p><a class="contact-route" href="{route}" target="_blank" rel="noopener">{self.t("Построить маршрут")}{self.icon("arrow-up-right")}</a></div></article>')
        departments = ''.join(f'<article class="contact-department"><span class="contact-card-icon">{self.icon(ic)}</span><h3>{self.t(title)}</h3>{self.mail(email)}</article>' for ic,title,email in [('people','Отдел маркетинга','sale@prioritetmiass.ru'),('truck','Отдел снабжения','sn@prioritetmiass.ru'),('mail','Общие вопросы','support@prioritetmiass.ru')])
        people = ''
        for i,(name,email) in enumerate([('Александр Пилипенко','pilipenko@prioritetmiass.ru'),('Ливенцев Антон','livencev@prioritetmiass.ru'),('Татьяна Патрашкина','patrashkina@prioritetmiass.ru'),('Игорь Князев','knyazev@prioritetmiass.ru')],1):
            people += (f'<article class="contact-person contact-specialist"><div class="specialist-portrait">{self.img("@contact-portrait-"+str(i),self.c["tr"]("Иллюстративный портрет, созданный ИИ"))}</div><div class="specialist-copy"><span class="specialist-role">{self.icon("people")}{self.t("Отдел маркетинга")}</span><h3>{self.t(name)}</h3>{self.mail(email)}</div></article>')
        opportunities=''
        for ic,kicker,title,description,subject,form_title,label,hint,attach in [
            ('career','Карьера','Стать частью команды','Расскажите о вашем опыте и направлении, в котором хотите работать.','Карьера: хочу стать частью команды «Приоритет»','Обсудим работу в «Приоритете»','Опыт и направление работы','Профессия, опыт, интересующее направление','Хотите приложить резюме?'),
            ('partnership','Сотрудничество','Стать дилером','Оставьте контакты компании и регион работы для обсуждения сотрудничества.','Сотрудничество: хочу стать дилером «Приоритета»','Начнём диалог о сотрудничестве','Компания и регион работы','Название компании, регион, направления деятельности','Есть презентация компании?')]:
            opportunities += (f'<article class="contact-opportunity"><span>{self.icon(ic)}</span><div class="eyebrow">{self.t(kicker)}</div><h3>{self.t(title)}</h3><p>{self.t(description)}</p>'
                              f'<button type="button" class="btn" data-quote="{self.e(subject)}" data-quote-mode="proposal" data-quote-title="{self.t(form_title)}" data-quote-intro="{self.t(description)}" data-quote-message-label="{self.t(label)}" data-quote-message-hint="{self.t(hint)}" data-quote-attachment-title="{self.t(attach)}">{self.t("Отправить заявку")}{self.icon("arrow-right")}</button></article>')
        return (f'<div class="contacts-page"><div class="wrap">{hotline}<div class="contact-overview"><div class="contact-details-grid">{cards}</div>{location}</div></div>'
                + self.section('contact-departments','Свяжитесь с нужным отделом',f'<div class="contact-departments-grid">{departments}</div>','contact-departments-section','Прямые контакты')
                + self.section('marketing-team','Контакты специалистов отдела маркетинга',f'<p class="team-image-note">{self.t("Портреты созданы ИИ для макета и не передают внешность сотрудников.")}</p><div class="contact-team-grid">{people}</div>','contact-team-section','Обсудим вашу задачу')
                + self.section('career-and-dealers','Присоединяйтесь к «Приоритету»',f'<div class="contact-opportunities">{opportunities}</div>','contact-opportunities-section','Карьера и сотрудничество') + '</div>')


def render_company_content(c):
    return Content(c).company()


def render_buyers(c):
    return Content(c).buyers()


def render_contacts(c):
    return Content(c).contacts()
