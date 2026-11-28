"""Generates the five HTML pages (shared nav / menu / footer / contact form live here).
Usage:  python tools/build.py          (bundle + pages)
        python tools/build_pages.py .  [--dev]
Every visible string carries data-i18n="key"; Arabic text lives in assets/js/i18n.js.
"""
import sys, os, re
import hashlib

PAGE_FILES = {'home': '', 'work': 'work.html', 'about': 'about.html', 'contact': 'contact.html', 'project': 'project.html'}
_args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = _args[0] if _args else '.'
DEV = '--dev' in sys.argv   # --dev: point pages at the readable sources instead of assets/dist

import json
from urllib.parse import quote

# site address and WhatsApp number come from assets/js/config.js (the single place to change them)
_cfg = open(os.path.join(OUT, 'assets', 'js', 'config.js'), encoding='utf-8').read()
SITE_URL = re.search(r"siteUrl:\s*'([^']+)'", _cfg).group(1)
WHATSAPP = re.search(r"whatsapp:\s*'(\d+)'", _cfg).group(1)


def ver(path):
    try:
        return hashlib.md5(open(os.path.join(OUT, path), 'rb').read()).hexdigest()[:8]
    except OSError:
        return '0'


ARROW = ('<svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">'
         '<path d="M2.5 11.5l9-9M3.5 2.5h8v8" stroke="currentColor" stroke-width="1.5"/></svg>')

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='14' fill='%231c1d20'/%3E"
           "%3Ctext x='32' y='45' font-size='36' text-anchor='middle' fill='white' "
           "font-family='Arial' font-weight='700'%3EM%3C/text%3E%3C/svg%3E")

HERO_PRELOAD = ('<link rel="preload" as="image" href="assets/img/profile-cutout-640.webp" '
                'imagesrcset="assets/img/profile-cutout-640.webp 640w, assets/img/profile-cutout.webp 1024w" '
                'imagesizes="(max-width:1000px) 80vw, 40vw" fetchpriority="high">\n')

# href, English label, page key, i18n key
LINKS = [('index.html', 'Home', 'home', 'nav.home'), ('work.html', 'Work', 'work', 'nav.work'),
         ('about.html', 'About', 'about', 'nav.about'), ('contact.html', 'Contact', 'contact', 'nav.contact')]

LOADER_WORDS = ['Hello', 'مرحبا']


def magnetic_link(href, text, key, active=False, s=20, st=10):
    return ('<li class="btn btn-link%s"><a href="%s" class="btn-click magnetic" data-strength="%d" '
            'data-strength-text="%d"><span class="btn-text"><span class="btn-text-inner" data-i18n="%s">%s</span></span></a></li>'
            % (' active' if active else '', href, s, st, key, text))


def nav_bar(page):
    links = ''.join(magnetic_link(h, t, k, active=(p == page)) for h, t, p, k in LINKS[1:])
    return ('<div class="nav-bar">'
            '<div class="credits-top"><div class="btn btn-credit"><a href="index.html" class="btn-click magnetic nav-logo" '
            'data-strength="20" data-strength-text="10"><i class="mark" aria-hidden="true">M</i><span class="btn-text">'
            '<span class="btn-text-inner" data-i18n="name">Mohammad Muslim</span></span></a></div></div>'
            '<ul class="links-wrap">' + links +
            '<li class="btn btn-link btn-lang"><button type="button" class="btn-click magnetic" data-lang-toggle data-strength="20" data-strength-text="10">'
            '<span class="btn-text"><span class="btn-text-inner">&#1575;&#1604;&#1593;&#1585;&#1576;&#1610;&#1577;</span></span></button></li>'
            '<li class="btn btn-cta"><a href="contact.html" class="btn-click magnetic" data-strength="30" data-strength-text="15">'
            '<span class="btn-text"><span class="btn-text-inner change" data-i18n="nav.talk">Let&rsquo;s talk</span></span></a></li></ul></div>')


def menu(page):
    links = ''.join(magnetic_link(h, t, k, active=(p == page), s=24, st=12) for h, t, p, k in LINKS)
    return ('<div class="btn btn-hamburger"><button type="button" class="btn-click magnetic" data-strength="50" data-strength-text="25" '
            'aria-label="Menu" aria-expanded="false" aria-controls="menu"><span class="btn-fill"></span>'
            '<span class="btn-text"><span class="btn-bars"></span><span class="btn-text-inner" data-i18n="nav.menu">Menu</span></span></button></div>\n'
            '<div class="fixed-nav-back"></div>\n'
            '<aside class="fixed-nav theme-dark" id="menu" aria-label="Main menu"><div class="fixed-nav-inner">'
            '<div><h5 data-i18n="menu.navigation">Navigation</h5><div class="stripe"></div><ul class="links-wrap">' + links + '</ul></div>'
            '<div class="menu-foot"><div><h5 data-i18n="nav.contact">Contact</h5><a href="#" data-bind="email" class="menu-mail">email</a></div><div class="socials"><h5 data-i18n="menu.socials">Socials</h5><ul data-socials></ul></div>'
            '<div class="lang-row"><h5 data-i18n="menu.language">Language</h5><button type="button" class="lang-btn" data-lang-toggle>&#1575;&#1604;&#1593;&#1585;&#1576;&#1610;&#1577;</button></div></div>'
            '</div></aside>')


def pill(inner_attrs, key, text):
    return ('<div class="btn btn-normal"><a href="#" %s class="btn-click magnetic" data-strength="25" data-strength-text="15">'
            '<span class="btn-fill"></span><span class="btn-text"><span class="btn-text-inner change"%s>%s</span></span></a></div>'
            % (inner_attrs, (' data-i18n="%s"' % key) if key else '', text))


def link_button(href, key, text, extra=''):
    return ('<div class="btn btn-normal"><a href="%s" class="btn-click magnetic" data-strength="25" data-strength-text="15">'
            '<span class="btn-fill"></span><span class="btn-text"><span class="btn-text-inner change" data-i18n="%s">%s</span></span></a>%s</div>'
            % (href, key, text, extra))


