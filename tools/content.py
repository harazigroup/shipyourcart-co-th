#!/usr/bin/env python3
"""Writes the page bodies (src/pages/*.html), partials and src/pages.json in
English, Arabic and Thai from one place, so the three languages keep the same
layout. Edit the text here, then run:  python3 tools/content.py && python3 build.py
(You can also edit the generated HTML files directly and stop using this script.)
"""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'src')
LANGS = ('en', 'ar', 'th')
PFX = {'en': '', 'ar': '/ar', 'th': '/th'}
RATES = json.loads(open(os.path.join(ROOT, 'assets', 'rates.js'), encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';'))

def T(en, ar, th):
    return {'en': en, 'ar': ar, 'th': th}

# ---------------------------------------------------------------- building blocks
def ph(L, cls, pill, h, p, btn, href):
    return ('<section class="syc-ph %s"><div class="syc-ph-in"><div class="syc-pill">%s</div><h1 class="syc-ph-h">%s</h1>'
            '<p class="syc-ph-p">%s</p><a class="syc-btn" href="%s"%s>%s</a></div></section>') % (
            cls, pill[L], h[L], p[L], href, ' target="_blank" rel="noopener"' if href == '{{wa}}' else '', btn[L])

def head(L, eb, h2, sub=None):
    return '<div class="syc-head"><div class="syc-eb">%s</div><h2 class="syc-h2">%s</h2>%s</div>' % (
        eb[L], h2[L], ('<p class="syc-sub">%s</p>' % sub[L]) if sub else '')

def steps(L, items):
    return '<div class="syc-steps">' + ''.join(
        '<div class="syc-step"><div class="syc-step-n">%d</div><h3 class="syc-h3">%s</h3><p class="syc-p">%s</p></div>' % (i + 1, h[L], p[L])
        for i, (h, p) in enumerate(items)) + '</div>'

def feats(L, items):
    return '<div class="syc-feats">' + ''.join(
        '<div class="syc-feat"><div class="syc-num">%02d</div><h3 class="syc-h3">%s</h3><p class="syc-p">%s</p></div>' % (i + 1, h[L], p[L])
        for i, (h, p) in enumerate(items)) + '</div>'

def two(L, lt, li, rt, ri, tag='h3'):
    box = lambda t, items, dark: '<div class="syc-box%s"><%s class="syc-box-h">%s</%s>%s</div>' % (
        ' syc-box-dark' if dark else '', tag, t[L], tag, ''.join('<div class="syc-li">%s</div>' % x[L] for x in items))
    return '<div class="syc-wrap syc-two">%s%s</div>' % (box(lt, li, False), box(rt, ri, True))

def faq(L, items):
    return '<div class="syc-faq">' + ''.join('<div class="syc-q"><h3 class="syc-q-h">%s</h3><p class="syc-p">%s</p></div>' % (q[L], a[L]) for q, a in items) + '</div>'

def sec(inner, soft=False, extra='', id_=''):
    return '<section class="syc-sec%s%s"%s>%s</section>' % (' syc-sec-soft' if soft else '', (' ' + extra) if extra else '',
                                                           (' id="%s"' % id_) if id_ else '', inner)

def wrap(inner):
    return '<div class="syc-wrap">%s</div>' % inner

def strip(L, k, v, btn, href):
    return ('<section class="syc-strip"><div class="syc-wrap syc-strip-in"><div><div class="syc-strip-k">%s</div><div class="syc-strip-v">%s</div></div>'
            '<a class="syc-btn" href="%s">%s</a></div></section>') % (k[L], v[L], href, btn[L])

def page(*parts):
    return '{{nav}}\n' + '\n'.join(parts) + '\n{{cta}}\n{{footer}}\n'

# ---------------------------------------------------------------- shared text
WA_BTN = T('Get a quote on WhatsApp', 'اطلب عرض سعر عبر الواتساب', 'ขอใบเสนอราคาทาง WhatsApp')
GCC_FROM = T('From ฿1,350 · first kg, door to door', 'من ‎฿1,350 · أول كيلو، من الباب إلى الباب', 'เริ่ม ฿1,350 · กิโลแรก ส่งถึงหน้าบ้าน')
GCC_K = T('Express to the GCC', 'شحن سريع إلى الخليج', 'ส่งด่วนไปประเทศอ่าวอาหรับ')
SEE_PRICES = T('See all prices', 'شاهد كل الأسعار', 'ดูราคาทั้งหมด')

STEPS4 = [
    (T('Register &amp; get your code', 'سجّل واحصل على رمزك', 'สมัครและรับรหัส'),
     T('Register free and get your Thai address with your own customer code.', 'سجّل مجانًا واحصل على عنوانك في تايلاند مع رمز العميل الخاص بك.', 'สมัครฟรี รับที่อยู่ในไทยพร้อมรหัสลูกค้าของคุณเอง')),
    (T('Shop any Thai store', 'تسوّق من أي متجر تايلاندي', 'ช้อปร้านไหนในไทยก็ได้'),
     T('Use our address at checkout on Shopee, Lazada or any Thai store, with your code next to your name.', 'استخدم عنواننا عند الدفع في شوبي أو لازادا أو أي متجر تايلاندي، وضع رمزك بجانب اسمك.', 'ใช้ที่อยู่ของเราตอนสั่งซื้อใน Shopee, Lazada หรือร้านไทยใดก็ได้ และใส่รหัสต่อท้ายชื่อ')),
    (T('We receive &amp; consolidate', 'نستلم ونجمّع', 'เรารับและรวมพัสดุ'),
     T('We photograph your parcels, send you the photos and weight, and pack them into one box.', 'نصوّر طرودك ونرسل لك الصور والوزن، ثم نجمعها في صندوق واحد.', 'เราถ่ายรูปพัสดุ ส่งรูปและน้ำหนักให้คุณ แล้วแพ็กรวมในกล่องเดียว')),
    (T('Pay &amp; we ship', 'ادفع ونحن نشحن', 'ชำระเงินแล้วเราส่ง'),
     T('Pay by final weight and we deliver to your door in the GCC and worldwide.', 'ادفع حسب الوزن النهائي ونوصل الشحنة إلى بابك في الخليج والعالم.', 'ชำระตามน้ำหนักจริง แล้วเราส่งถึงหน้าบ้านคุณในอ่าวอาหรับและทั่วโลก')),
]

# ---------------------------------------------------------------- partials
NAV = {
 'home': T('Home', 'الرئيسية', 'หน้าแรก'), 'services': T('Services', 'الخدمات', 'บริการ'),
 'shipping': T('International shipping', 'الشحن الدولي', 'ขนส่งระหว่างประเทศ'), 'sas': T('Shop and Ship', 'تسوّق واشحن', 'ช้อปแล้วส่ง'),
 'bfm': T('Buy for me', 'نشتري عنك', 'ซื้อแทน'), 'src': T('Product sourcing', 'توفير المنتجات', 'จัดหาสินค้า'),
 'how': T('How it works', 'كيف نعمل', 'ขั้นตอน'), 'prices': T('Prices', 'الأسعار', 'ราคา'), 'about': T('About', 'من نحن', 'เกี่ยวกับเรา'),
 'faq': T('FAQ', 'الأسئلة الشائعة', 'คำถามที่พบบ่อย'), 'contact': T('Contact', 'تواصل معنا', 'ติดต่อ'),
 'quote': T('Get a quote', 'اطلب عرض سعر', 'ขอใบเสนอราคา'), 'prohib': T('Prohibited items', 'المواد الممنوعة', 'สินค้าต้องห้าม'),
 'my': T('Malaysia', 'ماليزيا', 'มาเลเซีย'), 'th': T('Thailand', 'تايلاند', 'ไทย'), 'country': T('Country', 'الدولة', 'ประเทศ'),
}
FLAG_TH = '<svg class="syc-flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#a51931"/><rect y="3.33" width="30" height="13.33" fill="#f4f5f8"/><rect y="6.67" width="30" height="6.67" fill="#2d2a4a"/></svg>'
FLAG_MY = '<svg class="syc-flag" viewBox="0 0 28 14" aria-hidden="true"><rect width="28" height="14" fill="#fff"/><g fill="#cc0001">' + ''.join('<rect y="%d" width="28" height="1"/>' % (2 * i) for i in range(7)) + '</g><rect width="14" height="8" fill="#010066"/><circle cx="5.5" cy="4" r="2.6" fill="#fc0"/><circle cx="6.3" cy="4" r="2.1" fill="#010066"/><path d="M10 2.2l.45 1.3h1.35l-1.1.8.4 1.3-1.1-.8-1.1.8.4-1.3-1.1-.8h1.35z" fill="#fc0"/></svg>'

def country_switch(L):
    return ('<div class="syc-cty" role="group" aria-label="%s"><a class="syc-cty-o" href="{{my}}" hreflang="en-MY">%s<span>%s</span></a>'
            '<span class="syc-cty-o on" aria-current="true">%s<span>%s</span></span></div>') % (NAV['country'][L], FLAG_MY, NAV['my'][L], FLAG_TH, NAV['th'][L])

def nav(L):
    p = PFX[L]
    return ('<header class="syc-hdr"><div class="syc-hdr-in"><a class="syc-brand" href="%s/"><div class="syc-logo"></div><div class="syc-word"><span>SHIP</span><span class="syc-word-s">YOUR CART</span></div></a>%s\n'
            '<nav class="syc-nav"><a class="syc-mi" href="%s/">%s</a><div class="syc-dd"><a class="syc-mi syc-dd-t" href="%s/shipping/">%s</a><div class="syc-dd-p">'
            '<a class="syc-dd-i" href="%s/shipping/">%s</a><a class="syc-dd-i" href="%s/shop-and-ship/">%s</a><a class="syc-dd-i" href="%s/buy-for-me/">%s</a><a class="syc-dd-i" href="%s/sourcing/">%s</a></div></div>'
            '<a class="syc-mi" href="%s/how-it-works/">%s</a><a class="syc-mi" href="%s/pricing/">%s</a><a class="syc-mi" href="%s/about/">%s</a><a class="syc-mi" href="%s/faq/">%s</a><a class="syc-mi" href="%s/contact/">%s</a></nav>\n'
            '<a class="syc-hbtn" href="{{wa}}" target="_blank" rel="noopener">%s</a></div></header>') % (
            p, country_switch(L), p, NAV['home'][L], p, NAV['services'][L], p, NAV['shipping'][L], p, NAV['sas'][L], p, NAV['bfm'][L], p, NAV['src'][L],
            p, NAV['how'][L], p, NAV['prices'][L], p, NAV['about'][L], p, NAV['faq'][L], p, NAV['contact'][L], NAV['quote'][L])

