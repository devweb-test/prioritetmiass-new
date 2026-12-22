"""The same source-aware vehicle cards are used on the home page and in the catalog."""
import json
import re


class ModelCards:
    def __init__(self, c):
        self.c = c
        self.e, self.t, self.img = c['ESC'], c['t'], c['img']
        self.icon, self.btn, self.local = c['icon'], c['btn'], c['local']
        self.p = c['PAGE']
        self.data = json.loads((c['ROOT'] / 'data/product-content.json').read_text())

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
                + f'<p class="sales-price">{self.e(price)}</p><div class="sales-model-actions">{self.btn("Получить предложение",cls="small",context=pr["name"],model=pr["name"])}'
                f'<a class="sales-model-open" href="{self.e(self.local(pr["path"]))}" aria-label="{self.t("Подробнее")}: {self.e(pr["name"])}">{self.icon("arrow-up-right")}</a></div></div></article>')