def footer():
    return ('''<div class="footer-rounded-div" aria-hidden="true"><div class="rd"></div></div>
<div class="footer-wrap theme-dark">
  <footer class="footer"><div class="footer-inner">
    <div class="container medium">
      <div class="eyebrow"><i class="live"></i><span data-i18n="eyebrow.footer">Based in the UAE</span></div>
      <h2><span><span data-i18n="footer.lets">Got a project?</span></span><span data-i18n="footer.together">Let&rsquo;s talk.</span></h2>
      <div class="stripe-row">
        <div class="stripe animate"></div>
        <div class="btn btn-round"><a href="contact.html" class="btn-click magnetic" data-strength="100" data-strength-text="50"><span class="btn-fill"></span><span class="btn-text"><span class="btn-text-inner" data-i18n="footer.touch">Start now</span></span></a></div>
      </div>
      <div class="contact-links">
        ''' + pill('data-bind="email"', '', 'email') + '''
        ''' + pill('data-bind="phone"', '', 'phone') + '''
        ''' + pill('data-bind="whatsapp"', 'footer.whatsapp', 'WhatsApp') + '''
      </div>
    </div>
    <div class="container">
      <div class="bottom-footer">
        <div class="meta">
          <div><h5 data-i18n="footer.based">Based in</h5><p data-i18n="footer.uae">United Arab Emirates</p></div>
          <div><h5 data-i18n="footer.time">Local time</h5><p data-time>--:-- --</p></div>
        </div>
        <div class="socials"><h5 data-i18n="footer.socials">Socials</h5><ul data-socials></ul></div>
      </div>
      <div class="credit-line"><p>&copy; <span data-year>2026</span> <span data-i18n="footer.rights">Mohammad Muslim. All rights reserved.</span></p>
        <ul><li><a href="work.html" data-i18n="nav.work">Work</a></li><li><a href="about.html" data-i18n="nav.about">About</a></li><li><a href="contact.html" data-i18n="nav.contact">Contact</a></li></ul></div>
    </div>
  </div></footer>
</div>''')


CHIPS = [('Online store', 'chip.store'), ('Business website', 'chip.site'), ('Platform migration', 'chip.migrate'),
         ('Brand identity', 'chip.brand'), ('UI / UX design', 'chip.uiux'), ('AI automation', 'chip.ai'), ('Something else', 'chip.other')]


WA_FORM_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 00-7.700 13.600L3 21l4.500-1.200A9 9 0 1012 3z"/><path d="M8.700 8.200c.3 3.3 3 6.200 6.600 7.100l1.300-1.500-2.200-1-1 1c-1.4-.6-2.4-1.7-3-3l1-1-1-2.200z"/></svg>'


def contact_form():
    """The enquiry form (home and contact page). Delivery is configured in assets/js/config.js (form.accessKey)."""
    chips = ''.join('<label class="chip"><input type="checkbox" name="services" value="%s"><span data-i18n="%s">%s</span></label>' % (c, k, c)
                    for c, k in CHIPS)
    return ('''<form id="contactForm" novalidate>
    <div class="field"><span class="n">01</span><label for="f-name" data-i18n="contact.q1">Your name</label><input id="f-name" name="name" type="text" autocomplete="name" required placeholder="Full name *" data-i18n-placeholder="contact.ph1"></div>
    <div class="field"><span class="n">02</span><label for="f-email" data-i18n="contact.q2">Email address</label><input id="f-email" name="email" type="email" autocomplete="email" placeholder="you@company.com" data-i18n-placeholder="contact.ph2"></div>
    <div class="field"><span class="n">03</span><label for="f-org" data-i18n="contact.q3">Company (optional)</label><input id="f-org" name="org" type="text" autocomplete="organization" placeholder="Company name" data-i18n-placeholder="contact.ph3"></div>
    <div class="field"><span class="n">04</span><span class="label" data-i18n="contact.q4">What do you need?</span><div class="chips">''' + chips + '''</div></div>
    <div class="field"><span class="n">05</span><label for="f-msg" data-i18n="contact.q5">About the project</label><textarea id="f-msg" name="message" rows="4" required placeholder="What are you planning, and when do you need it? *" data-i18n-placeholder="contact.ph5"></textarea></div>
    <input type="checkbox" name="botcheck" class="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="form-foot">
      <button type="submit" class="send-btn wa" id="sendWa" data-via="whatsapp">''' + WA_FORM_ICON + '''<span data-i18n="form.sendWa">Send on WhatsApp</span></button>
      <button type="submit" class="send-btn alt" id="sendBtn" data-via="email"><span data-i18n="form.sendEmail">Send by email</span></button>
    </div>
    <p class="form-note" id="formNote"></p>
    <p class="form-status" id="formStatus" role="status" aria-live="polite"></p>
  </form>''')


def contact_panel(on_home):
    """Gradient panel: direct contact details on one side, the form on a white card on the other."""
    head = ('<div class="eyebrow"><span data-i18n="eyebrow.contact">Contact</span></div><h2 data-i18n="form.h">Tell me about your project</h2><p data-i18n="form.sub">A few lines are enough to start.</p>'
            if on_home else '<h2 data-i18n="form.direct">Reach me directly</h2>')
    return ('''<section class="panel panel-contact" id="contact"><div class="container"><div class="contact-split">
    <div class="contact-intro">''' + head + '''
      <ul class="reach">
        <li><span data-i18n="reach.email">Email</span><a href="#" data-bind="email">email</a></li>
        <li><span data-i18n="reach.phone">Phone</span><a href="#" data-bind="phone">phone</a></li>
        <li><span data-i18n="footer.based">Based in</span><b data-i18n="footer.uae">United Arab Emirates</b></li>
        <li><span data-i18n="footer.time">Local time</span><b data-time>--:-- --</b></li>
      </ul>
      <a href="#" data-bind="whatsapp" class="wa-btn" data-i18n="contact.wa">Chat on WhatsApp</a>
      <ul class="reach-social" data-socials></ul>
    </div>
    <div class="contact-card">''' + contact_form() + '''</div>
  </div></div></section>''')


