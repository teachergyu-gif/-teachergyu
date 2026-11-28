"""요약 자료에 넣는 그림(SVG). 학원 색(남색 #29334A, 베이지 #BDA895)만 써서 흑백 인쇄에도 구분되게 그린다."""
N, B, BL, BXL, INK = '#29334A', '#BDA895', '#E6DCCF', '#F6F2EC', '#3E4A66'
F = "font-family:'NanumSquare',sans-serif"
FM = "font-family:'NanumMyeongjo',serif"


def svg(w, h, body, cls='art'):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def t(x, y, s, size=13, fill=N, w=700, anchor='middle', font=F, extra=''):
    return f'<text x="{x}" y="{y}" style="{font};font-size:{size}px;font-weight:{w};fill:{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


def arrow_defs(i='a', c=N):
    return (f'<defs><marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker></defs>')


# ---------- 작은 그림(아이콘) ----------
def rabbit(x, y, s=1, c=N):
    """앉아 있는 토끼 실루엣"""
    return (f'<g transform="translate({x},{y}) scale({s})" fill="{c}">'
            '<ellipse cx="0" cy="18" rx="17" ry="14"/><circle cx="12" cy="-2" r="10"/>'
            '<ellipse cx="7" cy="-22" rx="3.6" ry="13" transform="rotate(-12 7 -22)"/>'
            '<ellipse cx="15" cy="-21" rx="3.6" ry="13" transform="rotate(10 15 -21)"/>'
            '<circle cx="-16" cy="16" r="5"/><ellipse cx="6" cy="30" rx="8" ry="3.5"/>'
            f'<circle cx="15" cy="-4" r="1.6" fill="#fff"/></g>')


def crown(x, y, s=1, c=N):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-18 10L-20 -10L-9 0L0 -14L9 0L20 -10L18 10Z" fill="{c}"/>'
            f'<rect x="-18" y="10" width="36" height="6" rx="1.5" fill="{c}"/><circle cx="0" cy="-16" r="3" fill="{B}"/></g>')


def bolt(x, y, s=1, c=B):
    return f'<path transform="translate({x},{y}) scale({s})" d="M4 -18L-10 3H0L-5 18L11 -4H1Z" fill="{c}" stroke="{N}" stroke-width="1.2" stroke-linejoin="round"/>'


def sun(x, y, s=1):
    rays = ''.join(f'<line x1="0" y1="-13" x2="0" y2="-18" transform="rotate({a})" stroke="{N}" stroke-width="2.2" stroke-linecap="round"/>' for a in range(0, 360, 45))
    return f'<g transform="translate({x},{y}) scale({s})"><circle r="9" fill="{B}" stroke="{N}" stroke-width="1.6"/>{rays}</g>'


def scale_icon(x, y, s=1, c=N):
    """저울(재판)"""
    return (f'<g transform="translate({x},{y}) scale({s})" stroke="{c}" stroke-width="2.2" fill="none" stroke-linecap="round">'
            '<line x1="0" y1="-16" x2="0" y2="14"/><line x1="-18" y1="-10" x2="18" y2="-10"/><line x1="-9" y1="14" x2="9" y2="14"/>'
            f'<path d="M-18 -10L-24 4H-12Z" fill="{B}"/><path d="M18 -10L12 4H24Z" fill="{B}"/></g>')


def sword(x, y, s=1, c=N):
    return (f'<g transform="translate({x},{y}) rotate(35) scale({s})"><rect x="-2.5" y="-20" width="5" height="26" fill="{c}"/>'
            f'<path d="M-2.5 -20L0 -26L2.5 -20Z" fill="{c}"/><rect x="-8" y="6" width="16" height="3.5" fill="{B}"/><rect x="-2" y="9" width="4" height="9" fill="{c}"/></g>')


def mountain(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-30 14L-10 -14L2 0L12 -8L30 14Z" fill="{N}"/>'
            f'<path d="M-10 -14L-4 -6L-12 -4Z" fill="#fff" opacity=".8"/><circle cx="20" cy="-14" r="5" fill="{B}"/></g>')


