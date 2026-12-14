#!/usr/bin/env python3
"""Builds the static Ship Your Cart Thailand site into ./public.

Same design and structure as shipyourcart.com.my (styles in assets/site.css are
copied from it). Pages live in src/pages/<slug>.<lang>.html (body only); the
shared header, call-to-action band and footer are in src/partials/; titles and
descriptions in src/pages.json. Text in {{double braces}} is filled from the
settings below.

    python3 build.py            -> public/          (for the live domain)
    python3 build.py --preview  -> public-preview/  (relative links, for a private preview)
"""
import json, os, re, shutil, sys, html
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
PREVIEW = '--preview' in sys.argv
OUT = os.path.join(ROOT, 'public-preview' if PREVIEW else 'public')

# ---- settings: fill these in before launch -------------------------------------------
SITE = 'https://shipyourcart.co.th'
MALAYSIA = 'https://shipyourcart.com.my'
WA_NUMBER = '66656019803'          # Thai WhatsApp, digits only with country code, e.g. 66812345678
WA_DISPLAY = '+66 65 601 9803'          # as shown on the page, e.g. +66 81 234 5678
EMAIL = ''                # e.g. info@shipyourcart.co.th
SERVICE_FEE = 660         # THB per shipment (confirmed by owner, 14 Dec 2026)
PURCHASE_FEE = 10         # % of goods value for Buy for Me (same as Malaysia; owner to confirm)
COMPANY = 'Al Harazi Group Co., Ltd.'
COMPANY_REG = '0605568002147'
# ---------------------------------------------------------------------------------------

LANGS = [('en', '', 'en', 'ltr', 'EN'), ('ar', '/ar', 'ar', 'rtl', 'عربي'), ('th', '/th', 'th', 'ltr', 'ไทย')]
PAGES = ['home', 'shipping', 'shop-and-ship', 'buy-for-me', 'sourcing', 'how-it-works', 'pricing',
         'about', 'faq', 'contact', 'prohibited-items']
META = json.load(open(os.path.join(SRC, 'pages.json'), encoding='utf-8'))

def _ver():
    import hashlib
    h = hashlib.sha1()
    for f in sorted(os.listdir(os.path.join(ROOT, 'assets'))):
        fp = os.path.join(ROOT, 'assets', f)
        if os.path.isfile(fp):
            h.update(open(fp, 'rb').read())
    return h.hexdigest()[:10]
VER = _ver()

def read(*p):
    return open(os.path.join(SRC, *p), encoding='utf-8').read()

def path_of(slug, prefix):
    return (prefix + '/') if slug == 'home' else '%s/%s/' % (prefix, slug)

WA_TEXT = {'en': 'Hi Ship Your Cart Thailand', 'ar': 'مرحبا Ship Your Cart تايلاند', 'th': 'สวัสดี Ship Your Cart Thailand'}
PENDING = {'en': 'To be added', 'ar': 'سيُضاف قريبًا', 'th': 'รอเพิ่ม'}

def wa_link(lang):
    from urllib.parse import quote
    return 'https://wa.me/%s?text=%s' % (WA_NUMBER, quote(WA_TEXT[lang])) if WA_NUMBER else '{{P}}/contact/'

def head(slug, lang, prefix, hl, d):
    m = META.get(slug, {}).get(lang) or META.get(slug, {}).get('en') or {}
    title = m.get('title') or 'Ship Your Cart Thailand'
    desc = m.get('description') or ''
    url = SITE + path_of(slug, prefix)
    alts = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">' % (h, SITE, path_of(slug, p)) for _, p, h, _, _ in LANGS)
    alts += '<link rel="alternate" hreflang="x-default" href="%s%s">' % (SITE, path_of(slug, ''))
    robots = ('<meta name="robots" content="noindex">\n<meta name="claude:search" content="Private preview of a three-language website (English, Arabic, Thai) for a parcel forwarding and Buy for Me service shipping from Thailand to the Gulf and the world. Purple and orange design with service cards, steps, a shipping price calculator and price tables. Also called a package forwarder or shop and ship site.">\n') if PREVIEW else ''
    return f'''<!doctype html>
<html lang="{hl}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{robots}<link rel="canonical" href="{url}">{alts}
<meta property="og:type" content="website"><meta property="og:site_name" content="Ship Your Cart Thailand">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/img/og-th.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#7a4fd0"><meta name="color-scheme" content="only light">
<link rel="icon" type="image/png" sizes="512x512" href="{{{{A}}}}/img/icon-512.png">
<link rel="apple-touch-icon" href="{{{{A}}}}/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&family=Tajawal:wght@400;500;700;800&family=Kanit:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{{{{A}}}}/site.css?v={VER}"><link rel="stylesheet" href="{{{{A}}}}/th.css?v={VER}">
</head>
<body class="pg-{slug}">
'''