def cta(L):
    return ('<section class="syc-band"><div class="syc-wrap"><h2 class="syc-band-h">%s</h2><p class="syc-band-p">%s</p>'
            '<a class="syc-btn" href="{{wa}}" target="_blank" rel="noopener">%s</a></div></section>') % (
            T('Ready to ship your cart from Thailand?', 'جاهز تشحن مشترياتك من تايلاند؟', 'พร้อมส่งของจากไทยแล้วหรือยัง?')[L],
            T("Send us what you want to ship or buy, and we'll reply with a clear quote.", 'أرسل لنا ما تريد شحنه أو شراءه، ونرد عليك بعرض سعر واضح.', 'ส่งรายการที่อยากส่งหรือให้ซื้อมา แล้วเราจะตอบกลับพร้อมราคาที่ชัดเจน')[L],
            T('Chat on WhatsApp', 'تواصل عبر الواتساب', 'แชททาง WhatsApp')[L])

def footer(L):
    p = PFX[L]
    a = lambda href, t: '<a class="syc-foot-a" href="%s">%s</a>' % (href, t)
    return ('<footer class="syc-foot"><div class="syc-foot-g"><div><div class="syc-foot-word">SHIP YOUR CART</div><p class="syc-foot-p">%s</p>%s</div>'
            '<div><h4 class="syc-foot-h">%s</h4>%s</div><div><h4 class="syc-foot-h">%s</h4>%s</div>'
            '<div><h4 class="syc-foot-h">%s</h4><a class="syc-foot-a syc-ltr" href="{{wa}}" target="_blank" rel="noopener">WhatsApp {{wa_display}}</a><a class="syc-foot-a syc-ltr" href="{{mailto}}">{{email}}</a></div></div>'
            '<div class="syc-copy">© {{year}} {{company}} · %s {{reg}} · %s</div></footer>') % (
            T('Shipping, Shop and Ship and product sourcing — from Thailand to the world.', 'الشحن وخدمة تسوّق واشحن وتوفير المنتجات، من تايلاند إلى العالم.', 'ขนส่ง ช้อปแล้วส่ง และจัดหาสินค้า จากไทยสู่ทั่วโลก')[L],
            '<a class="syc-foot-a syc-foot-my" href="{{my}}">%s %s →</a>' % (FLAG_MY, T('Ship Your Cart Malaysia', 'Ship Your Cart ماليزيا', 'Ship Your Cart มาเลเซีย')[L]),
            NAV['services'][L], a(p + '/shipping/', NAV['shipping'][L]) + a(p + '/shop-and-ship/', NAV['sas'][L]) + a(p + '/buy-for-me/', NAV['bfm'][L]) + a(p + '/sourcing/', NAV['src'][L]),
            T('Company', 'الشركة', 'บริษัท')[L], a(p + '/how-it-works/', NAV['how'][L]) + a(p + '/pricing/', NAV['prices'][L]) + a(p + '/about/', NAV['about'][L]) + a(p + '/faq/', NAV['faq'][L]) + a(p + '/contact/', NAV['contact'][L]) + a(p + '/prohibited-items/', NAV['prohib'][L]),
            T('Contact us', 'تواصل معنا', 'ติดต่อเรา')[L],
            T('Reg. No.', 'رقم التسجيل', 'ทะเบียนเลขที่')[L], T('Thailand', 'تايلاند', 'ประเทศไทย')[L])

# ---------------------------------------------------------------- pages
def home(L):
    p = PFX[L]
    hero = ('<section class="syc-hero"><div class="syc-hero-in"><div class="syc-hero-txt"><div class="syc-pill syc-pill-o">%s</div><h1 class="syc-h1">%s</h1><p class="syc-lead">%s</p>'
            '<div class="syc-ctas"><a class="syc-btn" href="%s/shop-and-ship/#get-address">%s</a><a class="syc-btn-ghost" href="{{wa}}" target="_blank" rel="noopener">%s</a></div>'
            '<p class="syc-perk">%s</p><div class="syc-trust">%s</div></div>'
            '<div class="syc-hero-img"><div class="syc-hero-card"><div class="syc-hc-k">%s</div><div class="syc-hc-v">%s</div><div class="syc-hc-bar"><div class="syc-hc-fill"></div></div><div class="syc-hc-s">%s</div></div></div></div></section>') % (
        T('Thailand · Shipping worldwide', 'تايلاند · شحن لكل العالم', 'ประเทศไทย · ส่งทั่วโลก')[L],
        T('Ship your cart from Thailand to the world', 'اشحن مشترياتك من تايلاند إلى العالم', 'ส่งของจากไทยไปทั่วโลก')[L],
        T('Shop from Shopee, Lazada and any Thai store, and we receive, consolidate and ship to your door in the Gulf and worldwide. We also source Thai products for businesses.',
          'تسوّق من شوبي ولازادا وأي متجر تايلاندي، ونحن نستلم طلباتك ونجمعها ونشحنها إلى بابك في الخليج وكل العالم. ونوفّر المنتجات التايلاندية للشركات أيضًا.',
          'ช้อปจาก Shopee, Lazada และร้านไทยใดก็ได้ เรารับ รวม และส่งถึงหน้าบ้านคุณในอ่าวอาหรับและทั่วโลก พร้อมจัดหาสินค้าไทยให้ธุรกิจ')[L],
        p, T('Get your free Thai address', 'احصل على عنوانك في تايلاند مجانًا', 'รับที่อยู่ในไทยฟรี')[L], T('Get a shipping quote', 'اطلب سعر الشحن', 'ขอราคาค่าส่ง')[L],
        T('✓ Free sign-up · Photos before shipping', '✓ تسجيل مجاني · صور قبل الشحن', '✓ สมัครฟรี · มีรูปก่อนส่ง')[L],
        ''.join('<div><div class="syc-trust-n">%s</div><div class="syc-trust-t">%s</div></div>' % (a[L], b[L]) for a, b in (
            (T('DHL · Aramex · FedEx', 'DHL · أرامكس · FedEx', 'DHL · Aramex · FedEx'), T('Express, door to door', 'شحن سريع من الباب إلى الباب', 'ส่งด่วนถึงหน้าบ้าน')),
            (T('3–4 days', '3–4 أيام', '3–4 วัน'), T('To the Gulf, working days', 'إلى الخليج، أيام عمل', 'ถึงอ่าวอาหรับ (วันทำการ)')),
            (T('3 languages', '3 لغات', '3 ภาษา'), T('English · Arabic · Thai', 'العربية · الإنجليزية · التايلاندية', 'อังกฤษ · อาหรับ · ไทย')))),
        T('Your parcel', 'طردك', 'พัสดุของคุณ')[L], T('Thailand → Riyadh', 'تايلاند ← الرياض', 'ไทย → ริยาด')[L] if L != 'ar' else 'تايلاند ← الرياض',
        T('Consolidated · In transit', 'مجمّع · في الطريق', 'รวมกล่องแล้ว · กำลังขนส่ง')[L])
    if L == 'ar':
        hero = hero.replace('تايلاند ← الرياض', 'من تايلاند إلى الرياض')
    calc = sec(wrap(head(L, T('Price calculator', 'حاسبة الأسعار', 'คำนวณราคา'), T('Check your shipping price in seconds', 'اعرف سعر الشحن في ثوانٍ', 'เช็คค่าส่งได้ในไม่กี่วินาที'),
                         T('Check before you buy: choose the country and weight.', 'تحقق قبل أن تشتري: اختر الدولة والوزن.', 'เช็คก่อนซื้อ: เลือกประเทศและน้ำหนัก')) + '{{calc}}'), extra='syc-calc-sec', id_='calculator')
    card = lambda c, href, tag, h, d: '<a class="syc-card %s" href="%s"><div class="syc-card-b">%s<h3 class="syc-card-h">%s</h3><p class="syc-card-p">%s</p></div></a>' % (
        c, href, ('<div class="syc-tag">%s</div>' % tag[L]) if tag else '', h[L], d[L])
    services = sec(wrap(head(L, T('What we do', 'ماذا نقدم', 'บริการของเรา'), T('One partner for everything you buy in Thailand', 'شريك واحد لكل ما تشتريه من تايلاند', 'พาร์ทเนอร์เดียวสำหรับทุกอย่างที่คุณซื้อจากไทย'),
                              T('From one parcel to a full container — personal shopping or business supply.', 'من طرد واحد إلى حاوية كاملة، للتسوّق الشخصي أو لتوريد الشركات.', 'ตั้งแต่พัสดุชิ้นเดียวถึงตู้คอนเทนเนอร์ ทั้งช้อปส่วนตัวและสินค้าธุรกิจ')) +
        '<div class="syc-cards">' +
        card('syc-c1', p + '/shipping/', T('Express · Air · Sea', 'سريع · جوي · بحري', 'ด่วน · ทางอากาศ · ทางเรือ'), NAV['shipping'], T('From Thailand to any country, door to door.', 'من تايلاند إلى أي دولة، من الباب إلى الباب.', 'จากไทยไปทุกประเทศ ส่งถึงหน้าบ้าน')) +
        card('syc-c2', p + '/shop-and-ship/', None, NAV['sas'], T('Get a Thai address; we collect and consolidate your orders.', 'احصل على عنوان في تايلاند ونحن نستلم طلباتك ونجمعها.', 'รับที่อยู่ในไทย เรารับและรวมคำสั่งซื้อให้')) +
        card('syc-c3', p + '/buy-for-me/', None, NAV['bfm'], T("Store won't take your card? We buy it for you.", 'المتجر لا يقبل بطاقتك؟ نشتري عنك.', 'ร้านไม่รับบัตรของคุณ? เราซื้อแทนให้')) +
        card('syc-c4 th-c4', p + '/sourcing/', None, NAV['src'], T('Thai beauty, herbal products, food, fashion and auto parts for shops and companies.', 'منتجات التجميل والأعشاب والأغذية والأزياء وقطع غيار السيارات التايلاندية للمتاجر والشركات.', 'เครื่องสำอาง สมุนไพร อาหาร แฟชั่น และอะไหล่รถจากไทย สำหรับร้านค้าและบริษัท')) +
        '</div>'), id_='services')
    how = sec(wrap(head(L, NAV['how'], T('Four simple steps', 'أربع خطوات بسيطة', 'สี่ขั้นตอนง่ายๆ')) + steps(L, STEPS4)), soft=True)
    shop = sec(two(L, T('Shop Thailand online', 'تسوّق من تايلاند أونلاين', 'ช้อปออนไลน์จากไทย'),
                   [T('Shopee Thailand and Lazada Thailand', 'شوبي تايلاند ولازادا تايلاند', 'Shopee และ Lazada ประเทศไทย'), T('Thai brand websites and Instagram shops', 'مواقع الماركات التايلاندية ومتاجر إنستغرام', 'เว็บแบรนด์ไทยและร้านใน Instagram'),
                    T('Gifts and personal shopping', 'الهدايا والتسوّق الشخصي', 'ของขวัญและของใช้ส่วนตัว'), T('Business orders and samples', 'طلبات الشركات والعينات', 'คำสั่งซื้อธุรกิจและสินค้าตัวอย่าง')],
                   T('Popular from Thailand', 'الأكثر طلبًا من تايلاند', 'สินค้าไทยยอดนิยม'),
                   [T('Cosmetics and skin care', 'مستحضرات التجميل والعناية بالبشرة', 'เครื่องสำอางและสกินแคร์'), T('Herbal and wellness products', 'المنتجات العشبية ومنتجات العافية', 'สมุนไพรและผลิตภัณฑ์สุขภาพ'),
                    T('Snacks and packaged food', 'الوجبات الخفيفة والأغذية المعلّبة', 'ขนมและอาหารแปรรูป'), T('Fashion and accessories', 'الأزياء والإكسسوارات', 'แฟชั่นและเครื่องประดับ'), T('Auto parts', 'قطع غيار السيارات', 'อะไหล่รถยนต์')]))
    srcs = sec(wrap(head(L, NAV['src'], T('We find the products you need in Thailand', 'نوفّر لك المنتجات التي تحتاجها من تايلاند', 'เราหาสินค้าที่คุณต้องการในไทย')) + SRC_CARDS(L)), soft=True)
    why = sec(wrap(head(L, T('Why Ship Your Cart', 'لماذا Ship Your Cart', 'ทำไมต้อง Ship Your Cart'), T('Shipping made simple and transparent', 'شحن بسيط وواضح', 'ส่งง่าย ราคาโปร่งใส')) + feats(L, [
        (T('Save by consolidating', 'وفّر بالتجميع', 'ประหยัดด้วยการรวมกล่อง'), T('Several orders in one box usually costs less than shipping each one.', 'شحن عدة طلبات في صندوق واحد أرخص عادةً من شحن كل طلب لوحده.', 'รวมหลายคำสั่งซื้อในกล่องเดียวมักถูกกว่าส่งทีละชิ้น')),
        (T('Photos before shipping', 'صور قبل الشحن', 'มีรูปก่อนส่ง'), T('See your items before they leave Thailand.', 'شاهد أغراضك قبل أن تغادر تايلاند.', 'เห็นสินค้าของคุณก่อนออกจากไทย')),
        (T('Support in your language', 'دعم بلغتك', 'บริการในภาษาของคุณ'), T('English, Arabic and Thai on WhatsApp and email.', 'بالعربية والإنجليزية والتايلاندية عبر الواتساب والإيميل.', 'อังกฤษ อาหรับ และไทย ทาง WhatsApp และอีเมล')),
        (T('Registered Thai company', 'شركة مسجّلة في تايلاند', 'บริษัทจดทะเบียนในไทย'), T('Operated by {{company}}, registered in Thailand.', 'تديرها شركة {{company}} المسجّلة في تايلاند.', 'ดำเนินการโดย {{company}} จดทะเบียนในประเทศไทย'))])))
    return page(hero, strip(L, GCC_K, GCC_FROM, SEE_PRICES, p + '/pricing/'), calc, services, how, shop, srcs, why)