def palace(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-26 -6Q0 -24 26 -6Z" fill="{N}"/><rect x="-20" y="-6" width="40" height="4" fill="{B}"/>'
            f'<rect x="-16" y="-2" width="4" height="16" fill="{N}"/><rect x="12" y="-2" width="4" height="16" fill="{N}"/>'
            f'<rect x="-4" y="2" width="8" height="12" fill="{N}"/><rect x="-24" y="14" width="48" height="4" fill="{N}"/>'
            f'<ellipse cx="-24" cy="20" rx="12" ry="4" fill="{BL}"/><ellipse cx="22" cy="20" rx="14" ry="4.5" fill="{BL}"/></g>')


def cloud(x, y, s=1, c=BL):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><circle cx="-10" cy="2" r="8"/><circle cx="2" cy="-3" r="10"/>'
            '<circle cx="13" cy="3" r="7"/><rect x="-18" y="2" width="38" height="8" rx="4"/></g>')


def person(x, y, s=1, c=N, hat=None):
    h = ''
    if hat == 'gat':      # 갓(선비)
        h = f'<ellipse cx="0" cy="-17" rx="11" ry="2.6" fill="{c}"/><rect x="-5" y="-25" width="10" height="8" rx="2" fill="{c}"/>'
    elif hat == 'cap':    # 군모
        h = f'<path d="M-8 -18Q0 -28 8 -18Z" fill="{B}"/><rect x="-10" y="-19" width="20" height="3" fill="{B}"/>'
    elif hat == 'hair':   # 쪽 찐 머리(여인)
        h = f'<circle cx="0" cy="-20" r="5" fill="{c}"/>'
    return (f'<g transform="translate({x},{y}) scale({s})">{h}<circle cx="0" cy="-10" r="7" fill="{c}"/>'
            f'<path d="M-12 14Q-12 -1 0 -1Q12 -1 12 14Z" fill="{c}"/></g>')


def swallow(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-22 -6Q-6 -2 0 4Q6 -2 22 -10Q8 4 2 10L8 22L0 14L-8 22L-2 10Q-10 2 -22 -6Z" fill="{N}"/>'
            f'<circle cx="0" cy="6" r="2" fill="{B}"/></g>')


def gourd(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="20" ry="16" fill="{BL}" stroke="{N}" stroke-width="2"/>'
            f'<path d="M-6 -9Q0 -14 6 -9" stroke="{N}" stroke-width="2" fill="none"/><path d="M0 -10Q2 -18 8 -20" stroke="{N}" stroke-width="2.4" fill="none"/>'
            f'<path d="M8 -20Q16 -24 18 -16Q12 -16 8 -20Z" fill="{N}"/><path d="M-10 4Q0 12 10 4" stroke="{B}" stroke-width="2" fill="none"/></g>')


def moon(x, y, r=14):
    return f'<g transform="translate({x},{y})"><circle r="{r}" fill="{B}"/><circle cx="{r*0.45}" cy="{-r*0.25}" r="{r*0.9}" fill="#fff"/></g>'


def bamboo(x, y, h=60, s=1):
    segs = ''.join(f'<rect x="-3" y="{-h + i*14}" width="6" height="12.5" rx="1.5" fill="{N}"/>' for i in range(int(h/14)))
    lv = f'<path d="M3 {-h+10}q14 -6 20 2q-12 0 -20 -2z" fill="{B}"/><path d="M-3 {-h+30}q-14 -6 -20 2q12 0 20 -2z" fill="{B}"/>'
    return f'<g transform="translate({x},{y}) scale({s})">{segs}{lv}</g>'


def bars(x, y, w=40, h=46):
    """옥(감옥) 창살"""
    b = ''.join(f'<line x1="{x+i*w/4}" y1="{y}" x2="{x+i*w/4}" y2="{y+h}" stroke="{N}" stroke-width="3"/>' for i in range(5))
    return f'<rect x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" fill="{BXL}" stroke="{N}" stroke-width="2"/>{b}'