def lang_switch(slug, lang):
    return '<nav class="syc-lang" aria-label="Language">' + ''.join(
        '<a href="%s" hreflang="%s"%s>%s</a>' % ('{{R}}' + path_of(slug, p), h, ' class="on"' if l == lang else '', lab)
        for l, p, h, _, lab in LANGS) + '</nav>'

def wa_float(lang):
    if not WA_NUMBER:
        return ''
    return ('<a class="syc-wa" href="%s" target="_blank" rel="noopener" aria-label="WhatsApp">'
            '<svg width="30" height="30" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2.1 1-2.4c.3-.3.6-.3.8-.3h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l2 1c.3.1.5.2.5.3.1.2.1.7-.1 1.3z"/></svg></a>') % wa_link(lang)

def fill(body, lang, prefix):
    body = body.replace('{{nav}}', read('partials', 'nav.%s.html' % lang).replace('<header class="syc-hdr">', '<header class="syc-hdr" id="top">', 1))
    body = body.replace('{{cta}}', read('partials', 'cta.%s.html' % lang))
    body = body.replace('{{footer}}', read('partials', 'footer.%s.html' % lang))
    body = body.replace('{{calc}}', '<div id="syc-calc" class="cl"></div>')
    body = body.replace('{{wa}}', wa_link(lang))
    body = body.replace('{{wa_display}}', WA_DISPLAY or '<span class="th-tbd">%s</span>' % PENDING[lang])
    body = body.replace('{{email}}', EMAIL or '<span class="th-tbd">%s</span>' % PENDING[lang])
    body = body.replace('{{mailto}}', ('mailto:' + EMAIL) if EMAIL else '{{P}}/contact/')
    body = body.replace('{{fee}}', '{:,}'.format(SERVICE_FEE))
    body = body.replace('{{pfee}}', str(PURCHASE_FEE))
    body = body.replace('{{my}}', MALAYSIA + {'en': '/', 'ar': '/ar/', 'th': '/'}[lang])
    body = body.replace('{{company}}', COMPANY).replace('{{reg}}', COMPANY_REG)
    body = body.replace('{{year}}', str(date.today().year))
    return body

def relink(page, out):
    """Absolute site paths -> {{P}} placeholders resolved per build mode."""
    page = re.sub(r'(href|src)="/(?!/)', r'\1="{{R}}/', page)
    if PREVIEW:
        depth = os.path.relpath(OUT, os.path.dirname(out)).replace(os.sep, '/')
        root = depth if depth != '.' else '.'
        page = re.sub(r'\{\{R\}\}(/[^"#?]*)', lambda m: root + (m.group(1) + ('index.html' if m.group(1).endswith('/') else '')), page)
        page = page.replace('{{A}}', root + '/assets')
    else:
        page = page.replace('{{R}}', '').replace('{{A}}', '/assets')
    return page

def build_page(slug, lang, prefix, hl, d):
    body = fill(read('pages', '%s.%s.html' % (slug, lang)), lang, prefix).replace('{{P}}', '{{R}}' + prefix)
    page = head(slug, lang, prefix, hl, d) + body + wa_float(lang).replace('{{P}}', '{{R}}' + prefix) + lang_switch(slug, lang)
    page += '\n<script>window.SYC={lang:"%s",wa:"%s",fee:%d,prefix:"%s"};</script>' % (lang, WA_NUMBER, SERVICE_FEE, prefix)
    page += '\n<script src="{{A}}/site.js?v=%s" defer></script>' % VER
    if 'id="syc-calc"' in body:
        page += '\n<script src="{{A}}/rates.js?v=%s" defer></script>\n<script src="{{A}}/calc-th.js?v=%s" defer></script>' % (VER, VER)
    page += '\n</body>\n</html>\n'
    out = os.path.join(OUT, path_of(slug, prefix).lstrip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(relink(page, out))

def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    for slug in PAGES:
        for lang, prefix, hl, d, _ in LANGS:
            build_page(slug, lang, prefix, hl, d)
    n = relink(read('404.html'), os.path.join(OUT, '404.html'))
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(n)
    urls = ['<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (SITE, path_of(s, p), date.today().isoformat())
            for s in PAGES for _, p, _, _, _ in LANGS]
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\n%s\nSitemap: %s/sitemap.xml\n' % ('Disallow: /' if PREVIEW else 'Allow: /', SITE))
    missing = [k for k, v in (('WA_NUMBER', WA_NUMBER), ('EMAIL', EMAIL)) if not v]
    print('built', len(PAGES) * len(LANGS), 'pages into', os.path.basename(OUT) + '/', ('| still empty: ' + ', '.join(missing)) if missing else '')

if __name__ == '__main__':
    main()