def SRC_CARDS(L):
    items = [('th-s1', T('Beauty and skin care', 'التجميل والعناية بالبشرة', 'ความงามและสกินแคร์'), T('Thai cosmetics, skin care and spa products for shops and resellers.', 'مستحضرات تجميل وعناية بالبشرة ومنتجات سبا تايلاندية للمتاجر والموزعين.', 'เครื่องสำอาง สกินแคร์ และผลิตภัณฑ์สปาไทยสำหรับร้านค้าและตัวแทนขาย')),
             ('th-s2', T('Herbal products and food', 'الأعشاب والأغذية', 'สมุนไพรและอาหาร'), T('Herbal balms, teas, snacks and packaged food, checked for your country.', 'بلسم الأعشاب والشاي والوجبات الخفيفة والأغذية المعلّبة، بعد التحقق من أنظمة بلدك.', 'ยาหม่องสมุนไพร ชา ขนม และอาหารแปรรูป ตรวจกฎประเทศปลายทางแล้ว')),
             ('th-s3', T('Fashion and auto parts', 'الأزياء وقطع الغيار', 'แฟชั่นและอะไหล่รถ'), T('Clothing, accessories and auto parts from Thai makers and wholesalers.', 'ملابس وإكسسوارات وقطع غيار سيارات من المصنّعين وتجار الجملة في تايلاند.', 'เสื้อผ้า เครื่องประดับ และอะไหล่รถจากผู้ผลิตและผู้ค้าส่งในไทย'))]
    return '<div class="syc-src">' + ''.join('<div class="syc-src-i %s"><div class="syc-src-b"><h3 class="syc-card-h">%s</h3><p class="syc-card-p">%s</p></div></div>' % (c, h[L], d[L]) for c, h, d in items) + '</div>'

def shipping(L):
    p = PFX[L]
    return page(
        ph(L, 'syc-ph-ship', NAV['shipping'], T('Shipping from Thailand to the world', 'الشحن من تايلاند إلى العالم', 'ส่งจากไทยไปทั่วโลก'),
           T('Express, air and sea shipping for personal parcels and business cargo, door to door.', 'شحن سريع وجوي وبحري للطرود الشخصية وبضائع الشركات، من الباب إلى الباب.', 'ส่งด่วน ทางอากาศ และทางเรือ สำหรับพัสดุส่วนตัวและสินค้าธุรกิจ ส่งถึงหน้าบ้าน'),
           T('Get a shipping quote', 'اطلب سعر الشحن', 'ขอราคาค่าส่ง'), '{{wa}}'),
        strip(L, GCC_K, GCC_FROM, SEE_PRICES, p + '/pricing/'),
        sec(wrap(head(L, T('Shipping options', 'خيارات الشحن', 'ตัวเลือกการส่ง'), T('Choose the speed and budget that fit', 'اختر السرعة والميزانية المناسبة', 'เลือกความเร็วและงบที่เหมาะกับคุณ')) + feats(L, [
            (T('Express courier', 'البريد السريع', 'ส่งด่วน'), T('DHL, Aramex and FedEx, door to door. About 3–4 working days to the Gulf.', 'DHL وأرامكس وFedEx من الباب إلى الباب. حوالي 3–4 أيام عمل إلى الخليج.', 'DHL, Aramex และ FedEx ส่งถึงหน้าบ้าน ประมาณ 3–4 วันทำการถึงอ่าวอาหรับ')),
            (T('Air freight', 'الشحن الجوي', 'ขนส่งทางอากาศ'), T('Balanced speed and cost for larger shipments.', 'توازن بين السرعة والتكلفة للشحنات الأكبر.', 'สมดุลระหว่างความเร็วและราคา สำหรับของจำนวนมาก')),
            (T('Sea freight', 'الشحن البحري', 'ขนส่งทางเรือ'), T('Best value for heavy goods and full containers.', 'الأوفر للبضائع الثقيلة والحاويات الكاملة.', 'คุ้มที่สุดสำหรับของหนักและตู้คอนเทนเนอร์')),
            (T('Business cargo', 'بضائع الشركات', 'สินค้าธุรกิจ'), T('Export shipments from Thai suppliers to your shop or warehouse.', 'شحن البضائع من الموردين في تايلاند إلى متجرك أو مستودعك.', 'ส่งสินค้าจากซัพพลายเออร์ไทยถึงร้านหรือโกดังของคุณ'))]))),
        sec(two(L, T('What we handle', 'ما نتولاه عنك', 'สิ่งที่เราดูแล'),
                [T('Receiving at our Thai warehouse', 'الاستلام في مستودعنا في تايلاند', 'รับของที่โกดังในไทย'), T('Packing and repacking', 'التغليف وإعادة التغليف', 'แพ็กและแพ็กใหม่'),
                 T('Export documents', 'مستندات التصدير', 'เอกสารส่งออก'), T('Tracking updates', 'تحديثات التتبع', 'อัปเดตการติดตามพัสดุ')],
                T('Before you ship', 'قبل الشحن', 'ก่อนส่ง'),
                [T('Some items are restricted — ask us first', 'بعض المواد مقيدة، اسألنا أولًا', 'สินค้าบางอย่างมีข้อจำกัด ถามเราก่อน'), T('Duties and taxes are paid by the receiver', 'الرسوم والضرائب الجمركية على المستلم', 'ผู้รับเป็นผู้ชำระภาษีนำเข้า'),
                 T('Price by actual or volumetric weight', 'السعر حسب الوزن الفعلي أو الحجمي', 'ราคาตามน้ำหนักจริงหรือน้ำหนักตามปริมาตร'), T('Remote areas cost extra; we quote first', 'المناطق النائية عليها رسوم إضافية ونبلغك قبل الشحن', 'พื้นที่ห่างไกลมีค่าใช้จ่ายเพิ่ม เราแจ้งก่อน')]), soft=True))

