# Собирает один файл ../royal-thai-sertifikat.html: шрифты, логотип и ветка внутри. Запуск: python build.py
import base64, math, pathlib, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
here = pathlib.Path(__file__).parent

# ── надпись логотипа в кривых, чтобы не зависела от загрузки шрифта
font = TTFont(here / 'fonts/Forum.ttf'); gs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font['head'].unitsPerEm
def width(text, size, track): return sum(gs[cmap[ord(c)]].width for c in text) * size / upm + track * (len(text) - 1)
def outline(text, size, track, cx, base):
    x, d = cx - width(text, size, track) / 2, ''
    for c in text:
        p = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); gs[cmap[ord(c)]].draw(TransformPen(p, (size / upm, 0, 0, -size / upm, x, base)))
        d += p.getCommands(); x += gs[cmap[ord(c)]].width * size / upm + track
    return d
letters = outline('ROYAL THAI SPA', 56, 2, 0, 263) + 'M-206 276H206V281H-206Z' + outline('ESTHETIC', 34, 8, 0, 316)

# ── корона по фирменному знаку: купол, раскрытые лепестки, три огонька
crown = ('<path stroke-width="5" d="M-123 94Q-52 92 0 138Q52 92 123 94"/><path stroke-width="4.6" d="M-108 126Q-46 122 0 160Q46 122 108 126"/>'
         '<path stroke-width="4" d="M-123 94L-91 170M123 94L91 170"/><path stroke-width="4.4" d="M-91 170Q0 190 91 170"/>'
         '<path stroke-width="3.6" d="M0 42L-60 138Q-73 160 -88 166M0 42L60 138Q73 160 88 166"/>'
         '<path fill="currentColor" stroke="none" d="M0 152L13 168Q0 171-13 168Z"/>'
         '<path stroke-width="3.6" d="M0 2C2 13 9 18 9 25A9 9 0 0 1-9 25C-9 18-2 13 0 2Z"/>'
         '<path stroke-width="3.2" d="M-128 64C-124 72-117 75-117 81A6 6 0 0 1-129 82C-130 76-126 72-128 64ZM128 64C124 72 117 75 117 81A6 6 0 0 0 129 82C130 76 126 72 128 64Z"/>')

# ── еловая ветка: тонкий стебель и хвоя под небольшим углом вперёд
random.seed(101); fir = []
def branch(p0, p1, p2, length, step=2.7, t0=0.0):
    P = lambda t: ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
    fir.append(f'M{p0[0]:.1f} {p0[1]:.1f}Q{p1[0]:.1f} {p1[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}')
    L = math.dist(p0, p1) / 2 + math.dist(p1, p2) / 2 + math.dist(p0, p2) / 2; n = int(L / step)
    for i in range(n + 1):
        t = t0 + (1 - t0) * i / n; x, y = P(t); a, b = P(max(0, t - .01)), P(min(1, t + .01)); ang = math.atan2(b[1] - a[1], b[0] - a[0])
        k = length * (1 - .55 * t ** 2.2) * random.uniform(.82, 1.08)
        for side in (-1, 1):
            th = ang + side * math.radians(random.uniform(34, 46) * (1 - .45 * t)); ex, ey = x + math.cos(th) * k, y + math.sin(th) * k
            mx, my = x + math.cos(th - side * .16) * k * .55, y + math.sin(th - side * .16) * k * .55
            fir.append(f'M{x:.1f} {y:.1f}Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}')
branch((345, 20), (300, 34), (247, 22), 17); branch((318, 29), (304, 56), (276, 72), 14); branch((340, 22), (332, 64), (316, 100), 15)
branch((-10, 8), (30, 26), (80, 16), 15); branch((14, 18), (24, 42), (46, 58), 12)

sub = lambda n: base64.b64encode((here / 'fonts' / n).read_bytes()).decode()
css = '\n'.join(f'@font-face{{font-family:"{f}";font-weight:{w};src:url(data:font/woff2;base64,{sub(n)}) format("woff2")}}' for f, w, n in (('Forum', 400, 'forum.woff2'), ('Ysabeau', 500, 'ysabeau-500.woff2'), ('Ysabeau', 700, 'ysabeau-700.woff2')))
# знака ₸ в этих шрифтах нет: он собран из их же буквы «Т» и второй черты
css += ''.join(f'\n@font-face{{font-family:"{f}";font-weight:{w};unicode-range:U+20B8;src:url(data:font/woff2;base64,{sub(n)}) format("woff2")}}' for f, w, n in (('Forum', 400, 'tenge.woff2'), ('Ysabeau', 500, 'tenge-ui.woff2')))
html = (here / 'index.html').read_text(encoding='utf8')
for k, v in {'/*FONTS*/': css, '/*FIR*/': ''.join(fir), '/*LOGOBOX*/': '-212 -2 424 322', '/*CROWN*/': crown, '/*LETTERS*/': letters}.items():
    assert html.count(k) == 1, k; html = html.replace(k, v)
out = here.parent / 'royal-thai-sertifikat.html'; out.write_text(html, encoding='utf8', newline='\n')
print(out.name, round(out.stat().st_size / 1024), 'КБ, ширина надписи', round(width('ROYAL THAI SPA', 56, 2)))