# ---------- 큰 그림 ----------
def tg_banner():
    """토공전 표제 그림: 만수산의 토끼, 먹구름과 번개(뇌공), 천상 백옥경"""
    b = arrow_defs('tb', B)
    b += f'<rect width="700" height="120" rx="10" fill="{N}"/>'
    b += f'<path d="M0 120L0 86L60 52L110 80L170 40L250 96L300 120Z" fill="{INK}"/>'
    b += rabbit(150, 62, 1.0, B)
    b += cloud(330, 34, 1.5, '#5b6680') + cloud(372, 28, 1.2, '#5b6680') + bolt(352, 72, 1.1)
    b += f'<path d="M380 80Q450 30 520 52" stroke="{B}" stroke-width="2" stroke-dasharray="5 5" fill="none" marker-end="url(#tb)"/>'
    b += cloud(600, 86, 2.4, '#4a5571') + palace(600, 54, 1.25).replace(N, B).replace(BL, '#5b6680')
    b += t(150, 112, '만수산', 12, B) + t(600, 112, '천상 백옥경', 12, B) + t(352, 112, '뇌공(천둥·번개의 신)', 11, BL, 400)
    return svg(700, 120, b, 'art banner')


def tg_route():
    """공간 이동"""
    b = arrow_defs('tr')
    xs = [70, 250, 450, 630]
    lab = [('만수산', '태평한 생활·다짐'), ('남천문 밖', '뇌공에게 잡혀 감'), ('천상 백옥경', '옥황 앞 송사(재판)'), ('만수산', '판결 후 돌아감')]
    icons = [mountain(xs[0], 34, .9), bolt(xs[1], 34, 1.3), palace(xs[2], 32, 1.0), mountain(xs[3], 34, .9)]
    for i, x in enumerate(xs):
        b += f'<circle cx="{x}" cy="34" r="30" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + icons[i]
        b += t(x, 84, lab[i][0], 13.5) + t(x, 102, lab[i][1], 11.5, INK, 400)
    for a, c, s in ((0, 1, '“잠깐 사이에”'), (1, 2, ''), (2, 3, '뇌공이 압령')):
        b += f'<line x1="{xs[a]+36}" y1="34" x2="{xs[c]-36}" y2="34" stroke="{N}" stroke-width="2" marker-end="url(#tr)"/>'
        if s: b += t((xs[a]+xs[c])/2, 24, s, 11, INK, 400)
    b += t(350, 128, '→ 비현실적 공간 이동: 지상(만수산) ↔ 천상(백옥경)', 12, N, 700)
    return svg(700, 136, b)


def tg_trial():
    """옥황 앞 송사의 구도"""
    b = arrow_defs('tt') + arrow_defs('tt2', B)
    # 옥황
    b += f'<rect x="225" y="6" width="250" height="62" rx="8" fill="{N}"/>' + scale_icon(258, 37, .95, B)
    b += t(372, 31, '옥황(상제) — 재판관', 13.5, '#fff') + t(372, 52, '생사는 천명 → 토끼를 풀어 줌', 11.5, BL, 400)
    # 일광노
    b += f'<rect x="250" y="96" width="210" height="50" rx="8" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + sun(276, 121, .85)
    b += t(368, 116, '일광노', 13) + t(368, 135, '“강자를 누르고 약자를 도와”', 10.5, INK, 400)
    # 용왕
    b += f'<rect x="10" y="150" width="215" height="96" rx="8" fill="#fff" stroke="{N}" stroke-width="2"/>' + crown(46, 186, .9)
    b += t(130, 178, '용왕(광연) · 원고', 13.5) + t(130, 198, '사해의 우두머리라는 지위', 11, INK, 400, extra='')
    b += t(130, 215, '+ 위중한 병을 내세움', 11, INK, 400) + t(118, 236, '“작은 것을 가지고 큰 것을 바꾼”', 10.5, N, 700, font=FM)
    # 토끼
    b += f'<rect x="475" y="150" width="215" height="96" rx="8" fill="#fff" stroke="{N}" stroke-width="2"/>' + rabbit(512, 196, .75)
    b += t(600, 178, '토끼 · 피고', 13.5) + t(600, 198, '세상에 해를 끼친 적 없음', 11, INK, 400)
    b += t(600, 215, '+ 생명에 대소·귀천 없음', 11, INK, 400) + t(600, 236, '“어찌 대소가 있겠습니까?”', 11, N, 700, font=FM)
    # 화살표
    b += f'<line x1="372" y1="96" x2="372" y2="72" stroke="{N}" stroke-width="2" marker-end="url(#tt)"/>' + t(398, 88, '의견', 10, INK, 400)
    b += f'<path d="M460 124Q530 124 566 146" stroke="{B}" stroke-width="2.4" fill="none" marker-end="url(#tt2)"/>' + t(520, 116, '지지', 11, B)
    b += f'<line x1="225" y1="198" x2="475" y2="198" stroke="{N}" stroke-width="2.4" stroke-dasharray="7 5" marker-start="url(#tt)" marker-end="url(#tt)"/>'
    b += t(350, 216, '핵심 갈등', 12) + t(350, 232, '병을 고치려는 용왕 ↔ 생명을 지키려는 토끼', 10.5, INK, 400)
    # 판결 후
    b += f'<rect x="10" y="262" width="680" height="44" rx="8" fill="{BXL}"/>' + sword(36, 284, .7)
    b += t(60, 280, '판결 후: 용왕이 적혼공에게 문 밖에서 기다렸다가 토끼를 죽이라고 명령 → 뇌공의 위세에 눌려 실패', 12, N, 700, 'start')
    b += t(60, 298, '→ “하늘이 망해놓은 화이니” 탄식하며 통곡  ·  강자의 이기적 욕망 실패 = 주제 강조 (옥황과의 새 갈등 예고 ✕)', 11, INK, 400, 'start')
    return svg(700, 312, b)