def shop_and_ship(L):
    return page(
        ph(L, 'syc-ph-shop', NAV['sas'], T('Your address in Thailand', 'عنوانك في تايلاند', 'ที่อยู่ของคุณในไทย'),
           T('Shop from Thai online stores, send everything to our Thai address, and we ship it to you in one box.', 'تسوّق من المتاجر التايلاندية أونلاين، وأرسل كل شيء إلى عنواننا في تايلاند، ونحن نشحنه لك في صندوق واحد.', 'ช้อปจากร้านออนไลน์ไทย ส่งทุกอย่างมาที่อยู่ของเราในไทย แล้วเราส่งให้คุณในกล่องเดียว'),
           T('Get your address', 'احصل على عنوانك', 'รับที่อยู่'), '#get-address'),
        sec(wrap(head(L, T('How Shop and Ship works', 'كيف تعمل خدمة تسوّق واشحن', 'ช้อปแล้วส่งทำงานอย่างไร'), T('From checkout to your door', 'من الدفع حتى باب بيتك', 'จากการสั่งซื้อถึงหน้าบ้าน')) + steps(L, [
            (T('Register', 'سجّل', 'สมัคร'), T('Send us your details and get your Thai address with your own customer code.', 'أرسل لنا بياناتك واحصل على عنوانك في تايلاند مع رمز العميل الخاص بك.', 'ส่งข้อมูลของคุณ แล้วรับที่อยู่ในไทยพร้อมรหัสลูกค้า')),
            (T('Shop', 'تسوّق', 'ช้อป'), T('Use our address at checkout on Shopee, Lazada or any Thai store.', 'استخدم عنواننا عند الدفع في شوبي أو لازادا أو أي متجر تايلاندي.', 'ใช้ที่อยู่ของเราตอนสั่งซื้อใน Shopee, Lazada หรือร้านไทยใดก็ได้')),
            (T('We consolidate', 'نجمّع طلباتك', 'เรารวมพัสดุ'), T('We receive, photograph and combine your orders.', 'نستلم طلباتك ونصوّرها ونجمعها.', 'เรารับ ถ่ายรูป และรวมคำสั่งซื้อ')),
            (T('We ship', 'نشحن', 'เราส่ง'), T('One shipment, one shipping cost, delivered to you.', 'شحنة واحدة وتكلفة شحن واحدة تصلك إلى بابك.', 'ส่งครั้งเดียว ค่าส่งครั้งเดียว ถึงมือคุณ'))]))),
        sec(wrap(head(L, T('Included', 'مشمول', 'รวมอยู่ในบริการ'), T('Built for online shoppers', 'مصمّمة لمن يتسوّق أونلاين', 'ออกแบบมาเพื่อคนช้อปออนไลน์')) + feats(L, [
            (T('Storage while you shop', 'تخزين أثناء التسوّق', 'เก็บของระหว่างช้อป'), T('We keep your parcels while you finish shopping.', 'نحتفظ بطرودك حتى تنتهي من التسوّق.', 'เราเก็บพัสดุไว้ระหว่างที่คุณยังช้อปไม่เสร็จ')),
            (T('Item photos', 'صور الأغراض', 'รูปสินค้า'), T('Check what arrived before it ships.', 'تأكد مما وصل قبل الشحن.', 'เช็คของที่มาถึงก่อนส่ง')),
            (T('Repacking', 'إعادة التغليف', 'แพ็กใหม่'), T('We remove extra boxes to reduce weight.', 'نزيل الكراتين الزائدة لتقليل الوزن.', 'เราเอากล่องส่วนเกินออกเพื่อลดน้ำหนัก')),
            (T('Combined shipping', 'شحن مجمّع', 'รวมการส่ง'), T('Pay one shipping cost for many orders.', 'ادفع تكلفة شحن واحدة لعدة طلبات.', 'จ่ายค่าส่งครั้งเดียวสำหรับหลายคำสั่งซื้อ'))]) +
            '<p class="syc-note">%s</p>' % T('Storage periods will be confirmed when you register.', 'سنؤكد لك مدة التخزين عند التسجيل.', 'ระยะเวลาเก็บของจะแจ้งตอนสมัคร')[L]), soft=True),
        sec('<div class="syc-wrap syc-fm-wrap">' + head(L, T('Free registration', 'تسجيل مجاني', 'สมัครฟรี'), T('Get your address in Thailand', 'احصل على عنوانك في تايلاند', 'รับที่อยู่ของคุณในไทย'),
            T('Registration is free; you only pay for shipping after we weigh your parcel.', 'التسجيل مجاني، وتدفع فقط تكلفة الشحن بعد وزن طردك.', 'สมัครฟรี จ่ายแค่ค่าส่งหลังเราชั่งน้ำหนักพัสดุ')) +
            '<div class="syc-fm-card th-reg"><ol class="th-reg-l"><li>%s</li><li>%s</li><li>%s</li></ol><div class="th-code"><span>%s</span><b dir="ltr">SYC-TH-10001</b></div><a class="syc-btn" href="{{wa}}" target="_blank" rel="noopener">%s</a></div></div>' % (
            T('Message us on WhatsApp with your full name, country, city and phone number.', 'راسلنا على الواتساب باسمك الكامل ودولتك ومدينتك ورقم جوالك.', 'ส่งชื่อ-นามสกุล ประเทศ เมือง และเบอร์โทรมาทาง WhatsApp')[L],
            T('We reply with your Thai address and your own customer code.', 'نرد عليك بعنوانك في تايلاند ورمز العميل الخاص بك.', 'เราตอบกลับพร้อมที่อยู่ในไทยและรหัสลูกค้าของคุณ')[L],
            T('Put the code next to your name on every order.', 'ضع الرمز بجانب اسمك في كل طلب.', 'ใส่รหัสต่อท้ายชื่อในทุกคำสั่งซื้อ')[L],
            T('Your code will look like', 'سيكون رمزك بهذا الشكل', 'รหัสของคุณจะเป็นแบบนี้')[L],
            T('Register on WhatsApp', 'سجّل عبر الواتساب', 'สมัครทาง WhatsApp')[L]), id_='get-address'))

def buy_for_me(L):
    p = PFX[L]
    return page(
        ph(L, 'syc-ph-buy', NAV['bfm'], T("Can't buy from a Thai store? We buy it for you", 'ما تقدر تشتري من متجر تايلاندي؟ نشتري عنك', 'ซื้อจากร้านไทยไม่ได้? เราซื้อแทนให้'),
           T('Some stores only accept Thai cards or local delivery. Send us the link and we purchase, receive and ship it to you.', 'بعض المتاجر لا تقبل إلا البطاقات التايلاندية أو التوصيل المحلي. أرسل لنا الرابط ونحن نشتري ونستلم ونشحن لك.', 'บางร้านรับแค่บัตรไทยหรือส่งในประเทศเท่านั้น ส่งลิงก์มา เราซื้อ รับ และส่งให้คุณ'),
           T('Send us a product link', 'أرسل لنا رابط المنتج', 'ส่งลิงก์สินค้ามา'), '{{wa}}'),
        sec(wrap(head(L, NAV['how'], T('Three easy steps', 'ثلاث خطوات سهلة', 'สามขั้นตอนง่ายๆ')) + steps(L, [
            (T('Send the link', 'أرسل الرابط', 'ส่งลิงก์'), T('Share the product links, sizes and quantities on WhatsApp.', 'أرسل روابط المنتجات والمقاسات والكميات عبر الواتساب.', 'ส่งลิงก์สินค้า ไซซ์ และจำนวนทาง WhatsApp')),
            (T('Get a full quote', 'استلم عرض سعر كامل', 'รับใบเสนอราคาครบ'), T('We confirm the store price, the {{pfee}}% purchase fee, the ฿{{fee}} service fee and shipping.', 'نؤكد سعر المتجر ورسوم الشراء {{pfee}}% ورسوم الخدمة ‎฿{{fee}} وتكلفة الشحن.', 'เรายืนยันราคาร้าน ค่าซื้อแทน {{pfee}}% ค่าบริการ ฿{{fee}} และค่าส่ง')),
            (T('We buy and ship', 'نشتري ونشحن', 'เราซื้อและส่ง'), T('After payment we place the order and ship it to you.', 'بعد الدفع نطلب المنتج ونشحنه لك.', 'หลังชำระเงิน เราสั่งซื้อและส่งให้คุณ'))]))),
        sec(wrap(head(L, T('Fees', 'الرسوم', 'ค่าบริการ'), T('Clear fees before you pay', 'رسوم واضحة قبل الدفع', 'ค่าบริการชัดเจนก่อนจ่าย')) +
            '<div class="syc-two"><div class="syc-box syc-fee"><div class="syc-fee-k">%s</div><div class="syc-fee-v" dir="ltr">฿{{fee}}</div><p class="syc-p">%s</p></div><div class="syc-box syc-box-dark syc-fee"><div class="syc-fee-k">%s</div><div class="syc-fee-v" dir="ltr">{{pfee}}%%</div><p class="syc-p">%s</p></div></div><p class="syc-fee-ex">%s</p>' % (
            T('Service fee', 'رسوم الخدمة', 'ค่าบริการ')[L], T('Per shipment: receiving, photos, consolidation and repacking', 'لكل شحنة: الاستلام والتصوير والتجميع وإعادة التغليف', 'ต่อการส่ง: รับของ ถ่ายรูป รวมกล่อง และแพ็กใหม่')[L],
            T('Purchase fee', 'رسوم الشراء', 'ค่าซื้อแทน')[L], T('Of the product value, when we buy from the store for you', 'من قيمة المنتج، عندما نشتري لك من المتجر', 'ของมูลค่าสินค้า เมื่อเราซื้อจากร้านแทนคุณ')[L],
            T('Example: products worth <b>฿3,000</b> → purchase fee <b>฿300</b> + service fee <b>฿{{fee}}</b> + shipping by weight and country (see <a href="%s/pricing/">prices</a>).' % p,
              'مثال: منتجات بقيمة <b>‎฿3,000</b> ← رسوم شراء <b>‎฿300</b> + رسوم خدمة <b>‎฿{{fee}}</b> + الشحن حسب الوزن والدولة (انظر <a href="%s/pricing/">الأسعار</a>).' % p,
              'ตัวอย่าง: สินค้ามูลค่า <b>฿3,000</b> → ค่าซื้อแทน <b>฿300</b> + ค่าบริการ <b>฿{{fee}}</b> + ค่าส่งตามน้ำหนักและประเทศ (ดู<a href="%s/pricing/">ราคา</a>)' % p)[L])), extra='syc-fees'),
        sec(two(L, T('We can buy', 'نقدر نشتري من', 'เราซื้อได้จาก'),
                [T('Shopee Thailand and Lazada Thailand', 'شوبي تايلاند ولازادا تايلاند', 'Shopee และ Lazada ประเทศไทย'), T('Thai brand stores and Instagram shops', 'متاجر الماركات التايلاندية ومتاجر إنستغرام', 'ร้านแบรนด์ไทยและร้านใน Instagram'),
                 T('Local shops and markets', 'المحلات والأسواق المحلية', 'ร้านค้าและตลาดในประเทศ'), T('Bulk orders for businesses', 'طلبات الجملة للشركات', 'คำสั่งซื้อจำนวนมากสำหรับธุรกิจ')],
                T('Good to know', 'معلومات مهمة', 'ควรรู้'),
                [T('You approve the total before we buy', 'توافق على المبلغ الكامل قبل أن نشتري', 'คุณอนุมัติยอดรวมก่อนเราซื้อ'), T('We share the receipt with you', 'نرسل لك إيصال الشراء', 'เราส่งใบเสร็จให้คุณ'),
                 T('Goods are charged at the actual store price', 'تُحسب البضاعة بسعر المتجر الفعلي', 'คิดราคาสินค้าตามราคาร้านจริง'), T('Restricted items are checked before we buy', 'نتحقق من المواد المقيدة قبل الشراء', 'สินค้าควบคุมจะถูกตรวจก่อนซื้อ'),
                 T("Returns follow the store's policy", 'الإرجاع حسب سياسة المتجر', 'การคืนสินค้าเป็นไปตามนโยบายร้าน')]), soft=True))

