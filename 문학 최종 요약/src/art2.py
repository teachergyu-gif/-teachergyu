"""추가 그림: 「미스터 방」 웃음 장면 만화, 「탄궁가」, 「흰 바람벽이 있어」"""
from art import N, B, BL, BXL, INK, F, FM, svg, t, arrow_defs, person, moon, gourd, crown

W = '#fff'


def panel(x, y, w, h, no, title, dark=False):
    fill = N if dark else W
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{N}" stroke-width="2"/>'
            f'<circle cx="{x+14}" cy="{y+14}" r="10" fill="{B}"/>' + t(x+14, y+18.5, no, 11, N, 800) +
            t(x+30, y+19, title, 12.5, B if dark else N, 800, 'start'))


def bubble(x, y, w, h, s, tx, ty, size=10.5, font=FM):
    """말풍선(꼬리는 tx,ty 쪽)"""
    cx, cy = x + w / 2, y + h
    return (f'<path d="M{x+8} {y}H{x+w-8}Q{x+w} {y} {x+w} {y+8}V{y+h-8}Q{x+w} {y+h} {x+w-8} {y+h}H{cx+8}L{tx} {ty}L{cx-6} {y+h}H{x+8}Q{x} {y+h} {x} {y+h-8}V{y+8}Q{x} {y} {x+8} {y}Z" fill="{W}" stroke="{N}" stroke-width="1.6"/>'
            + t(x + w / 2, y + h / 2 + 4, s, size, N, 700, font=font))


def man(x, y, s=1, c=N, hat=None, arm=None):
    """팔이 있는 사람: arm = 'up'(손짓), 'bow'(굽신), 'punch'"""
    g = person(x, y, s, c, hat)
    if arm == 'up':
        g += f'<path d="M{x+9*s} {y+2*s}L{x+20*s} {y-10*s}" stroke="{c}" stroke-width="{4*s}" stroke-linecap="round"/>'
    elif arm == 'bow':
        g += f'<path d="M{x+8*s} {y+4*s}L{x+16*s} {y-2*s}M{x+8*s} {y+6*s}L{x+16*s} {y}" stroke="{c}" stroke-width="{3*s}" stroke-linecap="round"/>'
    elif arm == 'punch':
        g += f'<path d="M{x+9*s} {y+2*s}L{x+24*s} {y-8*s}" stroke="{c}" stroke-width="{4.5*s}" stroke-linecap="round"/><circle cx="{x+26*s}" cy="{y-9*s}" r="{4.5*s}" fill="{c}"/>'
    return g


def star(x, y, r=10, c=B):
    import math
    pts = ' '.join(f'{x + (r if i % 2 == 0 else r*0.45) * math.cos(math.pi * i / 5 - math.pi / 2):.1f},{y + (r if i % 2 == 0 else r*0.45) * math.sin(math.pi * i / 5 - math.pi / 2):.1f}' for i in range(10))
    return f'<polygon points="{pts}" fill="{c}" stroke="{N}" stroke-width="1.2"/>'


