"""고2 교육청 기출 주간지 48회: 문제집·해설지 PDF 만들기
순서: ext_q.py(문제지 → units) · ext_h.py(해설 → hunits) · alloc.py(→ issues.json) 후 이 파일 실행"""
import os, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H)
T = '고2 교육청 기출 주간지'
with tempfile.TemporaryDirectory() as t:
    for mode, name, cover in (('q', f'{T} (문제).pdf', T), ('a', f'{T} (정답 및 해설).pdf', f'{T} 정답 및 해설')):
        subprocess.run(['python3', '-W', 'ignore', f'{H}/cover.py', f'{t}/c.pdf', cover], check=True)
        subprocess.run(['python3', '-W', 'ignore', f'{H}/compose.py', f'{H}/issues.json', os.path.join(OUT, name)],
                       check=True, env=dict(os.environ, MODE=mode, COVER=f'{t}/c.pdf'))