def sourcing(L):
    return page(
        ph(L, 'syc-ph-src', NAV['src'], T('Your sourcing partner in Thailand', 'شريكك لتوفير المنتجات في تايلاند', 'พาร์ทเนอร์จัดหาสินค้าในไทย'),
           T('We find suppliers, compare offers, check quality and ship — for individuals, shops and companies.', 'نبحث عن الموردين ونقارن العروض ونفحص الجودة ونشحن، للأفراد والمتاجر والشركات.', 'เราหาซัพพลายเออร์ เทียบราคา ตรวจคุณภาพ และจัดส่ง สำหรับบุคคล ร้านค้า และบริษัท'),
           T('Tell us what you need', 'أخبرنا ماذا تحتاج', 'บอกเราว่าต้องการอะไร'), '{{wa}}'),
        sec(wrap(head(L, T('What we source', 'ماذا نوفّر', 'สินค้าที่เราจัดหา'), T('Thai products for your shop or business', 'منتجات تايلاندية لمتجرك أو شركتك', 'สินค้าไทยสำหรับร้านหรือธุรกิจของคุณ')) + SRC_CARDS(L))),
        sec(wrap(head(L, T('Our process', 'طريقة عملنا', 'ขั้นตอนของเรา'), T('From request to delivery', 'من الطلب حتى التسليم', 'จากคำขอถึงการส่งมอบ')) + steps(L, [
            (T('Your request', 'طلبك', 'คำขอของคุณ'), T('Tell us the product, specs, quantity and target price.', 'أخبرنا بالمنتج والمواصفات والكمية والسعر المستهدف.', 'บอกสินค้า สเปก จำนวน และราคาเป้าหมาย')),
            (T('Supplier search', 'البحث عن الموردين', 'หาซัพพลายเออร์'), T('We contact suppliers and compare offers and samples.', 'نتواصل مع الموردين ونقارن العروض والعينات.', 'เราติดต่อซัพพลายเออร์ เทียบข้อเสนอและตัวอย่าง')),
            (T('Rules and quality check', 'فحص الأنظمة والجودة', 'ตรวจกฎและคุณภาพ'), T("We check Thai export rules, your country's import rules and the goods before shipping.", 'نتحقق من أنظمة التصدير في تايلاند وأنظمة الاستيراد في بلدك ومن البضاعة قبل الشحن.', 'เราตรวจกฎส่งออกของไทย กฎนำเข้าของประเทศคุณ และตัวสินค้าก่อนส่ง')),
            (T('Shipping', 'الشحن', 'จัดส่ง'), T('We arrange export paperwork and shipping to you.', 'نجهّز مستندات التصدير والشحن إليك.', 'เราจัดการเอกสารส่งออกและการส่งถึงคุณ'))])), soft=True))

def how_it_works(L):
    p = PFX[L]
    return page(
        ph(L, 'syc-ph-how', NAV['how'], T('Shipping with us, step by step', 'الشحن معنا خطوة بخطوة', 'ส่งกับเรา ทีละขั้นตอน'),
           T('Register free, get your Thai address with your own customer code, and start shopping. You only pay when we ship.', 'سجّل مجانًا واحصل على عنوانك في تايلاند مع رمز العميل، وابدأ التسوّق. تدفع فقط عند الشحن.', 'สมัครฟรี รับที่อยู่ในไทยพร้อมรหัสลูกค้า แล้วเริ่มช้อปได้เลย จ่ายเฉพาะตอนส่ง'),
           T('Register free &amp; get your address', 'سجّل مجانًا واحصل على عنوانك', 'สมัครฟรีและรับที่อยู่'), p + '/shop-and-ship/#get-address'),
        sec(wrap(head(L, T('Step by step', 'خطوة بخطوة', 'ทีละขั้นตอน'), T('From your order to your door', 'من طلبك حتى باب بيتك', 'จากคำสั่งซื้อถึงหน้าบ้าน')) + steps(L, STEPS4))),
        sec(two(L, T('Before you buy', 'قبل أن تشتري', 'ก่อนซื้อ'),
                [T('Medicines, supplements and cosmetics', 'الأدوية والمكملات ومستحضرات التجميل', 'ยา อาหารเสริม และเครื่องสำอาง'), T('Food and drinks', 'الأغذية والمشروبات', 'อาหารและเครื่องดื่ม'),
                 T('Batteries and devices with batteries', 'البطاريات والأجهزة التي فيها بطاريات', 'แบตเตอรี่และอุปกรณ์ที่มีแบตเตอรี่'), T('Liquids, perfumes and sprays', 'السوائل والعطور والبخاخات', 'ของเหลว น้ำหอม และสเปรย์')],
                T('Why we check first', 'لماذا نتحقق أولًا', 'ทำไมต้องตรวจก่อน'),
                [T("We check Thai export rules and your country's import rules", 'نتحقق من أنظمة التصدير في تايلاند وأنظمة الاستيراد في بلدك', 'เราตรวจกฎส่งออกของไทยและกฎนำเข้าของประเทศคุณ'), T('Some items need documents', 'بعض المواد تحتاج مستندات', 'บางอย่างต้องมีเอกสาร'),
                 T('Some cannot travel by air', 'بعضها لا يُشحن جوًا', 'บางอย่างส่งทางอากาศไม่ได้'), T('Send us the link before you buy', 'أرسل لنا الرابط قبل الشراء', 'ส่งลิงก์ให้เราก่อนซื้อ')]), soft=True))