def ch_banner():
    """춘향전 표제 그림: 옥 창살 너머 달, 소상강 대나무(소상반죽)"""
    b = f'<rect width="700" height="120" rx="10" fill="{N}"/>'
    b += moon(560, 40, 22).replace('fill="#fff"', f'fill="{N}"')
    b += ''.join(bamboo(x, 118, h, .95).replace(N, '#5b6680') for x, h in ((470, 96), (500, 80), (640, 100), (668, 70)))
    b += f'<path d="M300 104Q420 92 700 108L700 120L300 120Z" fill="{INK}"/>'
    b += f'<rect x="60" y="22" width="120" height="82" rx="4" fill="{INK}" stroke="{B}" stroke-width="2"/>'
    b += ''.join(f'<line x1="{60+i*20}" y1="22" x2="{60+i*20}" y2="104" stroke="{B}" stroke-width="3"/>' for i in range(1, 6))
    b += person(120, 86, 1.1, BL, 'hair')
    b += t(120, 116, '옥중(현실)', 11.5, B) + t(560, 112, '소상강 황릉묘(꿈)', 11.5, B)
    b += f'<path d="M190 60Q300 10 420 50" stroke="{B}" stroke-width="2" stroke-dasharray="5 5" fill="none"/>' + t(305, 26, '입몽 → 꿈속 여행', 11.5, BL, 400)
    return svg(700, 120, b, 'art banner')