if DEV:
    HEAD_ASSETS = '<link rel="stylesheet" href="assets/css/fonts.css">\n<link rel="stylesheet" href="assets/css/style.css">'
    SCRIPTS = ''.join('<script src="assets/%s" defer></script>\n' % f for f in (
        'vendor/gsap.min.js', 'vendor/ScrollTrigger.min.js', 'vendor/lenis.min.js',
        'js/config.js', 'js/i18n.js', 'js/data.js', 'js/cases.js', 'js/testimonials.js', 'js/main.js'))
else:
    HEAD_ASSETS = '<link rel="stylesheet" href="assets/dist/style.min.css?v=%s">' % ver('assets/dist/style.min.css')
    SCRIPTS = ('<script src="assets/dist/vendor.min.js?v=%s" defer></script>\n'
               '<script src="assets/dist/app.min.js?v=%s" defer></script>\n' % (ver('assets/dist/vendor.min.js'), ver('assets/dist/app.min.js')))


def shell(page, title, desc, body_main, extra_head='', loader=False):
    loader_html = ''
    if loader:
        words = ''.join('<h2>%s<i class="dot"></i></h2>' % w for w in LOADER_WORDS)
        loader_html = '<div class="loader" aria-hidden="true"><div class="loader-words">%s</div></div>\n' % words
    cursor = '<div class="cursor-view" aria-hidden="true">View</div>\n'
    boot = ("<script>(function(d){var h=d.documentElement;h.classList.add('js');"
            "try{if(localStorage.getItem('lang')==='ar'){h.lang='ar';h.dir='rtl'}}catch(e){}"
            "try{if(sessionStorage.getItem('pt')==='1'){h.classList.add('pt-in')}"
            "else if('%s'==='home'&&!sessionStorage.getItem('seen')){h.classList.add('show-loader')}}catch(e){}"
            "setTimeout(function(){h.classList.remove('pt-in','show-loader')},5000);"
            "if(location.protocol==='file:'){var l=d.createElement('link');l.rel='stylesheet';"
            "l.href='https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300..600&family=Plus+Jakarta+Sans:wght@500..800&family=Instrument+Serif:ital@1&family=Noto+Sans+Arabic:wght@400..600&family=Noto+Sans+Devanagari:wght@400..500&display=swap';d.head.appendChild(l)}"
            "else{var p=d.createElement('link');p.rel='preload';p.as='font';p.type='font/woff2';p.crossOrigin='anonymous';p.href='assets/fonts/inter-tight-latin.woff2';d.head.appendChild(p);var q=p.cloneNode();q.href='assets/fonts/plus-jakarta-latin.woff2';d.head.appendChild(q)}"
            "})(document)</script>" % page)
    return '''<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(page_url)s">
<meta property="og:site_name" content="Mohammad Muslim">
<meta property="og:image" content="%(site)sassets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="%(page_url)s">
<meta name="theme-color" content="#1c1d20">
<link rel="icon" href="%(favicon)s">
%(head_assets)s
%(boot)s
%(extra_head)s<noscript><style>.loader,.curtain{display:none!important}.fade-in,.shot{opacity:1!important;transform:none!important}.span-lines .w>span{transform:none!important}.stripe.animate{transform:none!important}</style></noscript>
</head>
<body data-page="%(page)s">
<a class="skip" href="#main" data-i18n="ui.skip">Skip to content</a>
<div class="progress" aria-hidden="true"><i></i></div>
%(loader)s<div class="curtain" aria-hidden="true"><div class="curtain-label"><span id="curtainLabel"></span><i class="dot"></i></div></div>
<script>try{document.getElementById('curtainLabel').textContent=sessionStorage.getItem('ptLabel')||''}catch(e){}</script>
%(cursor)s%(menu)s
<main id="main">
%(main)s
</main>
<button type="button" class="to-top" aria-label="Back to top"><svg viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M2.5 11.5l9-9M3.5 2.5h8v8" stroke="currentColor" stroke-width="1.5"/></svg></button>
%(scripts)s
</body>
</html>
''' % dict(title=title, desc=desc, favicon=FAVICON, head_assets=HEAD_ASSETS, scripts=SCRIPTS, site=SITE_URL,
           page_url=SITE_URL + PAGE_FILES[page], boot=boot, extra_head=extra_head, page=page,
           loader=loader_html, cursor=cursor, menu=menu(page), main=body_main)


# ---- platform logos (inline SVG, paths from assets/img/platforms/*.svg) -------------------
def _logo(name):
    svg = open(os.path.join(OUT, 'assets', 'img', 'platforms', name + '.svg'), encoding='utf-8').read()
    return '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">' + ''.join(re.findall(r'<path[^>]*/>', svg)) + '</svg>'


PLATFORM_DEFS = [
    ('shopify', 'Shopify', '#95BF47', 'plat.shopify', 'Themes, apps and high-converting stores'),
    ('wordpress', 'WordPress', '#21759B', 'plat.wp', 'Custom sites, Elementor and WooCommerce'),
    ('react', 'React / Node', '#149ECA', 'plat.react', 'MERN apps and API-driven platforms'),
    ('magento', 'Magento', '#F26322', 'plat.magento', 'Legacy builds and clean migrations out'),
]
PLATFORMS_HTML = ''.join(
    '<div class="platform fade-in" style="--brand:%s">%s<h4>%s</h4><p data-i18n="%s">%s</p></div>' % (c, _logo(n), t, k, d)
    for n, t, c, k, d in PLATFORM_DEFS)

# ---------------------------------------------------------------- HOME
NAME_ITEMS = ''.join('<span class="name-item"><span data-i18n="name">Mohammad Muslim</span><span class="spacer">&mdash;</span></span>' for _ in range(4))

