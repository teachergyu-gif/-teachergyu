"""문제 파트를 회차별로 동시에 짜고(프로세스 4개) 하나로 합침.
  python3 -I tools/par.py out/q.pdf            → 15회 모두 다시 짬
  python3 -I tools/par.py out/q.pdf 4,10       → 4회차, 10회차만 다시 짜고 나머지는 out/parts/ 의 이전 결과를 씀
회차는 저마다 새 쪽에서 시작하므로 따로 짜도 결과가 같음. 1회차는 목차 쪽과 함께(2쪽부터),
2회차부터는 짝수 쪽에서 시작(앞 회차가 홀수 쪽에서 끝나면 MEMO 쪽을 넣음). 쪽 번호는 합칠 때 다시 씀.
출력: compose.py와 같은 out/q.pdf(+ .json, .pieces.json, .fill.json)"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
M = '/tmp/claude-0/s/210105667323/scratchpad/mg/'
PD = M + 'out/parts/'
NR = 15

def part_path(n): return f'{PD}r{n}.pdf'

def run(n):
    t = time.time()
    cmd = ['python3', '-I', M + 'tools/compose.py', part_path(n), str(n)] + ([] if n == 1 else ['--part'])
    r = subprocess.run(cmd, capture_output=True, text=True, errors='replace')
    open(f'{PD}r{n}.log', 'w').write(r.stdout + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(f'{n}회차 실패:\n' + r.stderr[-2000:])
    return n, round(time.time() - t)

def main():
    out_path = sys.argv[1]
    os.makedirs(PD, exist_ok=True)
    todo = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(range(1, NR + 1))
    todo += [n for n in range(1, NR + 1) if not os.path.exists(part_path(n) + '.json') and n not in todo]
    todo.sort(key=lambda n: -os.path.getsize(part_path(n)) if os.path.exists(part_path(n)) else 0)
    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        for n, sec in ex.map(run, todo): print(f'{n}회차 {sec}초', flush=True)
    merge(out_path)
    print('total', round(time.time() - t0), '초')

def merge(out_path):
    sys.path.insert(0, M + 'tools')
    import pymupdf as fitz
    import compose as C_
    out = fitz.open(); meta = []; pieces = []; fills = []
    for n in range(1, NR + 1):
        CV = C_.COVER      # 표지가 1쪽: 쪽 번호 = 문서 안 순서 + CV
        if n > 1 and (len(out) + CV + 1) % 2 == 1:     # 2회차부터는 짝수 쪽에서 시작
            c = C_.Composer(off=len(out) + CV); c.memo_page(); c.flush(); out.insert_pdf(c.out)
        off = 0 if n == 1 else len(out)
        d = fitz.open(part_path(n)); out.insert_pdf(d)
        if n > 1:
            for k in range(len(d)):
                renumber(fitz, C_, out[off + k], off + k + 1 + CV)
        for m in json.load(open(part_path(n) + '.json')):
            a = 0 if n == 1 else off + CV - 1     # 조각 파일은 2쪽부터 번호
            m['pages'] = [m['pages'][0] + a, m['pages'][1] + a]; meta.append(m)
        pieces += [[p[0] + off] + p[1:] for p in json.load(open(part_path(n) + '.pieces.json'))]
        fills += [[f[0] + off] + f[1:] for f in json.load(open(part_path(n) + '.fill.json'))]
    out.save(out_path, garbage=3, deflate=True)
    json.dump(meta, open(out_path + '.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(pieces, open(out_path + '.pieces.json', 'w'))
    json.dump(fills, open(out_path + '.fill.json', 'w'))
    print('pages', len(out), [(m['no'], m['pages']) for m in meta])
    for n in range(1, NR + 1):
        for l in open(f'{PD}r{n}.log'):
            if l.startswith(('fit', 'hang')): print(n, l.strip()[:300])

def renumber(fitz, C_, p, n):
    """쪽 번호 다시 쓰기(compose.new_page와 같은 자리·글꼴)"""
    tw = fitz.TextWriter(p.rect)
    s = str(n); w = C_.FONT_NUM.text_length(s, 33)
    if n % 2 == 0:
        p.draw_rect(fitz.Rect(40, 40, 120, 84.2), color=None, fill=(1, 1, 1)); tw.append((51.1, 76.5), s, font=C_.FONT_NUM, fontsize=33)
    else:
        p.draw_rect(fitz.Rect(650, 40, 735, 84.2), color=None, fill=(1, 1, 1)); tw.append((720 - w, 76.5), s, font=C_.FONT_NUM, fontsize=33)
    tw.write_text(p)

if __name__ == '__main__':
    main()
