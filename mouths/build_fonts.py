"""Cut the poster fonts down to the letters this video uses and write fonts/fonts.css.
Needs the @fontsource packages and vazirmatn from npm (all SIL Open Font License): python3 build_fonts.py <node_modules>"""
import json, subprocess, sys
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
NM = Path(sys.argv[1]); HERE = Path(__file__).parent; OUT = HERE / 'fonts'
langs = json.loads(subprocess.check_output(['node', '-e', f"console.log(JSON.stringify(require('{HERE}/langs.js').LANGS))"]))
FAM = {'zh': 'noto-sans-sc', 'ja': 'noto-sans-jp', 'ko': 'noto-sans-kr', 'th': 'noto-sans-thai', 'he': 'noto-sans-hebrew', 'hi': 'noto-sans-devanagari',
       'mr': 'noto-sans-devanagari', 'bn': 'noto-sans-bengali', 'pa': 'noto-sans-gurmukhi', 'ta': 'noto-sans-tamil', 'te': 'noto-sans-telugu',
       'gu': 'noto-sans-gujarati', 'kn': 'noto-sans-kannada', 'ml': 'noto-sans-malayalam'}
need = {}
for l in langs:
    if l['code'] in ('ar', 'ur'): continue
    need.setdefault(FAM.get(l['code'], 'fira-sans-extra-condensed'), set()).update(ord(c) for c in l['name'])
css = []
for fam, chars in need.items():
    left = set(chars); n = 0
    for f in sorted((NM / '@fontsource' / fam / 'files').glob('*-900-normal.woff2')):
        font = TTFont(f); have = left & set(font.getBestCmap())
        if not have: continue
        o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
        s = subset.Subsetter(o); s.populate(unicodes=have | ({0x200d, 0x200c, 0x25cc} & set(font.getBestCmap()))); s.subset(font)
        name = f'{fam}-{n}.woff2'; subset.save_font(font, OUT / name, o); n += 1; left -= have
        css.append(f"@font-face{{font-family:'Poster';font-weight:900;src:url({name});unicode-range:{','.join('U+%04X' % c for c in sorted(have))}}}")
    if left: sys.exit(f'{fam}: no glyph for {[chr(c) for c in left]}')
font = TTFont(NM / 'vazirmatn/fonts/webfonts/Vazirmatn-Black.woff2'); font.flavor = 'woff2'; font.save(OUT / 'Vazirmatn-Black.woff2')
css.append("@font-face{font-family:'VazirBlack';font-weight:900;src:url(Vazirmatn-Black.woff2)}")
(OUT / 'fonts.css').write_text('\n'.join(css) + '\n')