def pricing(L):
    p = PFX[L]
    W = [0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30]
    cols = ['me1', 'me2', 'me3', 'me4']
    names = {'me1': T('Saudi Arabia, UAE, Oman, Kuwait, Qatar, Bahrain', 'السعودية، الإمارات، عُمان، الكويت، قطر، البحرين', 'ซาอุฯ ยูเออี โอมาน คูเวต กาตาร์ บาห์เรน'),
             'me2': T('Egypt, Jordan, Sudan, Djibouti, Turkey', 'مصر، الأردن، السودان، جيبوتي، تركيا', 'อียิปต์ จอร์แดน ซูดาน จิบูตี ตุรกี'),
             'me3': T('Iraq, Tunisia', 'العراق، تونس', 'อิรัก ตูนิเซีย'), 'me4': T('Lebanon, Morocco, Somalia', 'لبنان، المغرب، الصومال', 'เลบานอน โมร็อกโก โซมาเลีย')}
    kg = T('Weight', 'الوزن', 'น้ำหนัก')
    rows = ''.join('<tr><th dir="ltr">%s kg</th>%s</tr>' % (('%g' % w), ''.join('<td dir="ltr">฿%s</td>' % '{:,}'.format(RATES['cols'][c][RATES['w'].index(w)]) for c in cols)) for w in W)
    table = '<div class="syc-pt-box"><table class="syc-pt th-pt"><thead><tr><th>%s</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (kg[L], ''.join('<th>%s</th>' % names[c][L] for c in cols), rows)
    return page(
        ph(L, 'syc-ph-ship', NAV['prices'], T('Shipping prices from Thailand', 'أسعار الشحن من تايلاند', 'ราคาค่าส่งจากไทย'),
           T('Door-to-door express to the Gulf, the Arab countries and the world. To the GCC from ฿1,350 for the first kg.', 'شحن سريع من الباب إلى الباب إلى الخليج والدول العربية والعالم. إلى الخليج من ‎฿1,350 لأول كيلو.', 'ส่งด่วนถึงหน้าบ้าน ไปอ่าวอาหรับ ประเทศอาหรับ และทั่วโลก ไปอ่าวอาหรับเริ่ม ฿1,350 กิโลแรก'),
           WA_BTN, '{{wa}}'),
        sec(wrap(head(L, T('Price calculator', 'حاسبة الأسعار', 'คำนวณราคา'), T('Check your shipping price in seconds', 'اعرف سعر الشحن في ثوانٍ', 'เช็คค่าส่งได้ในไม่กี่วินาที'),
                      T('Every country we ship to: choose the country and weight.', 'كل الدول التي نشحن إليها: اختر الدولة والوزن.', 'ทุกประเทศที่เราส่ง: เลือกประเทศและน้ำหนัก')) + '{{calc}}'), extra='syc-calc-sec', id_='calculator'),
        sec(wrap(head(L, T('Express · Middle East and Arab countries', 'شحن سريع · الشرق الأوسط والدول العربية', 'ส่งด่วน · ตะวันออกกลางและประเทศอาหรับ'), T('Door-to-door express prices', 'أسعار الشحن السريع من الباب إلى الباب', 'ราคาส่งด่วนถึงหน้าบ้าน'),
                      T('Prices in Thai baht for the shipping only. Weights up to the amount shown.', 'الأسعار بالبات التايلاندي للشحن فقط، حتى الوزن المذكور.', 'ราคาเป็นเงินบาท เฉพาะค่าส่ง ถึงน้ำหนักที่ระบุ')) +
            '<div class="syc-pr-hero"><div class="syc-pr-from">%s</div><div class="syc-pr-big" dir="ltr">฿1,350</div><div class="syc-pr-unit">%s</div></div>' % (
                T('GCC from', 'إلى الخليج من', 'อ่าวอาหรับเริ่ม')[L], T('first kg · door to door', 'أول كيلو · من الباب إلى الباب', 'กิโลแรก · ถึงหน้าบ้าน')[L]) + table +
            '<p class="syc-pr-note">%s</p>' % T('A service fee of ฿{{fee}} per shipment is added. We charge the actual or volumetric weight (L × W × H ÷ 5000), whichever is higher. Customs duties and taxes at the destination are paid by the receiver. Remote areas and special items (batteries, perfume, liquids) cost extra and are quoted before shipping. Over 30 kg: ask us for a quote. Last updated: December 2026.',
                                               'تُضاف رسوم خدمة ‎฿{{fee}} لكل شحنة. نحسب الوزن الفعلي أو الحجمي (الطول × العرض × الارتفاع ÷ 5000) أيهما أعلى. الرسوم والضرائب الجمركية في بلد الوصول يدفعها المستلم. المناطق النائية والمواد الخاصة (البطاريات والعطور والسوائل) عليها رسوم إضافية نبلغك بها قبل الشحن. أكثر من 30 كجم: اطلب عرض سعر. آخر تحديث: ديسمبر 2026.',
                                               'มีค่าบริการ ฿{{fee}} ต่อการส่ง คิดน้ำหนักจริงหรือน้ำหนักตามปริมาตร (ก × ย × ส ÷ 5000) แล้วแต่อย่างใดมากกว่า ภาษีนำเข้าที่ปลายทางผู้รับเป็นผู้ชำระ พื้นที่ห่างไกลและสินค้าพิเศษ (แบตเตอรี่ น้ำหอม ของเหลว) มีค่าใช้จ่ายเพิ่มและแจ้งก่อนส่ง เกิน 30 กก. ขอใบเสนอราคาได้ อัปเดตล่าสุด: ธันวาคม 2026')[L]), id_='prices'),
        sec(two(L, T('Included in the price', 'مشمول في السعر', 'รวมในราคา'),
                [T('Door-to-door delivery', 'التوصيل من الباب إلى الباب', 'ส่งถึงหน้าบ้าน'), T('Receiving your orders in Thailand', 'استلام طلباتك في تايلاند', 'รับคำสั่งซื้อของคุณในไทย'),
                 T('Item photos before shipping', 'صور الأغراض قبل الشحن', 'รูปสินค้าก่อนส่ง'), T('Tracking updates', 'تحديثات التتبع', 'อัปเดตการติดตาม')],
                T('Charged separately', 'تُحسب بشكل منفصل', 'คิดแยก'),
                [T('Service fee ฿{{fee}} per shipment', 'رسوم خدمة ‎฿{{fee}} لكل شحنة', 'ค่าบริการ ฿{{fee}} ต่อการส่ง'), T('Buy for me: {{pfee}}% of the goods value', 'نشتري عنك: {{pfee}}% من قيمة البضاعة', 'ซื้อแทน: {{pfee}}% ของมูลค่าสินค้า'),
                 T('Duties and taxes at the destination', 'الرسوم والضرائب في بلد الوصول', 'ภาษีที่ประเทศปลายทาง'), T('Sea freight, air cargo and parcels over 30 kg: on request', 'الشحن البحري والجوي والطرود فوق 30 كجم: حسب الطلب', 'ทางเรือ ทางอากาศ และพัสดุเกิน 30 กก.: สอบถามราคา')]), soft=True))

def about(L):
    return page(
        ph(L, 'syc-ph-about', NAV['about'], T('A Thai shipping partner you can talk to', 'شريك شحن في تايلاند تقدر تتكلم معه', 'พาร์ทเนอร์ขนส่งในไทยที่คุยได้จริง'),
           T('Ship Your Cart Thailand is operated by {{company}}, a company registered in Thailand. It is part of the Ship Your Cart family with Ship Your Cart Malaysia.',
             'تديرها شركة {{company}} المسجّلة في تايلاند، وهي جزء من عائلة Ship Your Cart مع Ship Your Cart ماليزيا.',
             'Ship Your Cart Thailand ดำเนินการโดย {{company}} บริษัทจดทะเบียนในประเทศไทย และเป็นส่วนหนึ่งของ Ship Your Cart ร่วมกับ Ship Your Cart มาเลเซีย'),
           T('Talk to us', 'تواصل معنا', 'คุยกับเรา'), '{{wa}}'),
        sec(two(L, T('What we believe', 'ما نؤمن به', 'สิ่งที่เรายึดถือ'),
                [T('Clear prices before you pay', 'أسعار واضحة قبل الدفع', 'ราคาชัดเจนก่อนจ่าย'), T('Honest advice on the best option', 'نصيحة صادقة لأفضل خيار', 'แนะนำตัวเลือกที่ดีที่สุดอย่างตรงไปตรงมา'),
                 T('Fast replies in your language', 'رد سريع بلغتك', 'ตอบเร็วในภาษาของคุณ'), T('Care with every parcel', 'عناية بكل طرد', 'ดูแลทุกพัสดุ')],
                T('Company details', 'بيانات الشركة', 'ข้อมูลบริษัท'),
                [T('{{company}}', '{{company}}', '{{company}}'), T('Reg. No. {{reg}}', 'رقم التسجيل {{reg}}', 'ทะเบียนเลขที่ {{reg}}'), T('Thailand', 'تايلاند', 'ประเทศไทย'), T('{{email}}', '{{email}}', '{{email}}')])))

def faq_page(L):
    return page(
        ph(L, 'syc-ph-faq', NAV['faq'], T('Questions we hear often', 'أسئلة نسمعها كثيرًا', 'คำถามที่เจอบ่อย'),
           T("Can't find your answer? Message us and we'll reply quickly.", 'ما لقيت جوابك؟ راسلنا ونرد عليك بسرعة.', 'ไม่เจอคำตอบ? ส่งข้อความมา เราตอบเร็ว'),
           T('Ask us on WhatsApp', 'اسألنا عبر الواتساب', 'ถามเราทาง WhatsApp'), '{{wa}}'),
        sec(wrap(faq(L, [
            (T('Which countries do you ship to?', 'إلى أي دول تشحنون؟', 'ส่งไปประเทศไหนบ้าง?'), T('Most countries, with a focus on Saudi Arabia, the UAE, Oman, Kuwait, Qatar, Bahrain, Iraq and Egypt. Check yours in the price calculator.', 'معظم دول العالم، وأهمها السعودية والإمارات وعُمان والكويت وقطر والبحرين والعراق ومصر. تحقق من دولتك في حاسبة الأسعار.', 'เกือบทุกประเทศ โดยเฉพาะซาอุฯ ยูเออี โอมาน คูเวต กาตาร์ บาห์เรน อิรัก และอียิปต์ เช็คประเทศของคุณได้ในเครื่องคำนวณราคา')),
            (T('How long does delivery take?', 'كم تستغرق مدة التوصيل؟', 'ใช้เวลาส่งนานเท่าไร?'), T('Express to the Gulf takes about 3–4 working days after the box leaves Thailand. Other countries are shown in the price calculator.', 'الشحن السريع إلى الخليج يستغرق حوالي 3–4 أيام عمل بعد خروج الصندوق من تايلاند. مدة الدول الأخرى تظهر في حاسبة الأسعار.', 'ส่งด่วนไปอ่าวอาหรับประมาณ 3–4 วันทำการหลังกล่องออกจากไทย ประเทศอื่นดูได้ในเครื่องคำนวณราคา')),
            (T('How is the shipping price calculated?', 'كيف يُحسب سعر الشحن؟', 'คิดค่าส่งอย่างไร?'), T('By the actual or volumetric weight of the packed box (whichever is higher) and the destination, plus a ฿{{fee}} service fee per shipment. We always confirm the price first.', 'حسب الوزن الفعلي أو الحجمي للصندوق بعد التغليف (أيهما أعلى) ودولة الوصول، مع رسوم خدمة ‎฿{{fee}} لكل شحنة. نؤكد لك السعر دائمًا قبل الشحن.', 'ตามน้ำหนักจริงหรือน้ำหนักตามปริมาตรของกล่อง (แล้วแต่อย่างใดมากกว่า) และประเทศปลายทาง บวกค่าบริการ ฿{{fee}} ต่อการส่ง เรายืนยันราคาก่อนเสมอ')),
            (T('Can you combine orders from different stores?', 'هل تجمعون الطلبات من متاجر مختلفة؟', 'รวมคำสั่งซื้อจากหลายร้านได้ไหม?'), T('Yes. That is what Shop and Ship is for: we combine your orders into one shipment.', 'نعم، هذه هي خدمة تسوّق واشحن: نجمع طلباتك في شحنة واحدة.', 'ได้ นั่นคือบริการช้อปแล้วส่ง เรารวมคำสั่งซื้อเป็นการส่งครั้งเดียว')),
            (T('Who pays customs duties?', 'من يدفع الجمارك؟', 'ใครจ่ายภาษีนำเข้า?'), T('Duties, taxes and any extra carrier charges at the destination are paid by the receiver.', 'الرسوم والضرائب الجمركية وأي رسوم إضافية من شركة الشحن في بلد الوصول يدفعها المستلم.', 'ภาษีนำเข้า ภาษีอื่น และค่าใช้จ่ายเพิ่มเติมของขนส่งที่ปลายทาง ผู้รับเป็นผู้ชำระ')),
            (T('Can you ship cosmetics, supplements or food?', 'هل تشحنون مستحضرات التجميل والمكملات والأغذية؟', 'ส่งเครื่องสำอาง อาหารเสริม หรืออาหารได้ไหม?'), T("Often yes, but we check Thai export rules and your country's import rules first. Send us the product link before you buy.", 'غالبًا نعم، لكننا نتحقق أولًا من أنظمة التصدير في تايلاند وأنظمة الاستيراد في بلدك. أرسل لنا رابط المنتج قبل الشراء.', 'ส่วนใหญ่ได้ แต่เราตรวจกฎส่งออกของไทยและกฎนำเข้าของประเทศคุณก่อน ส่งลิงก์สินค้ามาก่อนซื้อ')),
            (T('How do I pay?', 'كيف أدفع؟', 'ชำระเงินอย่างไร?'), T('We send a quote in Thai baht with the payment options. Your payment is credited at the baht amount we actually receive, so please add any bank or transfer fees.', 'نرسل لك عرض السعر بالبات التايلاندي مع طرق الدفع. يُحتسب المبلغ الذي يصلنا فعليًا بالبات، لذا أضف رسوم البنك أو التحويل.', 'เราส่งใบเสนอราคาเป็นเงินบาทพร้อมช่องทางชำระ ยอดจะคิดตามเงินบาทที่เราได้รับจริง กรุณารวมค่าธรรมเนียมธนาคารหรือการโอน'))]))))