# ---------- 미스터 방: 웃음 유발 장면(네 칸 만화) ----------
def mb_comic():
    b = arrow_defs('mc')
    W_, H_ = 168, 178
    xs = [0, 177, 354, 531]
    titles = ['허세', '양칫물', '백절 폭포', '어퍼컷']
    for i, x in enumerate(xs):
        b += panel(x, 0, W_, H_, str(i + 1), titles[i], dark=(i == 2))
    # 1. 허세: 미스터 방이 손짓하며 큰소리, 백 주사는 고개 숙임
    b += man(52, 128, 1.5, N, None, 'up') + man(128, 132, 1.3, INK, 'gat', 'bow')
    b += bubble(12, 34, 144, 42, '“엠피가 백 명이구 천 명이구”', 46, 98, 10)
    b += t(84, 168, '미스터 방 · 백 주사', 10, INK, 400)
    # 2. 양칫물: 노대(발코니) 위에서 아래로 뱉음
    x = 177
    b += f'<rect x="{x+18}" y="80" width="78" height="8" fill="{N}"/>' + ''.join(f'<line x1="{x+22+k*12}" y1="88" x2="{x+22+k*12}" y2="108" stroke="{N}" stroke-width="2"/>' for k in range(7))
    b += man(x + 50, 74, 1.25, N)
    b += f'<path d="M{x+64} 62q14 6 18 22" stroke="{B}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    b += ''.join(f'<circle cx="{x+86+k*3}" cy="{92+k*12}" r="{3-k*0.4}" fill="{B}"/>' for k in range(5))
    b += t(x + 62, 128, '노대(발코니)', 10, INK, 400) + t(x + 84, 152, '“아낌없이 좍”', 11, N, 700, font=FM)
    b += t(x + 84, 168, '→ 그 순간 아래에 S 소위', 10, INK, 400)
    # 3. 백절 폭포: 물줄기가 S 소위 얼굴에
    x = 354
    b += ''.join(f'<path d="M{x+60+k*9} 30Q{x+66+k*9} 60 {x+62+k*9} 90" stroke="{BL}" stroke-width="3" fill="none"/>' for k in range(6))
    b += man(x + 86, 134, 1.4, B, 'cap')
    b += ''.join(f'<circle cx="{x+66+k*10}" cy="{98 + (k % 2) * 6}" r="2.4" fill="{BL}"/>' for k in range(5))
    b += t(x + 84, 170, '“얼굴 정통에 좌르르”', 10.5, BL, 700, font=FM)
    # 4. 어퍼컷
    x = 531
    b += man(x + 50, 134, 1.45, B, 'cap', 'punch') + man(x + 120, 122, 1.3, N)
    b += star(x + 104, 92, 13)
    b += bubble(x + 8, 30, 112, 32, '“상놈의 자식!”', x + 44, 86, 11)
    b += t(x + 84, 168, '권세를 잃게 될 암시', 10, INK, 400)
    for k in range(3):
        b += f'<line x1="{xs[k]+W_+1}" y1="{H_/2}" x2="{xs[k+1]-1}" y2="{H_/2}" stroke="{N}" stroke-width="2" marker-end="url(#mc)"/>'
    return svg(700, H_ + 4, b)


# ---------- 탄궁가 ----------
def ghost(x, y, s=1, c=W):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-18 20V-6Q-18 -26 0 -26Q18 -26 18 -6V20L12 14L6 20L0 14L-6 20L-12 14Z" fill="{c}" stroke="{N}" stroke-width="2"/>'
            f'<circle cx="-6" cy="-8" r="2.6" fill="{N}"/><circle cx="6" cy="-8" r="2.6" fill="{N}"/><path d="M-5 2q5 -4 10 0" stroke="{N}" stroke-width="2" fill="none"/></g>')


def hut(x, y, s=1, roof=INK, wall=BXL):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-34 0Q0 -30 34 0Z" fill="{roof}"/><rect x="-26" y="0" width="52" height="26" fill="{wall}" stroke="{N}" stroke-width="1.6"/>'
            f'<rect x="-6" y="8" width="12" height="18" fill="{N}"/></g>')