def ch_dream():
    """현실-꿈-현실 구조와 서울 장면의 교차"""
    b = arrow_defs('cd')
    b += f'<rect x="0" y="0" width="700" height="150" rx="8" fill="{BXL}"/>' + t(16, 22, '남원 옥중 · 춘향', 12.5, N, 800, 'start')
    boxes = [(20, '현실', '매 맞고 큰칼 쓴 채 옥에 갇힘', '춘향 어미·향단의 탄식'),
             (250, '꿈(황릉묘)', '아황·여영 부인의 부름', '전생 밝힘 · 재회 예언'),
             (480, '현실', '“내가 죽을 꿈이로다”', '벌레·귀신 소리 속 옥중 고통')]
    for x, h, l1, l2 in boxes:
        fill = N if h.startswith('꿈') else '#fff'
        tc = '#fff' if h.startswith('꿈') else N
        sc = BL if h.startswith('꿈') else INK
        b += f'<rect x="{x}" y="34" width="200" height="74" rx="8" fill="{fill}" stroke="{N}" stroke-width="2"/>'
        b += t(x+100, 56, h, 13.5, tc) + t(x+100, 77, l1, 11, sc, 400) + t(x+100, 95, l2, 11, sc, 400)
    b += f'<line x1="222" y1="71" x2="248" y2="71" stroke="{N}" stroke-width="2" marker-end="url(#cd)"/>' + t(235, 126, '입몽', 11, INK, 400)
    b += f'<line x1="452" y1="71" x2="478" y2="71" stroke="{N}" stroke-width="2" marker-end="url(#cd)"/>' + t(465, 126, '각몽', 11, INK, 400)
    b += t(235, 142, '“우연히 잠이 드니”', 10, INK, 400, font=FM) + t(465, 142, '“발을 잘못 디뎌 깨달으니”', 10, INK, 400, font=FM)
    # 서울
    b += f'<rect x="0" y="162" width="700" height="78" rx="8" fill="#fff" stroke="{B}" stroke-width="2"/>' + t(16, 184, '서울 · 이 도령', 12.5, N, 800, 'start')
    steps = [(150, '밤낮 공부 → 글솜씨 당대 제일'), (380, '태평과 응시 · 글제 ‘강구문동요’'), (590, '가장 먼저 글 내고 급제')]
    for x, s in steps:
        b += f'<rect x="{x-105}" y="194" width="210" height="34" rx="17" fill="{BL}"/>' + t(x, 216, s, 11.5)
    b += f'<line x1="257" y1="211" x2="273" y2="211" stroke="{N}" stroke-width="2" marker-end="url(#cd)"/><line x1="487" y1="211" x2="483" y2="211" stroke="{N}" stroke-width="2" marker-end="url(#cd)"/>'
    b += t(350, 258, '비장한 옥중 장면과 급제 장면을 교차 → 서사적 긴장감과 기대감(재회·상황 반전 예고)', 12, N, 700)
    return svg(700, 266, b)


def ch_map():
    """꿈속 여정(중국 명승지 열거)"""
    b = arrow_defs('cm')
    b += f'<rect width="700" height="170" rx="8" fill="#fff" stroke="{BL}" stroke-width="2"/>'
    b += f'<path d="M20 150C120 120 140 60 250 70S420 140 520 100S640 40 690 30" stroke="{BL}" stroke-width="16" fill="none" stroke-linecap="round"/>'
    pts = [(40, 140, '석두성', 'b'), (115, 112, '한산사', 't'), (185, 80, '봉황대', 'b'), (250, 70, '동정호·팽려호', 't'),
           (330, 92, '적벽강', 'b'), (405, 122, '악양루', 't'), (480, 110, '군산', 'b'), (560, 82, '소상강', 't'), (650, 40, '황릉묘', 'b')]
    for i, (x, y, s, pos) in enumerate(pts):
        last = i == len(pts) - 1
        b += f'<circle cx="{x}" cy="{y}" r="{10 if last else 6.5}" fill="{N if last else B}" stroke="{N}" stroke-width="2"/>'
        b += t(x, y - 14 if pos == 't' else y + 24, s, 12 if not last else 13.5, N, 800 if last else 700)
    b += bamboo(600, 160, 44, .7) + bamboo(618, 160, 34, .7)
    b += t(20, 24, '꿈속 여정 — 봉황 부채를 부치자 몸이 공중에 떠올라 순식간에 이동', 12, N, 800, 'start')
    b += t(20, 42, '중국 명승지를 차례로 열거 = 판소리 사설 특유의 장면 확장과 4음보 율격', 11, INK, 400, 'start')
    return svg(700, 170, b)


def ch_past():
    """전생-현생 대응"""
    b = arrow_defs('cp')
    b += f'<rect x="0" y="0" width="330" height="110" rx="8" fill="{N}"/>' + t(165, 24, '전생(천상)', 13, B)
    b += f'<rect x="370" y="0" width="330" height="110" rx="8" fill="{BXL}" stroke="{N}" stroke-width="2"/>' + t(535, 24, '현생(인간 세상)', 13)
    b += t(165, 58, '운화 부인 시녀', 14, '#fff') + t(165, 90, '장경성', 14, '#fff')
    b += t(535, 58, '춘향', 14) + t(535, 90, '이 도령', 14)
    for y in (54, 86):
        b += f'<line x1="280" y1="{y}" x2="430" y2="{y}" stroke="{B}" stroke-width="2.4" marker-end="url(#cp)"/>'
    b += t(350, 74, '귀양', 11.5, N, 700)
    b += f'<rect x="0" y="122" width="700" height="34" rx="17" fill="{BL}"/>'
    b += t(350, 144, '“머지않아 장경성을 다시 만나 부귀영화를 누릴 것” → 꿈(전기적 장치)으로 춘향의 앞날 암시 · 재회 예언', 12, N, 700)
    return svg(700, 160, b)