def contact(L):
    return ('{{nav}}\n' + ph(L, 'syc-ph-contact', NAV['contact'], T("Let's ship your cart", 'خلّنا نشحن مشترياتك', 'มาส่งของกันเลย'),
            T('Message us on WhatsApp for the fastest reply, or email us with your shipment details.', 'راسلنا على الواتساب لأسرع رد، أو أرسل لنا إيميل بتفاصيل شحنتك.', 'ทักทาง WhatsApp เพื่อคำตอบที่เร็วที่สุด หรือส่งอีเมลพร้อมรายละเอียดพัสดุ'),
            T('Chat on WhatsApp', 'تواصل عبر الواتساب', 'แชททาง WhatsApp'), '{{wa}}') + '\n' +
        sec(wrap('<div class="syc-contact"><a class="syc-ci" href="{{wa}}" target="_blank" rel="noopener"><div class="syc-ci-k">WhatsApp</div><div class="syc-ci-v syc-ltr">{{wa_display}}</div></a>'
                 '<a class="syc-ci" href="{{mailto}}"><div class="syc-ci-k">%s</div><div class="syc-ci-v syc-ltr">{{email}}</div></a>'
                 '<a class="syc-ci" href="{{my}}"><div class="syc-ci-k">%s</div><div class="syc-ci-v">%s →</div></a></div>'
                 '<div class="syc-addr"><h3 class="syc-h3">%s</h3><p class="syc-p">%s</p></div>' % (
                 T('Email', 'الإيميل', 'อีเมล')[L], T('Shipping from Malaysia?', 'تشحن من ماليزيا؟', 'ส่งจากมาเลเซีย?')[L], T('Ship Your Cart Malaysia', 'Ship Your Cart ماليزيا', 'Ship Your Cart มาเลเซีย')[L],
                 T('Our warehouse', 'مستودعنا', 'โกดังของเรา')[L], T('Thailand. We send the full address with your customer code when you register.', 'تايلاند. نرسل لك العنوان الكامل مع رمز العميل عند التسجيل.', 'ประเทศไทย เราส่งที่อยู่เต็มพร้อมรหัสลูกค้าเมื่อคุณสมัคร')[L]))) + '\n{{footer}}\n')

def prohibited(L):
    no = [T('Explosives, fireworks, ammunition and weapons, including replicas and parts', 'المتفجرات والألعاب النارية والذخيرة والأسلحة، بما فيها المقلّدة وقطعها', 'วัตถุระเบิด ดอกไม้ไฟ กระสุน และอาวุธ รวมถึงของเลียนแบบและชิ้นส่วน'),
          T('Flammable liquids and gases, fuel, lighters and gas cylinders', 'السوائل والغازات القابلة للاشتعال والوقود والولاعات واسطوانات الغاز', 'ของเหลวและก๊าซไวไฟ เชื้อเพลิง ไฟแช็ก และถังแก๊ส'),
          T('Poisons, corrosives, acids and other hazardous chemicals', 'السموم والمواد الأكّالة والأحماض والمواد الكيميائية الخطرة', 'สารพิษ สารกัดกร่อน กรด และสารเคมีอันตราย'),
          T('Illegal drugs and controlled substances, including kratom and cannabis products', 'المخدرات والمواد الخاضعة للرقابة، ومنها منتجات الكراتوم والقنب', 'ยาเสพติดและสารควบคุม รวมถึงกระท่อมและผลิตภัณฑ์กัญชา'),
          T('Cash, cheques, bank cards and other money instruments', 'النقود والشيكات والبطاقات البنكية وأدوات الدفع', 'เงินสด เช็ค บัตรธนาคาร และตราสารทางการเงิน'),
          T('Counterfeit or pirated goods', 'البضائع المقلّدة أو المقرصنة', 'สินค้าปลอมหรือละเมิดลิขสิทธิ์'),
          T('Buddha images and antiques without an export permit', 'تماثيل بوذا والتحف بدون تصريح تصدير', 'พระพุทธรูปและวัตถุโบราณที่ไม่มีใบอนุญาตส่งออก'),
          T('Live animals, plants and seeds', 'الحيوانات الحية والنباتات والبذور', 'สัตว์มีชีวิต พืช และเมล็ดพันธุ์'),
          T('Fresh, frozen or other perishable food', 'الأغذية الطازجة أو المجمّدة أو سريعة التلف', 'อาหารสด แช่แข็ง หรือเน่าเสียง่าย'),
          T('Anything banned by Thai law or the law of the destination country', 'أي شيء يمنعه القانون التايلاندي أو قانون بلد الوصول', 'ทุกอย่างที่กฎหมายไทยหรือประเทศปลายทางห้าม')]
    ask = [T('Lithium batteries, power banks and devices with batteries', 'بطاريات الليثيوم والباور بانك والأجهزة التي فيها بطاريات', 'แบตเตอรี่ลิเธียม พาวเวอร์แบงก์ และอุปกรณ์ที่มีแบตเตอรี่'),
           T('Perfumes, nail polish and other alcohol-based products', 'العطور ومناكير الأظافر والمنتجات الكحولية', 'น้ำหอม ยาทาเล็บ และผลิตภัณฑ์ที่มีแอลกอฮอล์'),
           T('Aerosols and sprays', 'البخاخات والإيروسولات', 'สเปรย์และกระป๋องอัดแรงดัน'),
           T('Medicines, vitamins and supplements', 'الأدوية والفيتامينات والمكملات الغذائية', 'ยา วิตามิน และอาหารเสริม'),
           T('Cosmetics and skin care', 'مستحضرات التجميل والعناية بالبشرة', 'เครื่องสำอางและสกินแคร์'),
           T('Herbal products, packaged food and drinks', 'المنتجات العشبية والأغذية والمشروبات المعلّبة', 'ผลิตภัณฑ์สมุนไพร อาหารและเครื่องดื่มบรรจุหีบห่อ'),
           T('Liquids, gels and powders', 'السوائل والجل والبودرة', 'ของเหลว เจล และผง'),
           T('Magnets, knives and tools', 'المغناطيس والسكاكين والأدوات', 'แม่เหล็ก มีด และเครื่องมือ'),
           T('Branded goods in commercial quantities', 'الماركات بكميات تجارية', 'สินค้าแบรนด์จำนวนมากเชิงพาณิชย์')]
    return page(
        ph(L, 'syc-ph-faq', T('Before you buy', 'قبل أن تشتري', 'ก่อนซื้อ'), T('Prohibited and restricted items', 'المواد الممنوعة والمقيدة', 'สินค้าต้องห้ามและสินค้าควบคุม'),
           T('Airlines, carriers and customs in every country have rules. Check this list before you order, and ask us if you are not sure.', 'لشركات الطيران والشحن والجمارك في كل دولة أنظمة خاصة. راجع هذه القائمة قبل الطلب، واسألنا إذا لم تكن متأكدًا.', 'สายการบิน บริษัทขนส่ง และศุลกากรทุกประเทศมีกฎของตัวเอง เช็ครายการนี้ก่อนสั่ง และถามเราถ้าไม่แน่ใจ'),
           T('Ask before you buy', 'اسأل قبل أن تشتري', 'ถามก่อนซื้อ'), '{{wa}}'),
        sec(two(L, T('We cannot ship', 'لا نشحن', 'เราส่งไม่ได้'), no, T('Ask us first', 'اسألنا أولًا', 'ถามเราก่อน'), ask, tag='h2')),
        sec(wrap(faq(L, [
            (T('We check every restricted item', 'نتحقق من كل مادة مقيدة', 'เราตรวจสินค้าควบคุมทุกชิ้น'), T("Before we accept medicines, supplements, cosmetics, food, batteries or liquids, we check Thai export rules and the destination's import rules. DHL, Aramex and FedEx each have their own limits too. Send us the product link and we will check it for you.", 'قبل قبول الأدوية والمكملات ومستحضرات التجميل والأغذية والبطاريات والسوائل، نتحقق من أنظمة التصدير في تايلاند وأنظمة الاستيراد في بلد الوصول. ولكل من DHL وأرامكس وFedEx شروطها أيضًا. أرسل لنا رابط المنتج ونتحقق لك.', 'ก่อนรับยา อาหารเสริม เครื่องสำอาง อาหาร แบตเตอรี่ หรือของเหลว เราตรวจกฎส่งออกของไทยและกฎนำเข้าของประเทศปลายทาง และ DHL, Aramex, FedEx ก็มีข้อจำกัดของตัวเอง ส่งลิงก์สินค้ามาให้เราตรวจได้')),
            (T('If a prohibited item arrives', 'إذا وصلت مادة ممنوعة', 'ถ้าสินค้าต้องห้ามมาถึง'), T('We will tell you and keep it aside. We can return it to the seller in Thailand at your cost, or dispose of it if it cannot legally be kept. We cannot ship it.', 'نبلغك ونحتفظ بها جانبًا. يمكننا إرجاعها للبائع في تايلاند على حسابك، أو التخلص منها إذا لم يكن الاحتفاظ بها قانونيًا. لا نستطيع شحنها.', 'เราจะแจ้งและแยกเก็บไว้ เราส่งคืนผู้ขายในไทยได้โดยคุณเป็นผู้ออกค่าใช้จ่าย หรือทำลายหากเก็บไว้ไม่ได้ตามกฎหมาย เราส่งให้ไม่ได้')),
            (T('You are responsible for what you buy', 'أنت مسؤول عمّا تشتريه', 'คุณรับผิดชอบสิ่งที่คุณซื้อ'), T('When you request a shipment you confirm the contents and their value are correct. Wrong or missing information can delay your shipment or lead to fines at the destination.', 'عند طلب الشحن تؤكد أن المحتويات وقيمتها صحيحة. المعلومات الخاطئة أو الناقصة قد تؤخر شحنتك أو تسبب غرامات في بلد الوصول.', 'เมื่อขอส่ง คุณยืนยันว่าสินค้าและมูลค่าถูกต้อง ข้อมูลผิดหรือไม่ครบอาจทำให้ล่าช้าหรือถูกปรับที่ปลายทาง'))]) +
            '<p class="syc-upd">%s</p>' % T('Last updated: December 2026', 'آخر تحديث: ديسمبر 2026', 'อัปเดตล่าสุด: ธันวาคม 2026')[L]), soft=True))