def tk_banner():
    b = f'<rect width="700" height="120" rx="10" fill="{N}"/><path d="M0 120L0 98Q200 86 420 100T700 96L700 120Z" fill="{INK}"/>'
    b += hut(130, 70, 1.3, '#5b6680', '#3e4a66').replace(f'stroke="{N}"', f'stroke="{B}"')
    b += man(250, 88, 1.3, BL, 'gat')
    b += ghost(330, 72, 1.3, '#E6DCCF')
    b += (f'<g transform="translate(470,80)"><path d="M-26 -6Q0 22 26 -6Z" fill="#5b6680" stroke="{B}" stroke-width="2"/>'
          f'<rect x="-30" y="-10" width="60" height="6" rx="2" fill="#5b6680" stroke="{B}" stroke-width="1.6"/>'
          + ''.join(f'<circle cx="{-14 + k*9}" cy="{2 + (k % 2) * 4}" r="2" fill="{B}"/>' for k in range(4)) + '</g>')
    b += (f'<g transform="translate(600,42)"><ellipse rx="16" ry="10" fill="{B}"/><circle cx="14" cy="-6" r="7" fill="{B}"/><path d="M20 -6l8 2l-8 2z" fill="{BL}"/>'
          f'<path d="M-14 -2l-14 -8l4 12z" fill="{B}"/></g>')
    b += t(130, 114, '초라한 집', 11.5, B) + t(290, 114, '화자와 가난 귀신', 11.5, B) + t(470, 114, '녹슨 솥', 11.5, B) + t(600, 76, '보채는 뻐꾸기', 11.5, B)
    return svg(700, 120, b, 'art banner')


