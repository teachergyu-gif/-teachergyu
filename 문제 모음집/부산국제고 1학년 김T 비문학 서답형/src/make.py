"""문제 은행 PDF 만들기: 1쪽 목차(최근 교재와 같은 디자인) + 2쪽부터 작품별 문제 → 빠른 정답·정답 및 해설.
1) render.py(A3 문제 은행 양식, 쪽 번호 2부터) → print.js → A4로 줄임(2주차 교재 합본과 같은 배율·자리)
2) 머리말 문구·꼬리말 교재 이름·쪽 상자(쪽/전체 쪽수)를 2쪽부터
3) 1쪽 목차: 작품별 문제·해설 시작 쪽을 PDF에서 찾아 채움
사용: python3 make.py [데이터폴더]   (NODE_PATH에 playwright-core)"""
import os, sys, subprocess, tempfile
from pypdf import PdfReader, PdfWriter, Transformation

H = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('DATA', H + '/data/qb.json')
TITLE = '부산국제고 1학년 김T 통합 비문학 서답형 15제'
FOOT = TITLE

PARTS = [('문제', '청운고 2학년 기말고사 모의고사 3회')]


def run(*a, **kw):
    subprocess.run(list(a), check=True, **kw)


def a4(p):
    k = 841 / 1191.12
    p.add_transformation(Transformation().scale(k, k).translate((595 - 841.92 * k) / 2, 0))
    for b in (p.mediabox, p.cropbox):
        b.lower_left = (0, 0); b.upper_right = (595, 841)
    return p


OD = os.environ.get('OUTDIR', os.path.join(H, '..'))
out = os.path.join(OD, f'{TITLE} (지문·문제·정답 및 해설).pdf')   # 지문·문제·해설 한 파일(사용자 지정)
with tempfile.TemporaryDirectory() as t:
    w = PdfWriter()
    for mode in ('q', 'a'):
        run('python3', '-I', f'{H}/pdf/render.py', DATA, f'{t}/{mode}.html', env=dict(os.environ, START_PAGE=str(len(w.pages) + 1), MODE=mode, HEAD=TITLE))
        run('node', f'{H}/pdf/print.js', f'{t}/{mode}.html', f'{t}/{mode}.pdf', f'{H}/pdf/balanced.json')
        for p in PdfReader(f'{t}/{mode}.pdf').pages:
            w.add_page(a4(p))
    w.write(f'{t}/m0.pdf')
    total = len(w.pages)
    run('python3', '-I', f'{H}/footer_box.py', f'{t}/m0.pdf', out, str(total), '0', '')
    print('ok', out, total, 'pages')