def hb_banner():
    """흥보전 표제 그림: 제비와 박"""
    b = f'<rect width="700" height="120" rx="10" fill="{N}"/>'
    b += f'<path d="M0 120L0 96Q120 80 260 96T700 92L700 120Z" fill="{INK}"/>'
    b += f'<path d="M80 92L80 54L140 30L200 54L200 92Z" fill="{INK}" stroke="{B}" stroke-width="2"/><path d="M68 58L140 22L212 58" stroke="{B}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    b += f'<path d="M150 30Q230 10 300 40Q360 70 420 62" stroke="#7d8aa6" stroke-width="2.4" fill="none"/>'
    b += ''.join(gourd(x, y, s).replace(BL, B) for x, y, s in ((300, 56, 1.0), (380, 74, .8)))
    b += swallow(540, 44, 1.6).replace(f'fill="{N}"', f'fill="{B}"', 1)
    b += t(140, 112, '흥보네 초가', 11.5, B) + t(340, 112, '박씨 → 금은보화', 11.5, B) + t(540, 112, '다리 고쳐 준 제비', 11.5, B)
    return svg(700, 120, b, 'art banner')


def hb_origin():
    b = arrow_defs('ho')
    items = [('근원 설화', '방이 설화 · 박타는 처녀 설화'), ('판소리', '「흥보가」'), ('판소리계 소설', '「흥보전」')]
    for i, (h, s) in enumerate(items):
        x = 20 + i * 235
        b += f'<rect x="{x}" y="4" width="190" height="64" rx="8" fill="{N if i == 2 else "#fff"}" stroke="{N}" stroke-width="2"/>'
        b += t(x+95, 30, h, 13.5, B if i == 2 else N) + t(x+95, 52, s, 11.5, '#fff' if i == 2 else INK, 400)
        if i < 2:
            b += f'<line x1="{x+196}" y1="36" x2="{x+229}" y2="36" stroke="{N}" stroke-width="2.4" marker-end="url(#ho)"/>'
    return svg(700, 72, b)


def house(x, y, w, h, who='', note=''):
    return (f'<g><path d="M{x-6} {y}L{x+w/2} {y-h*0.45}L{x+w+6} {y}Z" fill="{N}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{BXL}" stroke="{N}" stroke-width="2"/>'
            f'{who}</g>')


