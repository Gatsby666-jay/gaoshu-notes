# -*- coding: utf-8 -*-
import importlib, json, os, sys, re, base64
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# KaTeX 资源目录：优先环境变量 KATEX_DIST，其次本地 node_modules，最后兼容旧的 /tmp 路径
def _find_katex():
    cands = [os.environ.get('KATEX_DIST', ''), os.path.join(HERE, 'node_modules', 'katex', 'dist'),
             os.path.join(HERE, '..', 'node_modules', 'katex', 'dist'), '/tmp/katex_pkg/package/dist']
    for c in cands:
        if c and os.path.exists(os.path.join(c, 'katex.min.js')):
            return c
    raise SystemExit('找不到 KaTeX 资源：请先运行 `npm i katex@0.16.11`（在 site_src 下），或设置环境变量 KATEX_DIST 指向 katex/dist 目录')
KATEX = _find_katex()

MODS = ['ch5', 'ch6', 'ch7', 'ch8', 'ch9', 'ch10', 'ch11', 'ch12']
chapters = [importlib.import_module(m).CHAPTER for m in MODS]
from practice import PRACTICE
data = {
    "meta": {
        "title": "宋浩《高等数学》知识点拆解 · 定积分 → 无穷级数",
        "source": "https://www.bilibili.com/video/BV1CAxaeHEeH/",
        "from": 45, "to": 149,
        "desc": "《高等数学》全程教学视频 2.0版【宋浩老师】第 44 讲「定积分的定义」起至结课，共 105 个视频。"
    },
    "chapters": chapters,
    "practice": PRACTICE,
}

def katex_css():
    css = open(os.path.join(KATEX, 'katex.min.css'), encoding='utf-8').read()
    def repl(m):
        block = m.group(0)
        name = re.search(r'fonts/([\w\-]+)\.woff2', block)
        if not name: return block
        fn = name.group(1) + '.woff2'
        b64 = base64.b64encode(open(os.path.join(KATEX, 'fonts', fn), 'rb').read()).decode()
        return re.sub(r'src:[^}]*', 'src:url(data:font/woff2;base64,' + b64 + ') format("woff2")', block)
    return re.sub(r'@font-face\{[^}]*\}', repl, css)

def katex_js():
    a = open(os.path.join(KATEX, 'katex.min.js'), encoding='utf-8').read()
    b = open(os.path.join(KATEX, 'contrib', 'auto-render.min.js'), encoding='utf-8').read()
    return '<script>' + a.replace('</', '<\\/') + '</script>\n<script>' + b.replace('</', '<\\/') + '</script>'

tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
html = tpl.replace('/*__DATA__*/', 'const DATA = ' + js + ';')
html = html.replace('<!--__KATEX_CSS__-->', '<style>' + katex_css() + '</style>')
html = html.replace('<!--__KATEX_JS__-->', katex_js())
out = os.environ.get('OUT') or os.path.join(HERE, '..', '宋浩高数知识点拆解.html')
if not os.path.isabs(out): out = os.path.join(HERE, out)
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
secs = sum(len(c['sections']) for c in chapters)
kps = sum(len(s['kps']) for c in chapters for s in c['sections'])
fs = sum(1 for c in chapters for s in c['sections'] for k in s['kps'] if k.get('f'))
print('built', os.path.abspath(out), 'size', round(os.path.getsize(out) / 1024), 'KB', 'chapters', len(chapters), 'sections', secs, 'kps', kps, 'formulas', fs, 'practice', len(PRACTICE))
