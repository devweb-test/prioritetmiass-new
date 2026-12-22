"""Original transport service, tables, vehicle photos and requests in the new design."""
import json
from form_components import inline_request
from content_sections import Content


def render_logistics(c):
    info = Content(c)
    e, t, img, icon, btn = c['ESC'], c['t'], c['img'], c['icon'], c['btn']
    data = json.loads((c['ROOT']/'data/logistics-content.json').read_text())
    images = data['images']
    hero = (f'<section class="logistics-hero"><div class="wrap logistics-hero-grid"><div><div class="eyebrow">{t("Доставка сложных грузов")}</div><h1>{e(c["PAGE"]["h1"])}</h1>'
            f'<p>{t("Выполняем перевозки крупногабаритных и тяжеловесных грузов разной степени сложности по всей России.")}</p><a class="btn" href="#transport-request">{t("Обсудить перевозку")}{icon("arrow-right")}</a>'
            f'<div class="logistics-hero-tags"><span>{icon("truck")}{t("Еврофуры")}</span><span>{icon("route")}{t("Низкорамные тралы")}</span><span>{icon("globe")}{t("По всей России")}</span></div></div>{img(images[0],"Перевозка пожарной техники на трале",eager=True)}</div></section>')
    gallery = '<div class="logistics-gallery">'+''.join(f'<button type="button" data-lightbox="{e(c["asset"](u))}" aria-label="{t("Открыть фотографию перевозки")}">{img(u,"Перевозка крупногабаритной техники")}</button>' for u in images[1:4])+'</div>'
    result = c['breadcrumbs']()+ '<div class="logistics-page">'+hero+info.section('transport-examples','Перевозим технику к месту работы',gallery,'logistics-examples','Фотографии перевозок')
    types = [
        ('eurotruck','Перевозка еврофурами','Для перевозки грузов в закрытом полуприцепе. Ниже — размеры, объём и грузоподъёмность представленного транспорта.',images[4],images[5],data['tables'][0],'Перевозка еврофурой'),
        ('lowloader','Перевозка на низкорамном трале','Для крупногабаритной и тяжеловесной техники. Сверьте габариты груза с параметрами платформы и передайте требования специалисту.',images[6],images[7],data['tables'][1],'Перевозка тралом')]
    for key,title,intro,photo,scheme,table,subject in types:
        body = (f'<div class="transport-layout"><div class="transport-visual">{img(photo,title)}<button type="button" data-lightbox="{e(c["asset"](scheme))}" aria-label="{t("Увеличить схему")}">{img(scheme,"Схема: "+title)}<span>{icon("search")}{t("Рассмотреть схему")}</span></button></div>'
                f'<div class="transport-specs"><p class="info-lead">{t(intro)}</p><div class="transport-table rich-content">{c["clean_markup"](table)}</div><div class="transport-actions">{btn("Запросить перевозку",context=subject)}<a href="tel:88003338896">{icon("phone")}8 800 333 88 96</a></div></div></div>')
        result += info.section(key,title,body,'transport-section','Транспорт под параметры груза')
    tractors = ''
    for i,photo in enumerate(images[8:10]):
        title, text = data['tractorText'][i*2:i*2+2]
        specs = [('Двигатель','VOLVO '+('469' if i==0 else '510')),('Мощность двигателя',('345' if i==0 else '375')+' л.с.'),('Экологический класс','ЕВРО-5')]
        tractors += f'<article class="tractor-card">{img(photo,title)}<div><span class="eyebrow">VOLVO</span><h3>{e(title)}</h3><dl>'+''.join(f'<div><dt>{t(k)}</dt><dd>{e(v)}</dd></div>' for k,v in specs)+'</dl></div></article>'
    result += info.section('tractors','Тягачи для перевозки',f'<div class="tractor-grid">{tractors}</div>','tractor-section','Транспортный парк')
    form = inline_request(c,'transport','Рассчитаем перевозку вашего груза','Укажите маршрут, массу, габариты и желаемую дату. Уточним способ перевозки и условия.','Запрос на перевозку негабаритного груза','Маршрут и параметры груза','Откуда и куда, масса, длина × ширина × высота, дата перевозки')
    request = (f'<div class="transport-request-layout"><div><span class="contact-card-icon">{icon("route")}</span><h2>{t("Начнём с маршрута и габаритов")}</h2><p>{t("Отправьте параметры груза и адреса погрузки и выгрузки. Фотографии и документы можно добавить к подготовленному письму.")}</p><a href="tel:88003338896">{icon("phone")}8 800 333 88 96</a><small>{t("Бесплатная горячая линия по России")}</small></div>{form}</div>')
    result += f'<section class="info-section transport-request-section" id="transport-request"><div class="wrap">{request}</div></section>'
    return result+'</div>'
