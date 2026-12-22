"""Shared, accessible request fields and the callback/proposal dialog."""


def request_fields(c, prefix, comment=False):
    t, icon = c['t'], c['icon']
    fields = [
        ('name', 'Ваше имя', 'text', 'name', 'person', 'Как к вам обращаться', False),
        ('phone', 'Телефон', 'tel', 'tel', 'phone', '+7 900 000-00-00', True),
        ('email', 'Электронная почта', 'email', 'email', 'mail', 'name@company.ru', False),
    ]
    body = '<div class="request-fields">'
    for key, label, kind, auto, symbol, placeholder, required in fields:
        extra = ' data-request-extra' if key == 'email' else ''
        rules = ' required minlength="7" inputmode="tel"' if required else ''
        body += (f'<div class="request-field request-{key}"{extra}>{icon(symbol)}'
                 f'<input id="{prefix}-{key}" name="{key}" type="{kind}" autocomplete="{auto}" '
                 f'placeholder="{t(placeholder)}" maxlength="{35 if required else 150}"{rules}>'
                 f'<label for="{prefix}-{key}">{t(label)}' + (' <span>*</span>' if required else '') + '</label></div>')
    if comment:
        body += (f'<div class="request-field request-message" data-request-extra>{icon("comment")}'
                 f'<textarea id="{prefix}-message" name="message" rows="3" maxlength="3000" '
                 f'placeholder="{t("Техника, комплектация, сроки и другие пожелания")}"></textarea>'
                 f'<label for="{prefix}-message">{t("Задача и пожелания")}</label></div>')
    return body + '</div>'


def request_consent(c, prefix):
    t, e = c['t'], c['ESC']
    return (f'<label class="request-consent" for="{prefix}-consent"><input id="{prefix}-consent" type="checkbox" name="consent" required>'
            f'<span>{t("Соглашаюсь на обработку персональных данных на условиях")} '
            f'<a href="{e(c["local"]("/privacy-policy/"))}" target="_blank" rel="noopener">{t("политики конфиденциальности")}</a>.</span></label>')


def attachment_note(c):
    return (f'<div class="request-attachment" data-request-extra>{c["icon"]("paperclip")}<div>'
            f'<b>{c["t"]("Есть техническое задание?")}</b><p>{c["t"]("Добавьте документ или фотографии к письму в почтовой программе.")}</p></div></div>')


def delivery_note(c):
    return f'<p class="request-mail-note">{c["t"]("Откроется почтовая программа. Отправьте подготовленное письмо, чтобы мы получили заявку.")}</p>'


def inline_request(c, prefix, title, intro, subject, message_label='Задача и пожелания', placeholder='Опишите вашу задачу', extra=''):
    fields = request_fields(c, prefix, True).replace(c['t']('Задача и пожелания'), c['t'](message_label)).replace(c['t']('Техника, комплектация, сроки и другие пожелания'), c['t'](placeholder))
    return (f'<form class="inline-request request-form" data-inline-request data-subject="{c["ESC"](subject)}" aria-labelledby="{prefix}-title">'
            f'<div class="inline-request-heading"><span>{c["icon"]("comment")}</span><div><h3 id="{prefix}-title">{c["t"](title)}</h3><p>{c["t"](intro)}</p></div></div>'
            + fields + extra + f'<button class="btn request-submit" type="submit">{c["t"]("Отправить заявку")}{c["icon"]("arrow-right")}</button>'
            + request_consent(c, prefix) + delivery_note(c) + '<div class="form-status" role="status" hidden></div></form>')


def request_dialog(c):
    t, icon = c['t'], c['icon']
    proposal_title = 'Подготовим расчёт для вашей задачи'
    callback_title = 'Позвоним вам'
    proposal_intro = 'Оставьте контакты и опишите задачу. Специалист уточнит исполнение, стоимость и сроки поставки.'
    callback_intro = 'Оставьте номер — специалист перезвонит в рабочее время.'
    attrs = {
        'title-proposal': proposal_title, 'title-callback': callback_title,
        'intro-proposal': proposal_intro, 'intro-callback': callback_intro,
        'phone-error': 'Укажите телефон: от 7 до 15 цифр.',
        'prepared': 'Письмо с заявкой подготовлено. Отправьте его из вашей почтовой программы.',
        'retry': 'Открыть письмо ещё раз',
        'model-label': 'Техника в запросе', 'topic-label': 'Тема обращения',
    }
    data = ' '.join(f'data-{key}="{t(value)}"' for key, value in attrs.items())
    return f'''<dialog class="modal request-dialog" id="quote-dialog" aria-labelledby="quote-title" data-mode="proposal" {data}>
<div class="request-close-row"><button class="modal-close" type="button" data-close aria-label="{t('Закрыть')}">{icon('close')}</button></div><div class="request-layout"><aside class="request-aside"><div class="request-brand">{t('Завод пожарной техники «Приоритет»')}</div><h2 id="quote-title">{t(proposal_title)}</h2><p class="request-aside-intro" id="quote-intro">{t(proposal_intro)}</p><div class="quote-context-wrap" id="quote-context-wrap"><span id="quote-context-label">{t('Тема обращения')}</span><p class="quote-context" id="quote-context">{t('Общий запрос')}</p></div><div class="request-call"><span>{t('Можно позвонить напрямую')}</span><a href="tel:88003338896">8 800 333 88 96</a><small>{t('Бесплатно по России')}<br>{t('Пн–Пт: 08:15–17:30')}</small></div></aside>
<div class="request-panel"><form class="quote-form request-form">{request_fields(c,'quote',True)}{attachment_note(c)}<button class="btn request-submit" type="submit">{t('Отправить заявку')}{icon('arrow-right')}</button>{request_consent(c,'quote')}{delivery_note(c)}<div class="form-status" role="status" hidden></div></form></div></div></dialog>'''