SERVICES = [
    ('svc.s1t', 'Online stores', 'svc.s1d', 'Shopify, WooCommerce and Magento stores, including migrations that keep your SEO and data intact.'),
    ('svc.s2t', 'Websites and landing pages', 'svc.s2d', 'WordPress and custom websites and landing pages that load fast, read clearly and are easy to update.'),
    ('svc.s3t', 'Brand and UI design', 'svc.s3d', 'Logos and identity, social media posts, company profiles, UI/UX and packaging.'),
    ('svc.s4t', 'AI automations', 'svc.s4d', 'Workflows that connect your website forms to your CRM, email and WhatsApp.'),
]
ICONS = {  # simple line icons drawn for the four process steps
    1: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    2: '<path d="M4 20l1.2-4.6L16 4.6a2 2 0 0 1 2.8 0l.6.6a2 2 0 0 1 0 2.8L8.6 18.8 4 20z"/><path d="M14 6.6L17.4 10"/>',
    3: '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5M13.5 4.5l-3 15"/>',
    4: '<path d="M12 15l-3-3c1.6-4.4 4.800-7.600 10.5-8.5-.9 5.700-4.100 8.9-7.5 11.5z"/><path d="M9 12H5.5L8 8.5h3M12 15v3.5l3.5-2.5v-3M6.5 15.5c-1.5.5-2.500 2-2.800 4.800 2.8-.3 4.3-1.3 4.800-2.800"/>',
}
SERVICES_HTML = ''.join('<article class="svc fade-in"><span class="n">0%d</span><h3 data-i18n="%s">%s</h3><p data-i18n="%s">%s</p></article>'
                        % (i + 1, tk, t, dk, d) for i, (tk, t, dk, d) in enumerate(SERVICES))

PROCESS = [
    ('proc.1t', 'Research', 'proc.1d', 'Understand the brand, audience and goals before a single line of code.'),
    ('proc.2t', 'Design', 'proc.2d', 'Structure UX and visuals that feel premium and convert with clarity.'),
    ('proc.3t', 'Build', 'proc.3d', 'Ship clean, scalable code across CMS, e-commerce or custom stacks.'),
    ('proc.4t', 'Launch', 'proc.4d', 'Test, optimise and go live with confidence, then iterate with data.'),
]
PROCESS_HTML = ''.join(
    '<li class="step" style="--d:%.2fs"><span class="node"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></span>'
    '<div class="step-card"><span class="n">0%d</span><h4 data-i18n="%s">%s</h4><p data-i18n="%s">%s</p></div></li>'
    % (0.25 + i * 0.28, ICONS[i + 1], i + 1, tk, t, dk, d) for i, (tk, t, dk, d) in enumerate(PROCESS))

# ---- tools shown in the "What I work on" slider ------------------------------------------
def _icon_body(name):
    if name == 'uiux':
        return '<path d="M3 3h18v18H3z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 9h18M9 9v12" fill="none" stroke="currentColor" stroke-width="2"/>'
    if name == 'brand':
        return '<path d="M4 22V11a8 8 0 0116 0v11z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3"/>'
    if name == 'ai':
        return '<rect x="6" y="6" width="12" height="12" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="2"/>'
    svg = open(os.path.join(OUT, 'assets', 'img', 'tools', name + '.svg'), encoding='utf-8').read()
    return ''.join(re.findall(r'<path[^>]*/>', svg))


ICON_NAMES = ['ai', 'figma', 'adobephotoshop', 'adobeillustrator', 'uiux', 'brand', 'shopify', 'woocommerce', 'wordpress', 'magento', 'react', 'nodedotjs']
# each logo is written once and referenced everywhere it appears
ICON_SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
               + ''.join('<symbol id="ico-%s" viewBox="0 0 24 24">%s</symbol>' % (n, _icon_body(n)) for n in ICON_NAMES) + '</svg>')


def tool_icon(name):
    if name == 'woocommerce':          # a wide wordmark: crop the empty space above and below
        return '<svg class="wide" viewBox="0 7 24 10" aria-hidden="true"><use href="#ico-woocommerce" width="24" height="24"/></svg>'
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#ico-%s"/></svg>' % name


def tool_row(items, reverse=False):
    one = ''.join('<li style="--b:%s">%s<span%s>%s</span></li>'
                  % (colour, tool_icon(icon), (' data-i18n="%s"' % key) if key else '', label)
                  for icon, label, colour, key in items)
    copy = one.replace('<li ', '<li aria-hidden="true" ')
    return '<div class="tool-marquee%s" dir="ltr"><ul class="tool-track">%s%s%s%s</ul></div>' % (' reverse' if reverse else '', one, copy, copy, copy)


TOOLS_DESIGN = [('figma', 'Figma', '#F24E1E', ''), ('adobephotoshop', 'Photoshop', '#31A8FF', ''), ('adobeillustrator', 'Illustrator', '#FF9A00', ''),
                ('uiux', 'UI / UX design', '#455CE9', 'chip.uiux'), ('brand', 'Brand identity', '#7444DD', 'chip.brand')]
TOOLS_DEV = [('ai', 'AI automation', '#6D4AFF', 'tool.ai'), ('shopify', 'Shopify', '#7AB55C', ''), ('woocommerce', 'WooCommerce', '#96588A', ''), ('wordpress', 'WordPress', '#21759B', ''),
             ('magento', 'Magento', '#EE672F', ''), ('react', 'React', '#149ECA', ''), ('nodedotjs', 'Node.js', '#5FA04E', '')]
TOOLS_HTML = tool_row(TOOLS_DESIGN) + tool_row(TOOLS_DEV, reverse=True)

SERVICE_ICONS = ['<path d="M5 8h14l-1 13H6L5 8z"/><path d="M9 8V6a3 3 0 016 0v2"/>',
                 '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M7 13h6M7 16h4"/>',
                 '<path d="M4 20l1.2-4.6L16 4.6a2 2 0 012.8 0l.6.6a2 2 0 010 2.8L8.600 18.8 4 20z"/><path d="M14 6.6L17.4 10"/>',
                 '<rect x="6" y="6" width="12" height="12" rx="2.5"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>']
MINI_SERVICES_HTML = ''.join(
    '<article class="mini-svc"><span class="ico-box"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></span><div><h3 data-i18n="%s">%s</h3><p data-i18n="%s">%s</p></div></article>'
    % (SERVICE_ICONS[i], tk, t, dk, d) for i, (tk, t, dk, d) in enumerate(SERVICES))


