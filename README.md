# shipyourcart.co.th

Static website for Ship Your Cart Thailand (Al Harazi Group Co., Ltd., Thailand reg. 0605568002147),
in English, Arabic and Thai. Same design as shipyourcart.com.my: `assets/site.css` and `assets/site.js`
are copied from that site; Thailand-only styles are in `assets/th.css`.

## Build
`python3 build.py` writes the site to `public/` (Netlify runs this; see `netlify.toml`).
`python3 build.py --preview` writes `public-preview/` with relative links, for a private preview.

- Settings (WhatsApp number, email, service fee, purchase fee): top of `build.py`
- Page text in all three languages: `tools/content.py` (run it, then `build.py`)
- Generated page bodies: `src/pages/<page>.<en|ar|th>.html`, header/footer/CTA in `src/partials/`
- Shipping prices: `assets/rates.js`, made from the price list workbook with
  `python3 tools/rates_from_xlsx.py shipping-price-lists-2026.xlsx` (needs `pip install openpyxl pycountry`)
- URLs: `/`, `/ar/`, `/th/` + `shipping/`, `shop-and-ship/`, `buy-for-me/`, `sourcing/`, `how-it-works/`,
  `pricing/`, `about/`, `faq/`, `contact/`, `prohibited-items/`

Not included yet (Malaysia has these): customer accounts, online sign-up, tracking, card payments, blog.