def tk_life():
    """생활 속 가난(사실적 묘사) — 여덟 장면"""
    items = [
        ('삼순구식', '삼십 일에 아홉 끼니', 'bowl'), ('갓 하나 십 년', '십 년 동안 갓 하나', 'gat'),
        ('농기구를 빌림', '이웃에게 쟁기·호미', 'hoe'), ('씨앗을 쥐가 먹음', '올벼 씨 반 넘게', 'mouse'),
        ('종의 불평', '눈 위에 바늘 젓고 휘파람', 'servant'), ('갚을 빚·세금', '환곡 장리 · 부역 세금', 'tax'),
        ('쓸모없는 살림', '베틀 북 · 붉게 녹슨 솥 시루', 'pot'), ('도리를 못 함', '제사 · 손님 접대 못 함', 'table'),
    ]
    b = ''
    for i, (h, s, k) in enumerate(items):
        x, y = (i % 4) * 176, (i // 4) * 120
        b += f'<rect x="{x}" y="{y}" width="168" height="112" rx="8" fill="{BXL}" stroke="{BL}" stroke-width="1.6"/>'
        cx, cy = x + 84, y + 44
        if k == 'bowl':
            b += f'<path d="M{cx-26} {cy-4}Q{cx} {cy+30} {cx+26} {cy-4}Z" fill="{W}" stroke="{N}" stroke-width="2"/><ellipse cx="{cx}" cy="{cy-4}" rx="26" ry="5" fill="{BL}" stroke="{N}" stroke-width="2"/>'
            b += t(cx + 44, cy - 14, '30일', 10, INK, 700) + t(cx + 44, cy, '9끼', 10, N, 800)
        elif k == 'gat':
            b += f'<ellipse cx="{cx}" cy="{cy+6}" rx="34" ry="7" fill="{N}"/><rect x="{cx-13}" y="{cy-16}" width="26" height="22" rx="5" fill="{N}"/>'
            b += ''.join(f'<line x1="{cx-30+j*12}" y1="{cy+14}" x2="{cx-26+j*12}" y2="{cy+20}" stroke="{B}" stroke-width="2"/>' for j in range(6))
        elif k == 'hoe':
            b += hut(cx - 44, cy - 2, .55) + f'<path d="M{cx-14} {cy}H{cx+14}" stroke="{N}" stroke-width="2"/><path d="M{cx+8} {cy-5}L{cx+16} {cy}L{cx+8} {cy+5}" fill="{N}"/>'
            b += f'<line x1="{cx+26}" y1="{cy+18}" x2="{cx+50}" y2="{cy-20}" stroke="{N}" stroke-width="4" stroke-linecap="round"/><path d="M{cx+44} {cy-24}l14 4l-6 10z" fill="{B}" stroke="{N}" stroke-width="1.4"/>'
        elif k == 'mouse':
            b += f'<path d="M{cx-34} {cy+20}Q{cx-40} {cy-12} {cx-20} {cy-22}Q{cx-6} {cy-14} {cx-8} {cy+20}Z" fill="{BL}" stroke="{N}" stroke-width="2"/>'
            b += ''.join(f'<circle cx="{cx+4+j*6}" cy="{cy+18 - (j % 2) * 3}" r="2" fill="{B}"/>' for j in range(3))
            b += f'<g transform="translate({cx+32},{cy+10})"><ellipse rx="15" ry="8" fill="{N}"/><circle cx="-13" cy="-4" r="5" fill="{N}"/><circle cx="-15" cy="-9" r="3" fill="{N}"/><path d="M15 0q14 4 18 -8" stroke="{N}" stroke-width="2" fill="none"/></g>'
        elif k == 'servant':
            b += man(cx - 6, cy + 8, 1.2, N) + t(cx + 26, cy - 10, '♪', 18, B, 800)
        elif k == 'tax':
            b += f'<rect x="{cx-30}" y="{cy-24}" width="40" height="48" rx="3" fill="{W}" stroke="{N}" stroke-width="2"/>' + ''.join(f'<line x1="{cx-24}" y1="{cy-14+j*9}" x2="{cx+4}" y2="{cy-14+j*9}" stroke="{BL}" stroke-width="2"/>' for j in range(4))
            b += ''.join(f'<ellipse cx="{cx+30}" cy="{cy+16-j*7}" rx="13" ry="4.5" fill="{B}" stroke="{N}" stroke-width="1.4"/>' for j in range(4))
        elif k == 'pot':
            b += f'<path d="M{cx-30} {cy-8}Q{cx} {cy+30} {cx+30} {cy-8}Z" fill="{INK}"/><rect x="{cx-34}" y="{cy-12}" width="68" height="6" rx="2" fill="{INK}"/>'
            b += ''.join(f'<circle cx="{cx-18+j*9}" cy="{cy+2+(j % 2)*6}" r="2.6" fill="{B}"/>' for j in range(5))
        elif k == 'table':
            b += f'<rect x="{cx-40}" y="{cy}" width="80" height="6" fill="{N}"/><line x1="{cx-32}" y1="{cy+6}" x2="{cx-32}" y2="{cy+22}" stroke="{N}" stroke-width="3"/><line x1="{cx+32}" y1="{cy+6}" x2="{cx+32}" y2="{cy+22}" stroke="{N}" stroke-width="3"/>'
            b += ''.join(f'<ellipse cx="{cx-24+j*24}" cy="{cy-3}" rx="9" ry="3.5" fill="{W}" stroke="{N}" stroke-width="1.6"/>' for j in range(3))
            b += t(cx, cy - 14, '빈 그릇', 9.5, INK, 400)
        b += t(x + 84, y + 88, h, 12, N, 800) + t(x + 84, y + 104, s, 10, INK, 400)
    return svg(700, 236, b)


def tk_ghost():
    """가난 귀신과의 대화(의인화) — 세 장면"""
    b = arrow_defs('tg')
    Wp, Hp = 222, 176
    xs = [0, 239, 478]
    b += panel(xs[0], 0, Wp, Hp, '1', '전송: “가라”') + panel(xs[1], 0, Wp, Hp, '2', '가난 귀신의 항변', dark=True) + panel(xs[2], 0, Wp, Hp, '3', '인식의 전환')
    # 1
    x = xs[0]
    b += man(x + 44, 128, 1.4, N, 'gat', 'up')
    b += f'<rect x="{x+92}" y="118" width="64" height="6" fill="{N}"/><line x1="{x+98}" y1="124" x2="{x+98}" y2="140" stroke="{N}" stroke-width="3"/><line x1="{x+150}" y1="124" x2="{x+150}" y2="140" stroke="{N}" stroke-width="3"/>'
    b += f'<path d="M{x+104} 118v-16q0 -6 6 -6q6 0 6 6v16z" fill="{B}" stroke="{N}" stroke-width="1.4"/><ellipse cx="{x+134}" cy="114" rx="12" ry="4" fill="{W}" stroke="{N}" stroke-width="1.4"/>'
    b += ghost(x + 184, 104, .95)
    b += bubble(x + 10, 30, 150, 34, '“사방으로 가라”', x + 46, 90, 11)
    b += t(x + 111, 166, '술과 음식을 갖추고 이름 불러 전송', 10, INK, 400)
    # 2
    x = xs[1]
    b += ghost(x + 150, 110, 1.4, BL) + man(x + 50, 136, 1.3, BL, 'gat')
    b += bubble(x + 10, 30, 202, 44, '“희로애락을 너와 함께하여”', x + 140, 82, 10.5)
    b += t(x + 111, 166, '웅얼웅얼 불평 · 온가지로 협박', 10, BL, 700)
    # 3
    x = xs[2]
    b += man(x + 70, 136, 1.4, N, 'gat') + ghost(x + 150, 112, 1.0)
    b += f'<path d="M{x+92} 96q24 -18 40 0" stroke="{B}" stroke-width="3" fill="none"/>'
    b += bubble(x + 10, 30, 202, 44, '“빈천도 내 분수니”', x + 80, 96, 11)
    b += t(x + 111, 166, '네 말도 다 옳도다 → 운명으로 수용', 10, INK, 400)
    b += f'<line x1="{xs[0]+Wp+2}" y1="88" x2="{xs[1]-2}" y2="88" stroke="{N}" stroke-width="2" marker-end="url(#tg)"/><line x1="{xs[1]+Wp+2}" y1="88" x2="{xs[2]-2}" y2="88" stroke="{N}" stroke-width="2" marker-end="url(#tg)"/>'
    return svg(700, Hp + 4, b)


# ---------- 흰 바람벽이 있어 ----------
def bulb(x, y, s=1, c=B):
    return (f'<g transform="translate({x},{y}) scale({s})"><line x1="0" y1="-30" x2="0" y2="-8" stroke="{N}" stroke-width="1.6"/>'
            f'<circle r="8" fill="{c}" stroke="{N}" stroke-width="1.6"/>' + ''.join(f'<line x1="0" y1="12" x2="0" y2="17" transform="rotate({a})" stroke="{c}" stroke-width="2"/>' for a in (-60, -30, 0, 30, 60, 120, 150, 180, 210, 240)) + '</g>')


def shirt(x, y, s=1, c='#aab0bf'):
    return f'<path transform="translate({x},{y}) scale({s})" d="M-8 -20L-22 -12L-28 2L-18 6L-16 0V26H16V0L18 6L28 2L22 -12L8 -20Q0 -12 -8 -20Z" fill="{c}" opacity=".85"/>'


def wb_banner():
    b = f'<rect width="700" height="120" rx="10" fill="{N}"/>'
    b += f'<rect x="180" y="12" width="340" height="86" fill="#EDEAE4" stroke="{B}" stroke-width="2"/>'
    b += bulb(350, 40, .9) + shirt(410, 72, .9) + t(300, 88, '가난하고 외롭고 높고 쓸쓸하니', 12, INK, 700, font=FM)
    b += moon(80, 40, 16).replace('fill="#fff"', f'fill="{N}"') + t(80, 80, '초생달', 11, B)
    b += f'<g transform="translate(620,46)">' + ''.join(f'<ellipse cx="0" cy="-9" rx="6" ry="9" transform="rotate({a})" fill="{BL}"/>' for a in range(0, 360, 72)) + f'<circle r="4" fill="{B}"/></g>' + t(620, 80, '바구지꽃', 11, B)
    b += t(350, 116, '좁다란 방의 흰 바람벽 = 화자의 내면을 비추는 스크린', 11, BL, 400)
    return svg(700, 120, b, 'art banner')


def donkey(x, y, s=1, c=N):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><rect x="-18" y="-8" width="34" height="16" rx="7"/>'
            '<rect x="-16" y="6" width="4" height="14"/><rect x="-6" y="6" width="4" height="14"/><rect x="4" y="6" width="4" height="14"/><rect x="12" y="6" width="4" height="14"/>'
            '<path d="M12 -6L22 -20L30 -16L24 -2Z"/><ellipse cx="22" cy="-26" rx="2.5" ry="8" transform="rotate(-15 22 -26)"/><ellipse cx="27" cy="-25" rx="2.5" ry="8" transform="rotate(10 27 -25)"/>'
            '<path d="M-18 -4q-8 4 -6 12" stroke-width="2" stroke="' + c + '" fill="none"/></g>')