def sec_head(eyebrow_key, eyebrow, title_key, title, text_key='', text='', extra=''):
    """the one header pattern every homepage section uses"""
    side = ''
    if text or extra:
        side = '<div class="sec-side">%s%s</div>' % (('<p data-i18n="%s">%s</p>' % (text_key, text)) if text else '', extra)
    return ('<div class="sec-head"><div><div class="eyebrow"><span data-i18n="%s">%s</span></div><h2 data-i18n="%s">%s</h2></div>%s</div>'
            % (eyebrow_key, eyebrow, title_key, title, side))


# ---- OFFERS: edit prices and wording in tools/offers.json, then run: python tools/build.py
# Card pictures: assets/img/offers/<slug>.webp (page) and <slug>.jpg (WhatsApp link preview).
OFFERS = json.load(open(os.path.join(OUT, 'tools', 'offers.json'), encoding='utf-8'))

WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 00-7.700 13.600L3 21l4.500-1.200A9 9 0 1012 3z"/><path d="M8.700 8.200c.3 3.3 3 6.200 6.600 7.100l1.300-1.500-2.200-1-1 1c-1.4-.6-2.4-1.7-3-3l1-1-1-2.200z"/></svg>'


def price_label(o):
    if o['price'] is None:
        return ''
    return ('From ' if o['isFrom'] else '') + 'AED %d' % o['price']


def wa_link(o):
    # the offer page address makes WhatsApp show the card picture next to the message
    url = SITE_URL + 'offers/%s.html' % o['slug']
    if o['kind'] == 'offer':
        lines = ['Hi Mohammad, I would like to order this offer:', '*%s*' % o['title'], 'Price: %s' % price_label(o), url, '']
    else:
        lines = [o['intro'], url, '']
    return 'https://wa.me/%s?text=%s' % (WHATSAPP, quote('\n'.join(lines + o['ask'])))


def offer_card(o):
    quote_card = o['kind'] == 'quote'
    link = 'href="%s" target="_blank" rel="noopener"' % wa_link(o).replace('&', '&amp;')
    if quote_card:
        price = '<span class="offer-cat" data-i18n="offer.quote">Custom quote</span>'
    else:
        price = ('<p class="offer-amount"><small data-i18n="%s">%s</small> <b dir="ltr">AED %d</b></p>'
                 % ('offer.from' if o['isFrom'] else 'offer.only', 'From' if o['isFrom'] else 'Only', o['price']))
    includes = ''
    if o.get('includes'):
        ar = o.get('includesAr') or []
        includes = '<ul class="offer-includes">%s</ul>' % ''.join(
            '<li data-ar="%s">%s</li>' % (ar[i] if i < len(ar) else '', text) for i, text in enumerate(o['includes']))
    return ('<article class="offer-card%s">'
            '<a class="offer-img" %s tabindex="-1" aria-hidden="true"><img src="assets/img/offers/%s.webp" alt="" width="960" height="520" loading="lazy" decoding="async"></a>'
            '<div class="offer-body"><h3 data-i18n="%s">%s</h3>%s<p class="offer-desc" data-i18n="%s.d">%s</p>%s'
            '<a class="offer-btn" %s>%s<span data-i18n="%s">%s</span></a></div></article>'
            % (' is-quote ' + o['style'] if quote_card else '', link, o['slug'], o['key'], o['title'], price, o['key'], o['desc'], includes,
               link, WA_ICON, o.get('buttonKey', 'offer.cta'), o.get('button', 'Order on WhatsApp')))


OFFERS_HTML = ''.join(offer_card(o) for o in OFFERS)

OFFERS_SECTION = '''<section class="panel panel-offers" id="offers">
  <div class="container">''' + sec_head('eb.offers', 'Offers', 'offers.h', 'Offers for your business', 'offers.p', 'Clear prices in AED, or tell me about something custom. Enquiries go straight to my WhatsApp.') + '''
    <p class="swipe-hint" data-i18n="offers.swipe">Swipe to see all offers</p>
    <div class="offer-grid" id="offerGrid">''' + OFFERS_HTML + '''</div>
  </div>
  <div class="container"><p class="offer-note" data-i18n="offers.note">Prices are in AED. Scope, revisions and delivery time are agreed before work starts.</p></div>
</section>

'''


def offer_page(o):
    # small page per offer: its og:image is what WhatsApp shows next to the enquiry
    url = SITE_URL + 'offers/%s.html' % o['slug']
    img = SITE_URL + 'assets/img/offers/%s.jpg' % o['slug']
    title = o['title'] + (' — %s%s' % ('' if o['isFrom'] else 'Only ', price_label(o)) if price_label(o) else '')
    return '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s | Mohammad Muslim</title><meta name="description" content="%(desc)s"><link rel="icon" href="%(icon)s">