def hb_poverty():
    """가난 자랑 세 사람 — 집 크기·끼니로 과장"""
    b = ''
    cards = [
        (0, '인물 1', '벼룩조차 앉을 데 없는 집', '삼십 일에 아홉 끼니도 못 먹음(삼순구식)'),
        (235, '인물 2', '팔 년 동안 쓰지 않은 사발', '쥐도 주워 먹을 밥알이 없음'),
        (470, '인물 3 · 김딱직', '상투는 울 밖, 궁둥이는 담 밖', '연기 나지 않은 지 삼 년째'),
    ]
    for x, h, l1, l2 in cards:
        b += f'<rect x="{x}" y="0" width="230" height="200" rx="10" fill="#fff" stroke="{N}" stroke-width="2"/>'
        b += f'<rect x="{x}" y="0" width="230" height="30" rx="10" fill="{N}"/><rect x="{x}" y="20" width="230" height="10" fill="{N}"/>'
        b += t(x+115, 21, h, 13, B)
        b += t(x+115, 168, l1, 11.5, N, 700) + t(x+115, 186, l2, 11, INK, 400)
    # 그림 1: 아주 작은 집 + 벼룩
    b += house(95, 100, 40, 40) + f'<circle cx="115" cy="122" r="2.6" fill="{N}"/>' + t(150, 92, '벼룩?', 10, INK, 400, 'start')
    b += t(115, 150, '“앉을 데 없고”', 10, INK, 400, font=FM)
    # 그림 2: 사발과 쥐
    b += (f'<path d="M300 112Q350 150 400 112Z" fill="{BL}" stroke="{N}" stroke-width="2"/><ellipse cx="350" cy="112" rx="50" ry="6" fill="#fff" stroke="{N}" stroke-width="2"/>'
          f'<path d="M335 94l3 -6 3 6M348 92l3 -6 3 6M361 94l3 -6 3 6" stroke="{B}" stroke-width="1.6" fill="none"/>'
          f'<g transform="translate(400,138)"><ellipse rx="13" ry="7" fill="{N}"/><circle cx="-12" cy="-3" r="4" fill="{N}"/><path d="M13 0q12 4 18 -6" stroke="{N}" stroke-width="1.6" fill="none"/></g>')
    b += t(350, 150, '사발엔 먼지만', 10, INK, 400, font=FM)
    # 그림 3: 좁은 집에 누운 부부 — 상투·궁둥이가 밖으로
    b += house(545, 96, 80, 34)
    b += f'<rect x="551" y="108" width="68" height="12" rx="6" fill="{B}"/><circle cx="541" cy="113" r="6" fill="{N}"/><path d="M535 108l-6 -8" stroke="{N}" stroke-width="3"/>'
    b += f'<ellipse cx="630" cy="114" rx="8" ry="6" fill="{N}"/>' + t(522, 92, '상투', 10, INK, 400) + t(642, 98, '궁둥이', 10, INK, 400)
    b += t(585, 150, '집이 좁다는 과장', 10, INK, 400, font=FM)
    return svg(700, 204, b)


def mb_power():
    """미스터 방: 권력의 위계와 이중적 태도(위로는 굽신, 아래로는 허세)"""
    b = arrow_defs('mp') + arrow_defs('mp2', B)
    b += f'<path d="M350 8L412 64L288 64Z" fill="{N}"/>' + t(350, 44, 'S 소위', 13, B) + t(350, 58, '미군 장교', 9.5, BL, 400)
    b += f'<path d="M284 68L416 68L464 134L236 134Z" fill="{INK}"/>' + t(350, 98, '미스터 방(방삼복)', 14, '#fff') + t(350, 120, '신기료장수 → 미군 통역으로 권세', 11, BL, 400)
    b += f'<path d="M232 138L468 138L518 204L182 204Z" fill="{BL}"/>' + t(350, 166, '백 주사', 14) + t(350, 188, '친일 · 재산 잃음 → 되찾기에만 급급', 11, INK, 400)
    # 왼쪽: 윗사람에게 굽신
    b += f'<line x1="166" y1="200" x2="166" y2="16" stroke="{N}" stroke-width="2.4" marker-end="url(#mp)"/>'
    b += t(0, 20, '윗사람에게는 굽신', 12.5, N, 800, 'start')
    b += t(0, 62, '미스터 방 → S 소위', 11.5, N, 700, 'start') + t(0, 80, '허둥지둥 손바닥 비빔', 11, INK, 400, 'start')
    b += t(0, 150, '백 주사 → 미스터 방', 11.5, N, 700, 'start') + t(0, 168, '굽신거리며 청탁', 11, INK, 400, 'start')
    # 오른쪽: 아랫사람에게 허세
    b += f'<line x1="534" y1="16" x2="534" y2="200" stroke="{B}" stroke-width="2.4" marker-end="url(#mp2)"/>'
    b += t(700, 20, '아랫사람에게는 허세', 12.5, N, 800, 'end')
    b += t(700, 62, 'S 소위 → 미스터 방', 11.5, N, 700, 'end') + t(700, 80, '어퍼컷 한 대', 11, INK, 400, 'end')
    b += t(700, 150, '미스터 방 → 백 주사', 11.5, N, 700, 'end') + t(700, 168, '허세·거드름(“내 말 한마디면”)', 11, INK, 400, 'end')
    b += t(350, 230, '백 주사 앞에서는 허세, 미군 앞에서는 굽신 = 미스터 방의 이중적 모습 → 권력에 기대는 인간상 풍자', 12, N, 800)
    return svg(700, 238, b)


