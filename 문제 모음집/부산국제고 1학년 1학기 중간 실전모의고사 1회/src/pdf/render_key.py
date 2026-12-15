"""정답지(빠른 정답 + 서답형 예시 답안)만: python3 render_key.py exam.json 출력.html"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
J = os.path.dirname(D)
sys.path.insert(0, D); sys.path.insert(0, J)
os.environ.setdefault('MODE', 'a')
from render import explanation, quick, esc


def main(data_json, out_html):
    r = json.load(open(data_json))['rounds'][0]
    mc = [(e['no'], {'choices': ['-'] * 5}, e) for e in r['ex'] if not e['no'].startswith('서답형')]
    sd = [e for e in r['ex'] if e['no'].startswith('서답형')]
    body = ['<div class="u extitle"><span>1회 정답</span></div>', quick(mc)]
    for e in sd:
        lines = e['answer'].split('\n')
        body.append(f'<div class="u ex"><div class="eh"><span>[{e["no"]}]</span></div><div class="ep wr">[예시 답안]</div>'
                    + ''.join(f'<div class="ep">{esc(x)}</div>' for x in lines) + '</div>')
    css = open(f'{D}/exam.css').read() + open(f'{D}/mock.css').read() + '.qa{margin-bottom:5mm}'
    js = open(f'{D}/paginate.js').read()
    HEAD = os.environ.get('HEAD', '')
    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div id="src">{"".join(body)}</div>
<script>window.P0=0;window.HEAD="{HEAD}";window.KYO="정답";window.SUB="";window.LOGO="file://{J}/logo2.jpg";</script>
<script>{js}</script></body></html>'''
    open(out_html, 'w').write(doc)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