<meta property="og:title" content="%(title)s"><meta property="og:description" content="%(desc)s"><meta property="og:type" content="website">
<meta property="og:url" content="%(url)s"><meta property="og:image" content="%(img)s"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="800">
<meta name="twitter:card" content="summary_large_image">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#101117;color:#fff;font-family:system-ui,'Segoe UI',Arial,sans-serif;padding:24px;box-sizing:border-box}
main{width:min(760px,100%%);text-align:center}img{width:100%%;height:auto;border-radius:22px;display:block}h1{font-size:1.7rem;margin:1.2em 0 .3em}p{color:#c5c8d0;margin:0 0 1.4em}
a.b{display:inline-block;background:#25d366;color:#04341a;font-weight:600;text-decoration:none;padding:1em 2em;border-radius:99px}a.l{display:inline-block;margin-top:1em;padding:.8em 1em;color:#9aa9ff}</style></head>
<body><main><img src="../assets/img/offers/%(slug)s.jpg" alt="%(title)s" width="1200" height="800">
<h1>%(title)s</h1><p>%(desc)s</p>%(scope)s<a class="b" href="%(wa)s">%(button)s</a><a class="l" href="../index.html#offers">See all offers</a></main></body></html>
''' % dict(icon=FAVICON, title=title, desc=o['desc'], url=url, img=img, slug=o['slug'], wa=wa_link(o).replace('&', '&amp;'), button=o.get('button', 'Order on WhatsApp'), scope=('<p>%s</p>' % ' &middot; '.join(o['includes'])) if o.get('includes') else '')


# order: message + CTAs, best work, services, process, short intro, contact.
# (A testimonials block belongs between process and intro once there are real client quotes.)
HERO_BADGES = ''.join('<span class="hero-badge b%d" style="--b:%s">%s</span>' % (i + 1, col, tool_icon(n))
                      for i, (n, col) in enumerate([('shopify', '#7AB55C'), ('figma', '#F24E1E'), ('wordpress', '#21759B'), ('magento', '#EE672F')]))

home_main = ICON_SPRITE + '''<header class="home-header">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="hero-visual">
    <div class="hero-arch" aria-hidden="true"></div>
    <div class="personal-image"><img src="assets/img/profile-cutout.webp" srcset="assets/img/profile-cutout-640.webp 640w, assets/img/profile-cutout.webp 1024w" sizes="(max-width:1000px) 80vw, 40vw" alt="Portrait of Mohammad Muslim" width="1024" height="1536" fetchpriority="high" decoding="async"></div>
    <div class="hero-badges" aria-hidden="true">''' + HERO_BADGES + '''</div>
  </div>
  ''' + nav_bar('home') + '''
  <div class="hero-copy">
    <div class="eyebrow"><i class="live"></i><span data-i18n="eyebrow.available">Available for new projects</span></div>
    <h1 data-i18n="hero.h1" data-i18n-html>Websites, <em>online stores</em> and <em>brand design</em> for your business</h1>
    <p data-i18n="hero.sub">From first design to live site, you work directly with me. Based in the UAE.</p>
    <div class="hero-ctas"><a class="hero-btn primary" href="#contact" data-i18n="hero.cta2">Discuss a project</a><a class="hero-btn light" href="#work" data-i18n="hero.cta1">View my work</a><a class="hero-offer" href="#offers"><span data-i18n="hero.offers">Offers from AED ''' + str(min(o['price'] for o in OFFERS if o['price'])) + '''</span> &#8595;</a></div>
    <ul class="hero-proof">
      <li><b>8+</b><span data-i18n="about.stat1">Years of experience</span></li>
      <li><b>150+</b><span data-i18n="about.stat2">Client websites delivered</span></li>
      <li><b>8</b><span data-i18n="about.stat3">Platform migrations</span></li>
    </ul>
  </div>
  <div class="big-name" aria-hidden="true"><div class="name-wrap"><span class="name-track">''' + NAME_ITEMS + '''</span></div></div>
  <div class="hero-curve" aria-hidden="true"></div>
</header>

<section class="panel panel-services panel-work-on" id="services">
  <div class="container">''' + sec_head('eb.services', 'Services', 'svc.h', 'What I work on', 'svc.p', 'Design tools, store platforms and the code behind them.') + '''</div>
  <div class="tool-slider">''' + TOOLS_HTML + '''</div>
  <div class="container"><div class="mini-grid">''' + MINI_SERVICES_HTML + '''</div></div>
</section>

''' + OFFERS_SECTION + '''<section class="section home-feature" id="work">
  <div class="container">
    ''' + sec_head('eb.work', 'Portfolio', 'home.work.h', 'Selected work', 'home.work.p', 'Live client stores and websites, plus design projects.',
      '<div class="work-controls"><div class="seg" role="group"><button type="button" class="active" data-tab="development" aria-pressed="true" data-i18n="tab.web">Websites</button><button type="button" data-tab="design" aria-pressed="false" data-i18n="filter.design">Design</button></div>'
      '<div class="arrows" dir="ltr"><button type="button" data-work-slide="-1" aria-label="Previous project">&#8592;</button><button type="button" data-work-slide="1" aria-label="Next project">&#8594;</button></div></div>') + '''
    <div class="work-slider" id="workSlider"></div>
    <div class="sec-more">''' + link_button('work.html', 'home.work.all', 'See all work', '') + '''</div>
  </div>
</section>

<section class="panel panel-process" id="process">
  <div class="container">
    ''' + sec_head('eb.process', 'Process', 'proc.h', 'How a project runs', 'proc.p', 'Four clear steps, from first idea to launch.') + '''
    <ol class="timeline">''' + PROCESS_HTML + '''</ol>
  </div>
</section>

<section class="section home-reviews" id="reviews" hidden>
  <div class="container">
    ''' + sec_head('eb.reviews', 'Testimonials', 'reviews.h', 'What clients say') + '''
    <div class="review-slider" id="reviewSlider"></div>
  </div>
</section>

<section class="panel panel-about">
  <div class="container"><div class="me-grid">
    <div class="me-visual">
      <div class="me-back" aria-hidden="true"></div>
      <div class="me-photo"><img src="assets/img/profile-cutout.webp" srcset="assets/img/profile-cutout-640.webp 640w, assets/img/profile-cutout.webp 1024w" sizes="(max-width:1000px) 70vw, 26vw" alt="Mohammad Muslim" width="1024" height="1536" loading="lazy" decoding="async"></div>
      <div class="float-chip chip-a"><b>8+</b><span data-i18n="about.stat1">Years of experience</span></div>
      <div class="float-chip chip-b"><b>150+</b><span data-i18n="about.stat2">Client websites delivered</span></div>
    </div>
    <div class="intro-copy">
      <div class="eyebrow"><span data-i18n="eyebrow.about">About me</span></div>
      <h2 data-i18n="about.hi">Hi, I&rsquo;m Mohammad.</h2>
      <p data-i18n="home.about.p">A designer and developer based in the UAE. I design the brand and the interface, then build the site or store myself, so nothing gets lost between a designer and a developer.</p>
      <ul class="tags"><li>Shopify</li><li>WordPress</li><li>WooCommerce</li><li>Magento</li><li data-i18n="chip.uiux">UI / UX design</li><li data-i18n="chip.brand">Brand identity</li></ul>
      ''' + link_button('about.html', 'home.about.more', 'More about me') + '''
    </div>
  </div></div>
</section>

''' + contact_panel(True) + '''

''' + footer()

ld = '''<script type="application/ld+json">{"@context":"https://schema.org","@type":"Person","name":"Mohammad Muslim","jobTitle":"Freelance Designer & Developer","address":{"@type":"PostalAddress","addressCountry":"AE"},"knowsAbout":["Shopify","WordPress","Magento","Brand identity","UI/UX design"]}</script>
'''

pages = {}
pages['index.html'] = shell('home', 'Mohammad Muslim — Websites, Online Stores & Brand Design in the UAE',
                            'Websites, online stores and brand design for businesses. Work directly with Mohammad Muslim, a UAE-based designer and developer, from first design to live site.',
                            home_main, extra_head=HERO_PRELOAD + ld, loader=True)

# ---------------------------------------------------------------- WORK
work_main = nav_bar('work') + '''
<header class="work-head">
  <div class="container"><div class="work-head-grid">
    <h1 data-i18n="work.h1" data-i18n-html>Selected <em>work</em></h1>
    <div>
      <p data-i18n="work.lede">Client stores and websites you can visit, and design collections across brand, product and marketing.</p>
      <ul class="work-facts"><li><b>150+</b> <span data-i18n="about.stat2">Client websites delivered</span></li><li><b>8+</b> <span data-i18n="about.stat1">Years of experience</span></li></ul>
    </div>
  </div></div>
  <div class="client-strip" dir="ltr"><div class="client-track" id="clientStrip"></div></div>
</header>

<div class="filter-wrap"><div class="filters" id="filterBar"></div></div>
<div id="workGroups"></div>

<section class="panel panel-plain"><div class="container">
  <div class="sec-head"><h2 data-i18n="archive.title">Archive</h2><p><span data-count-archive>15</span> <span data-i18n="archive.sub">selected live websites</span></p></div>
  <div class="archive"><ul id="archiveList"></ul></div>
</div></section>
''' + footer()
pages['work.html'] = shell('work', 'Work — Mohammad Muslim',
                           'Design and development work by Mohammad Muslim: Shopify, WordPress and Magento websites, brand identity, UI/UX, packaging and more.',
                           work_main)

# ---------------------------------------------------------------- ABOUT
ABOUT_SERVICES = [
    ('about.s1t', 'Design', 'about.s1d', 'Brand identity, logos, packaging, UI/UX and social creative that look sharp and make the message clear.'),
    ('about.s2t', 'Development', 'about.s2d', 'Shopify, WooCommerce, Magento and WordPress builds plus custom MERN apps and AI automations. Clean front-ends and solid back-ends.'),
    ('about.s3t', 'Migrations', 'about.s3d', 'Moving from Magento or another platform to Shopify or WordPress, with SEO preserved and data intact.'),
]
ABOUT_SERVICES_HTML = ''.join('<article class="svc"><span class="n">0%d</span><h3 data-i18n="%s">%s</h3><p data-i18n="%s">%s</p></article>'
                              % (i + 1, tk, t, dk, d) for i, (tk, t, dk, d) in enumerate(ABOUT_SERVICES))

WHY = [
    ('why.1t', 'One point of contact', 'why.1d', 'You talk to the person who designs and builds your project.'),
    ('why.2t', 'Design and code together', 'why.2d', 'The brand, the interface and the build are planned as one piece.'),
    ('why.3t', 'Careful migrations', 'why.3d', 'Platform moves are planned to keep your SEO and data intact.'),
    ('why.4t', 'On UAE time', 'why.4d', 'Based in the UAE, working with clients across the Gulf and worldwide.'),
]
WHY_HTML = ''.join('<article class="why-card fade-in"><span class="n">0%d</span><h4 data-i18n="%s">%s</h4><p data-i18n="%s">%s</p></article>'
                   % (i + 1, tk, t, dk, d) for i, (tk, t, dk, d) in enumerate(WHY))

about_main = nav_bar('about') + '''
<section class="panel page-top panel-about"><div class="container"><div class="me-grid">
  <div class="intro-copy">
    <div class="eyebrow"><span data-i18n="eyebrow.about">About me</span></div>
    <h1 class="page-title" data-i18n="about.h1">Brands that look sharp and sell online</h1>
    <h2 class="hello" data-i18n="about.hi">Hi, I&rsquo;m Mohammad.</h2>
    <p data-i18n="about.p1">I&rsquo;m a freelance designer and developer based in the UAE, working with brands across the Gulf and around the world.</p>
    <p data-i18n="about.p2">I build high-converting e-commerce and custom web platforms, blending clean design with solid engineering to craft seamless digital experiences. I design intuitive interfaces and develop user-centric solutions that scale.</p>
    <div class="hero-ctas"><a class="hero-btn primary" href="contact.html" data-i18n="about.start">Start a project</a><a class="hero-btn light" href="work.html" data-i18n="home.work.all">See all work</a></div>
  </div>
  <div class="me-visual">
    <div class="me-back" aria-hidden="true"></div>
    <div class="me-photo"><img src="assets/img/profile-cutout.webp" srcset="assets/img/profile-cutout-640.webp 640w, assets/img/profile-cutout.webp 1024w" sizes="(max-width:1000px) 70vw, 28vw" alt="Mohammad Muslim" width="1024" height="1536" decoding="async"></div>
  </div>
</div></div></section>

<section class="panel panel-dark"><div class="container">
  <div class="stats-row">
    <div><div class="stat-n" data-count="8" data-suffix="+">8+</div><div class="stat-l" data-i18n="about.stat1">Years of experience</div></div>
    <div><div class="stat-n" data-count="150" data-suffix="+">150+</div><div class="stat-l" data-i18n="about.stat2">Client websites delivered</div></div>
    <div><div class="stat-n" data-count="8" data-suffix="">8</div><div class="stat-l" data-i18n="about.stat3">Platform migrations</div></div>
  </div>
</div></section>

<section class="panel panel-services"><div class="container">
  <div class="sec-head"><h2 data-i18n="about.help">What I do</h2></div>
  <div class="svc-grid">''' + ABOUT_SERVICES_HTML + '''</div>
</div></section>

<section class="panel panel-plain"><div class="container">
  <div class="sec-head"><h2 data-i18n="why.h">Why work with me</h2></div>
  <div class="why-grid">''' + WHY_HTML + '''</div>
</div></section>

<section class="panel panel-sand-soft"><div class="container">
  <div class="sec-head"><h2 data-i18n="about.platforms">Platforms I work with</h2></div>
  <div class="platforms">''' + PLATFORMS_HTML + '''</div>
</div></section>
''' + footer()
pages['about.html'] = shell('about', 'About — Mohammad Muslim',
                            'Mohammad Muslim is a freelance designer and developer in the UAE. Design, Shopify, WordPress and Magento development, and platform migrations.',
                            about_main)

# ---------------------------------------------------------------- CONTACT
TIPS = [('tip.1', 'What your business does or sells'), ('tip.2', 'What you need: a store, a website or design'),
        ('tip.3', 'A link to your current site, if you have one'), ('tip.4', 'When you would like it live')]
TIPS_HTML = ''.join('<li data-i18n="%s">%s</li>' % t for t in TIPS)
FAQ = [
    ('faq.1q', 'Which platforms do you work with?', 'faq.1a', 'Shopify (including Shopify Plus), WooCommerce and WordPress, Magento, and custom builds with React and Node.'),
    ('faq.2q', 'Can you move my store without losing SEO?', 'faq.2a', 'Migrations are planned to keep SEO and data intact, for example from Magento to Shopify or WordPress.'),
    ('faq.3q', 'Do you design as well as build?', 'faq.3a', 'Yes. Brand identity, UI/UX, packaging and marketing creative, as well as the development.'),
    ('faq.4q', 'Where are you based?', 'faq.4a', 'In the UAE. I work with clients across the Gulf and worldwide.'),
]
FAQ_HTML = ''.join('<details class="faq-item"><summary><span data-i18n="%s">%s</span><i aria-hidden="true"></i></summary><p data-i18n="%s">%s</p></details>'
                   % (qk, q, ak, a) for qk, q, ak, a in FAQ)

contact_main = nav_bar('contact') + '''
<section class="panel page-top panel-services"><div class="container"><div class="bio-grid">
  <div>
    <div class="eyebrow"><i class="live"></i><span data-i18n="eyebrow.available">Available for new projects</span></div>
    <h1 class="page-title" data-i18n="contact.h1">Tell me about your project</h1>
    <p class="page-lede" data-i18n="contact.lede">Use the form, send a WhatsApp message, call or email. Pick whatever is easiest for you.</p>
    <div class="hero-ctas"><a class="hero-btn wa" href="#" data-bind="whatsapp" data-i18n="contact.wa">Chat on WhatsApp</a><a class="hero-btn light" href="#contact" data-i18n="contact.toform">Write a message</a></div>
  </div>
  <article class="bio-card">
    <div class="bio-head"><i class="mark" aria-hidden="true">M</i><div><h2 data-i18n="bio.h">Who you will be talking to</h2><p data-i18n="name">Mohammad Muslim</p></div></div>
    <p data-i18n="bio.p">I am a designer and developer based in the UAE, with 8+ years of experience and 150+ client websites delivered. I build Shopify, WooCommerce, Magento and WordPress websites, move stores between platforms, and design the brand and interface around them.</p>
    <ul class="tags"><li>Shopify</li><li>WordPress</li><li>WooCommerce</li><li>Magento</li><li data-i18n="chip.uiux">UI / UX design</li><li data-i18n="chip.brand">Brand identity</li></ul>
  </article>
</div></div></section>

<section class="panel panel-plain"><div class="container">
  <div class="sec-head"><h2 data-i18n="tip.h">What helps me answer well</h2><p data-i18n="tip.p">Any of these in your message is a great start.</p></div>
  <ol class="tip-grid">''' + TIPS_HTML + '''</ol>
</div></section>

''' + contact_panel(False) + '''

<section class="panel panel-sand-soft"><div class="container faq-grid">
  <h2 data-i18n="faq.h">Common questions</h2>
  <div>''' + FAQ_HTML + '''</div>
</div></section>
''' + footer()
pages['contact.html'] = shell('contact', 'Contact — Mohammad Muslim',
                              'Start a project with Mohammad Muslim, a UAE-based designer and developer. Form, WhatsApp, phone and email.',
                              contact_main)

# ---------------------------------------------------------------- PROJECT
# Website projects show a case study (assets/js/cases.js); design collections show their pieces.
project_main = nav_bar('work') + '''
<header class="project-header"><div class="container">
  <div class="eyebrow"><span data-i18n="eyebrow.project">Project</span></div>
  <h1 id="pTitle">Project</h1>
  <div class="project-meta">
    <div><h5 id="lServices">Services</h5><p id="pServices"></p></div>
    <div id="mRole" hidden><h5 data-i18n="proj.role">My role</h5><p id="pRole"></p></div>
    <div id="mYear"><h5 data-i18n="proj.year">Year</h5><p id="pYear"></p></div>
    <div class="desc"><h5 id="lAbout">About this collection</h5><p id="pDesc"></p></div>
    <div id="mScope"><h5 data-i18n="proj.scope">Scope</h5><p id="pCount"></p></div>
  </div>
  <div class="btn btn-normal project-visit" id="pVisitWrap" hidden><a id="pVisit" href="#" target="_blank" rel="noopener" class="btn-click magnetic" data-strength="25" data-strength-text="15"><span class="btn-fill"></span><span class="btn-text"><span class="btn-text-inner change" data-i18n="proj.visit">Visit live site</span></span></a></div>
</div></header>
<section class="container"><div class="case" id="caseBody" hidden></div></section>
<section class="container"><div class="gallery" id="gallery"></div></section>
<a class="next-project" id="nextProject" href="work.html" data-cursor="view">
  <div class="np-img"><img id="nextImg" src="" alt="" loading="lazy"></div>
  <h5 data-i18n="proj.next">Next project</h5>
  <h2 id="nextTitle"></h2>
</a>
''' + footer()
pages['project.html'] = shell('project', 'Project — Mohammad Muslim',
                              'A project by Mohammad Muslim, designer and developer.', project_main)

os.makedirs(os.path.join(OUT, 'offers'), exist_ok=True)
for o in OFFERS:
    pages['offers/%s.html' % o['slug']] = offer_page(o)

for name, content in pages.items():
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(content)
    print('wrote', name, len(content))