def mb_scene():
    """양칫물 장면: 과장(백절 폭포)과 반전"""
    b = arrow_defs('ms')
    steps = [('허세', '“엠피가 백 명이구 천 명이구…”', '백 주사 앞에서 권세 과시'),
             ('양칫물', '노대 아래로 아낌없이 쫙', '“그 순간”이 공교롭게 일치'),
             ('백절 폭포', 'S 소위의 얼굴 정통에 좌르르', '과장된 비유 → 웃음'),
             ('어퍼컷', '“상놈의 자식!”', '권세를 잃게 될 것을 암시')]
    for i, (h, l1, l2) in enumerate(steps):
        x = 4 + i * 176
        b += f'<rect x="{x}" y="4" width="160" height="92" rx="8" fill="{N if i == 2 else "#fff"}" stroke="{N}" stroke-width="2"/>'
        b += t(x+80, 28, h, 13.5, B if i == 2 else N) + t(x+80, 52, l1, 10.5, '#fff' if i == 2 else N, 700, font=FM) + t(x+80, 74, l2, 10.5, BL if i == 2 else INK, 400)
        if i < 3:
            b += f'<line x1="{x+162}" y1="50" x2="{x+174}" y2="50" stroke="{N}" stroke-width="2" marker-end="url(#ms)"/>'
    # 폭포 물결
    b += ''.join(f'<path d="M{392+k*10} 84q4 6 0 10" stroke="{B}" stroke-width="1.6" fill="none"/>' for k in range(9))
    return svg(700, 100, b)


def hs_concept():
    """해학과 풍자"""
    b = f'<rect x="0" y="0" width="342" height="116" rx="10" fill="{BXL}" stroke="{B}" stroke-width="2"/>'
    b += f'<rect x="358" y="0" width="342" height="116" rx="10" fill="{N}"/>'
    b += f'<circle cx="40" cy="40" r="20" fill="{B}"/><path d="M30 44q10 10 20 0" stroke="{N}" stroke-width="2.4" fill="none"/><circle cx="33" cy="34" r="2.2" fill="{N}"/><circle cx="47" cy="34" r="2.2" fill="{N}"/>'
    b += t(72, 34, '해학', 16, N, 800, 'start') + t(72, 54, '대상을 감싸는 너그러운 웃음', 11.5, INK, 400, 'start')
    b += t(20, 82, '고통스러운 처지를 과장·익살로 표현', 11.5, N, 700, 'start') + t(20, 102, '예) 흥보네 자식들의 허황된 요구, 가난 자랑', 11, INK, 400, 'start')
    b += f'<circle cx="398" cy="40" r="20" fill="{B}"/><path d="M388 48q10 -6 20 0" stroke="{N}" stroke-width="2.4" fill="none"/><path d="M386 32l8 3M410 32l-8 3" stroke="{N}" stroke-width="2.2"/>'
    b += t(430, 34, '풍자', 16, B, 800, 'start') + t(430, 54, '대상의 부정적 면을 비꼬는 웃음', 11.5, BL, 400, 'start')
    b += t(378, 82, '비판 대상을 우스꽝스럽게 그려 비판', 11.5, '#fff', 700, 'start') + t(378, 102, '예) 놀보의 심술(오장칠보), 미스터 방의 허세', 11, BL, 400, 'start')
    return svg(700, 116, b)


def icon_card(kind):
    """표지·목차용 작품 아이콘"""
    if kind == 'tg':
        return svg(80, 80, f'<circle cx="40" cy="40" r="38" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + rabbit(36, 40, .95), 'ico')
    if kind == 'ch':
        return svg(80, 80, f'<circle cx="40" cy="40" r="38" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + moon(52, 26, 10) + bamboo(30, 70, 50, .8) + bamboo(44, 70, 40, .8), 'ico')
    if kind == 'hb':
        return svg(80, 80, f'<circle cx="40" cy="40" r="38" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + gourd(36, 46, .9) + swallow(56, 22, .55), 'ico')
    return svg(80, 80, f'<circle cx="40" cy="40" r="38" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + person(40, 48, 1.3, N, 'cap') + bolt(60, 26, .55), 'ico')