def sparrow(x, y, s=1, c=N):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse rx="10" ry="7" fill="{c}"/><circle cx="9" cy="-5" r="5" fill="{c}"/><path d="M14 -5l6 1l-6 2z" fill="{B}"/>'
            f'<path d="M-8 -2l-10 -4l2 8z" fill="{c}"/><line x1="-2" y1="7" x2="-2" y2="12" stroke="{c}" stroke-width="1.6"/><line x1="3" y1="7" x2="3" y2="12" stroke="{c}" stroke-width="1.6"/></g>')


def wb_wall():
    """흰 바람벽에 차례로 비치는 장면(필름처럼)"""
    b = arrow_defs('wb')
    Wp, Hp = 132, 150
    scenes = [
        ('1~6행', '나의 방', '전등 · 낡은 무명샤쯔 · 감주 생각'),
        ('7~11행', '가난한 늙은 어머니', '추운 날 찬물에 무·배추 씻음'),
        ('12~16행', '사랑하는 사람', '지아비·어린것과 대구국 저녁'),
        ('17~23행', '첫 번째 글자들', '가난하고 외롭고 높고 쓸쓸하니'),
        ('24~29행', '두 번째 글자들', '하늘이 가장 귀해하고 사랑하는 것들'),
    ]
    b += f'<rect x="0" y="0" width="700" height="{Hp+64}" rx="8" fill="{N}"/>'
    b += ''.join(f'<rect x="{8+k*18}" y="5" width="9" height="6" rx="1.5" fill="{INK}"/><rect x="{8+k*18}" y="{Hp+53}" width="9" height="6" rx="1.5" fill="{INK}"/>' for k in range(39))
    for i, (ln, h, s) in enumerate(scenes):
        x = 8 + i * 138
        b += f'<rect x="{x}" y="16" width="{Wp}" height="{Hp-18}" fill="#EDEAE4"/>'
        cx = x + Wp / 2
        if i == 0:
            b += bulb(cx - 26, 46, .8) + shirt(cx + 22, 82, .9) + f'<path d="M{cx-30} 112h22l-3 12h-16z" fill="{W}" stroke="{N}" stroke-width="1.4"/>' + f'<path d="M{cx-22} 106q2 -6 0 -10M{cx-15} 106q2 -6 0 -10" stroke="{INK}" stroke-width="1.2" fill="none"/>'
        elif i == 1:
            b += man(cx - 22, 106, 1.25, N, 'hair')
            b += f'<ellipse cx="{cx+20}" cy="112" rx="30" ry="9" fill="{W}" stroke="{N}" stroke-width="1.6"/>'
            b += f'<path d="M{cx+6} 104q10 -26 18 0z" fill="{W}" stroke="{N}" stroke-width="1.4"/><path d="M{cx+10} 82l-4 -8M{cx+16} 80l3 -9" stroke="{INK}" stroke-width="2"/>'
            b += f'<circle cx="{cx+34}" cy="100" r="9" fill="{BL}" stroke="{N}" stroke-width="1.4"/>'
            b += ''.join(f'<text x="{cx-46+k*30}" y="40" style="font-size:12px;fill:{INK}">✻</text>' for k in range(4))
        elif i == 2:
            b += f'<path d="M{x+6} 62L{cx} 34L{x+Wp-6} 62Z" fill="{INK}"/>'
            b += man(cx - 34, 112, 1.0, N) + man(cx + 34, 112, 1.0, N, 'hair') + man(cx - 12, 118, .7, N)
            b += f'<rect x="{cx-22}" y="110" width="44" height="5" fill="{N}"/><ellipse cx="{cx+6}" cy="106" rx="9" ry="4" fill="{W}" stroke="{N}" stroke-width="1.4"/>'
            b += f'<path d="M{cx+2} 100q2 -6 0 -10M{cx+9} 100q2 -6 0 -10" stroke="{INK}" stroke-width="1.2" fill="none"/>'
        elif i == 3:
            for k, w in enumerate(('가난하고', '외롭고', '높고', '쓸쓸하니')):
                b += t(cx, 48 + k * 20, w, 13, N if w == '높고' else INK, 800 if w == '높고' else 700, font=FM)
            b += t(cx, 132, '살어가도록 태어났다', 9.5, INK, 400, font=FM)
        else:
            b += moon(cx - 38, 42, 11).replace('fill="#fff"', 'fill="#EDEAE4"')
            b += f'<g transform="translate({cx+30},42)">' + ''.join(f'<ellipse cx="0" cy="-6" rx="4" ry="6" transform="rotate({a})" fill="{B}"/>' for a in range(0, 360, 72)) + f'<circle r="3" fill="{N}"/></g>'
            b += sparrow(cx - 30, 92, 1.1) + donkey(cx + 24, 96, .95)
            b += t(cx, 128, '잠 · 도연명 · 릴케', 10, INK, 700)
        b += t(cx, Hp + 13, h, 11.5, B, 800) + t(cx, Hp + 29, s, 9, BL, 400) + t(cx, Hp + 43, ln, 9, '#7d8aa6', 400)
        if i < 4:
            b += f'<path d="M{x+Wp+1} 80l5 0" stroke="{B}" stroke-width="2" marker-end="url(#wb)"/>'
    return svg(700, Hp + 66, b)