PAGES = {'home': home, 'shipping': shipping, 'shop-and-ship': shop_and_ship, 'buy-for-me': buy_for_me, 'sourcing': sourcing, 'how-it-works': how_it_works,
         'pricing': pricing, 'about': about, 'faq': faq_page, 'contact': contact, 'prohibited-items': prohibited}

META = {
 'home': (T('Ship Your Cart Thailand | Shop and ship from Thailand to the GCC', 'Ship Your Cart تايلاند | تسوّق واشحن من تايلاند إلى الخليج', 'Ship Your Cart Thailand | ช้อปและส่งจากไทยไปอ่าวอาหรับ'),
          T('Get a Thai address, shop Shopee, Lazada and Thai stores, and we ship to your door in the GCC and worldwide with DHL, Aramex and FedEx.', 'احصل على عنوان في تايلاند وتسوّق من شوبي ولازادا والمتاجر التايلاندية، ونشحن إلى بابك في الخليج والعالم عبر DHL وأرامكس وFedEx.', 'รับที่อยู่ในไทย ช้อป Shopee, Lazada และร้านไทย แล้วเราส่งถึงหน้าบ้านในอ่าวอาหรับและทั่วโลกด้วย DHL, Aramex และ FedEx')),
 'shipping': (T('International shipping from Thailand | Ship Your Cart', 'الشحن الدولي من تايلاند | Ship Your Cart', 'ขนส่งระหว่างประเทศจากไทย | Ship Your Cart'), T('Express, air and sea shipping from Thailand, door to door.', 'شحن سريع وجوي وبحري من تايلاند من الباب إلى الباب.', 'ส่งด่วน ทางอากาศ และทางเรือจากไทย ถึงหน้าบ้าน')),
 'shop-and-ship': (T('Shop and Ship: your address in Thailand | Ship Your Cart', 'تسوّق واشحن: عنوانك في تايلاند | Ship Your Cart', 'ช้อปแล้วส่ง: ที่อยู่ของคุณในไทย | Ship Your Cart'), T('Get a free Thai address, shop Thai online stores and we ship your orders in one box.', 'احصل على عنوان مجاني في تايلاند وتسوّق من المتاجر التايلاندية ونشحن طلباتك في صندوق واحد.', 'รับที่อยู่ในไทยฟรี ช้อปร้านออนไลน์ไทย แล้วเราส่งในกล่องเดียว')),
 'buy-for-me': (T('Buy for me from Thailand | Ship Your Cart', 'نشتري عنك من تايلاند | Ship Your Cart', 'ซื้อแทนจากไทย | Ship Your Cart'), T("Store won't accept your card or ship abroad? We buy from Thai stores for you and ship to your door.", 'المتجر لا يقبل بطاقتك أو لا يشحن للخارج؟ نشتري عنك من المتاجر التايلاندية ونشحن إلى بابك.', 'ร้านไม่รับบัตรหรือไม่ส่งต่างประเทศ? เราซื้อแทนจากร้านไทยและส่งถึงหน้าบ้าน')),
 'sourcing': (T('Product sourcing in Thailand | Ship Your Cart', 'توفير المنتجات من تايلاند | Ship Your Cart', 'จัดหาสินค้าในไทย | Ship Your Cart'), T('Thai cosmetics, herbal products, food, fashion and auto parts sourced and shipped for your business.', 'مستحضرات التجميل والأعشاب والأغذية والأزياء وقطع الغيار التايلاندية نوفّرها ونشحنها لشركتك.', 'จัดหาและส่งเครื่องสำอาง สมุนไพร อาหาร แฟชั่น และอะไหล่รถจากไทยให้ธุรกิจของคุณ')),
 'how-it-works': (T('How it works | Ship Your Cart Thailand', 'كيف نعمل | Ship Your Cart تايلاند', 'ขั้นตอน | Ship Your Cart Thailand'), T('Register, shop Thai stores, we consolidate and ship to your door.', 'سجّل وتسوّق من المتاجر التايلاندية، ونحن نجمع ونشحن إلى بابك.', 'สมัคร ช้อปร้านไทย เรารวมและส่งถึงหน้าบ้าน')),
 'pricing': (T('Shipping prices from Thailand | Ship Your Cart', 'أسعار الشحن من تايلاند | Ship Your Cart', 'ราคาค่าส่งจากไทย | Ship Your Cart'), T('Express prices in Thai baht to the GCC, Arab countries and the world, with a price calculator.', 'أسعار الشحن السريع بالبات إلى الخليج والدول العربية والعالم، مع حاسبة أسعار.', 'ราคาส่งด่วนเป็นเงินบาท ไปอ่าวอาหรับ ประเทศอาหรับ และทั่วโลก พร้อมเครื่องคำนวณ')),
 'about': (T('About us | Ship Your Cart Thailand', 'من نحن | Ship Your Cart تايلاند', 'เกี่ยวกับเรา | Ship Your Cart Thailand'), T('Ship Your Cart Thailand is operated by Al Harazi Group Co., Ltd., registered in Thailand.', 'تديرها شركة Al Harazi Group Co., Ltd. المسجّلة في تايلاند.', 'ดำเนินการโดย Al Harazi Group Co., Ltd. จดทะเบียนในประเทศไทย')),
 'faq': (T('FAQ | Ship Your Cart Thailand', 'الأسئلة الشائعة | Ship Your Cart تايلاند', 'คำถามที่พบบ่อย | Ship Your Cart Thailand'), T('Answers about shipping from Thailand, prices, duties and restricted items.', 'إجابات عن الشحن من تايلاند والأسعار والجمارك والمواد المقيدة.', 'คำตอบเรื่องการส่งจากไทย ราคา ภาษี และสินค้าควบคุม')),
 'contact': (T('Contact | Ship Your Cart Thailand', 'تواصل معنا | Ship Your Cart تايلاند', 'ติดต่อ | Ship Your Cart Thailand'), T('Message us on WhatsApp or email for a shipping quote from Thailand.', 'راسلنا على الواتساب أو الإيميل لعرض سعر شحن من تايلاند.', 'ทักเราทาง WhatsApp หรืออีเมลเพื่อขอราคาส่งจากไทย')),
 'prohibited-items': (T('Prohibited and restricted items | Ship Your Cart Thailand', 'المواد الممنوعة والمقيدة | Ship Your Cart تايلاند', 'สินค้าต้องห้ามและควบคุม | Ship Your Cart Thailand'), T('What we cannot ship from Thailand, and items we check before accepting.', 'ما لا نستطيع شحنه من تايلاند، والمواد التي نتحقق منها قبل القبول.', 'สิ่งที่ส่งจากไทยไม่ได้ และสินค้าที่ต้องตรวจก่อนรับ')),
}

def main():
    os.makedirs(os.path.join(SRC, 'pages'), exist_ok=True)
    os.makedirs(os.path.join(SRC, 'partials'), exist_ok=True)
    for L in LANGS:
        for name, fn in (('nav', nav), ('cta', cta), ('footer', footer)):
            open(os.path.join(SRC, 'partials', '%s.%s.html' % (name, L)), 'w', encoding='utf-8').write(fn(L) + '\n')
        for slug, fn in PAGES.items():
            open(os.path.join(SRC, 'pages', '%s.%s.html' % (slug, L)), 'w', encoding='utf-8').write(fn(L))
    json.dump({s: {L: {'title': t[L], 'description': d[L]} for L in LANGS} for s, (t, d) in META.items()},
              open(os.path.join(SRC, 'pages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', len(PAGES) * len(LANGS), 'pages + partials')

if __name__ == '__main__':
    main()