def fate_cmp():
    """두 작품의 운명론적 세계관 비교(2021학년도 3월 학평)"""
    b = f'<rect x="250" y="0" width="200" height="54" rx="27" fill="{N}"/>' + t(350, 24, '하늘', 14, B) + t(350, 43, '운명을 정하는 초월적 존재', 10.5, BL, 400)
    b += f'<path d="M260 40Q150 50 120 70M440 40Q550 50 580 70" stroke="{B}" stroke-width="2.4" fill="none"/>'
    for x, h, rows, dark in ((0, '「흰 바람벽이 있어」', ['가난 + 외로움·쓸쓸함까지 운명으로 여김', '자신을 고귀하고 소중한 존재로 인식', '시인들·소박한 존재와의 동질감 → 위안', '운명을 긍정적으로 받아들임'], True),
                             (370, '「탄궁가」', ['가난을 운명으로 여김', '‘하늘이 만드심을 일정 고루 하련마는’', '안표·원헌과의 비교 → 절망', '가난을 체념적으로 수용'], False)):
        b += f'<rect x="{x}" y="70" width="330" height="138" rx="10" fill="{N if dark else BXL}" stroke="{N}" stroke-width="2"/>'
        b += t(x + 165, 96, h, 14, B if dark else N, 800)
        for k, r in enumerate(rows):
            b += t(x + 20, 122 + k * 22, '· ' + r, 11.5, W if dark else N, 700 if k == 3 else 400, 'start')
    return svg(700, 210, b)


def icon(kind):
    if kind == 'tk':
        return svg(80, 80, f'<circle cx="40" cy="40" r="38" fill="{BXL}" stroke="{B}" stroke-width="2"/>' + ghost(40, 44, 1.0), 'ico')
    return svg(80, 80, f'<circle cx="40" cy="40" r="38" fill="{BXL}" stroke="{B}" stroke-width="2"/><rect x="18" y="20" width="44" height="40" fill="#EDEAE4" stroke="{N}" stroke-width="2"/>' + bulb(40, 34, .6) + shirt(48, 48, .45), 'ico')
