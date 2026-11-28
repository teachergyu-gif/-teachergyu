"""부산외고 1학년 기말고사 대비 문학 작품 최종 요약 자료
출처: 「토공전」·「춘향전」 교재의 분석서(6~9쪽, 13~16쪽), 공통국어2 1-(3) 「흥보전」 교재(2~21쪽, 학습 활동의 「미스터 방」 포함)
사용: NODE_PATH=/opt/node22/lib/node_modules python3 build.py"""
import html, os, re, subprocess, tempfile
from pypdf import PdfReader, PdfWriter
import art, art2, sections2
_icon = art.icon_card
art.icon_card = lambda k: art2.icon(k) if k in ('tk', 'wb') else _icon(k)

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H))
OUTDIR = os.path.dirname(H)
TITLE = '부산외고 1학년 기말고사 대비 문학·중세 국어 최종 요약 자료'
HEAD = '부산외고 1학년 기말고사 대비 · 문학·중세 국어 최종 요약'
e = lambda s: html.escape(s, quote=False)


def rich(s):
    """**굵게**, ==밑줄 강조==, 『인용』(명조) 표시"""
    s = e(s).replace('&amp;gt;', '&gt;')
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'==(.+?)==', r'<span class="hl">\1</span>', s)
    s = re.sub(r'『(.+?)』', r'<span class="q">\1</span>', s)
    return s


# ---------- 부품 ----------
def work_head(no, author, title, tags, kind):
    tg = ''.join(f'<span class="tag">{e(x)}</span>' for x in tags)
    return (f'<div class="wh"><div class="wno">{no}</div><div class="wt"><div class="wa">{e(author)}</div>'
            f'<h1 class="wtitle" data-toc="{e(title)}">「{e(title)}」</h1><div class="tags">{tg}</div></div>{art.icon_card(kind)}</div>')


def h2(s, sub=''):
    return f'<h2><span>{e(s)}</span>{f"<em>{e(sub)}</em>" if sub else ""}</h2>'


def table(rows, cls='ov'):
    out = ''.join(f'<tr><th>{e(k)}</th><td>{rich(v)}</td></tr>' for k, v in rows)
    return f'<table class="{cls}">{out}</table>'


def mk(s):
    """HTML 조각 안의 **굵게**·==강조==·『인용』 표시"""
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'==(.+?)==', r'<span class="hl">\1</span>', s)
    return re.sub(r'『(.+?)』', r'<span class="q">\1</span>', s)


def boxed(title, body, cls='bogi'):
    return f'<div class="{cls}"><div class="bt">{e(title)}</div>{mk(body)}</div>'


def fig(svg, cap=''):
    return f'<figure>{svg}{f"<figcaption>{rich(cap)}</figcaption>" if cap else ""}</figure>'


def gtable(head, rows):
    th = ''.join(f'<th>{rich(x)}</th>' for x in head)
    tb = ''.join('<tr>' + ''.join(f'<td>{rich(c)}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="gt"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>'


def stages(rows):
    out = ''.join(f'<div class="st"><div class="sk">{e(k)}</div><div class="sv">{rich(v)}</div></div>' for k, v in rows)
    return f'<div class="stages">{out}</div>'


def chars(rows):
    out = ''.join(f'<div class="ch"><div class="cn">{e(n)}</div><ul>{"".join(f"<li>{rich(x)}</li>" for x in items)}</ul></div>' for n, items in rows)
    return f'<div class="chars">{out}</div>'


def quotes(rows):
    out = ''.join(f'<tr><td class="qq">{rich(q)}</td><td class="qa">{rich(a)}</td></tr>' for q, a in rows)
    return f'<table class="qt"><thead><tr><th>핵심 구절</th><th>분석</th></tr></thead><tbody>{out}</tbody></table>'


def flow(items):
    out = ''.join(f'<li><span class="fn">{i}</span><span>{rich(x)}</span></li>' for i, x in enumerate(items, 1))
    return f'<ol class="flow">{out}</ol>'


def keypoints(rows):
    out = ''.join(f'<div class="kp"><div class="kk">{e(k)}</div><div class="kv">{rich(v)}</div></div>' for k, v in rows)
    return f'<div class="keyb"><div class="bt">핵심 정리</div>{out}</div>'


# ---------- 01 토공전 ----------
TG = [
    work_head('01', '작자 미상', '토공전', ['고전 소설', '우화 소설', '2021학년도 3월 학평'], 'tg'),
    art.tg_banner(),
    h2('작품 개관'),
    table([
        ('갈래', '고전 소설, 우화 소설'),
        ('성격', '우화적, 풍자적, 교훈적, 전기적(傳奇的)'),
        ('주제', '**강자의 횡포에 대한 비판과 약자의 생명권 옹호**'),
        ('해제', '「토끼전」 계열의 이본. 다른 이본들이 토끼가 용궁에서 빠져나와 육지로 돌아오는 데서 끝나는 것과 달리, 토끼와 용왕이 ==천상의 옥황 앞에서 시비를 가리는 송사(재판) 장면==을 덧붙였다. 강자의 이기적 욕망보다 약자의 생명권을 앞세우는 판결을 통해 지배층의 횡포를 비판하고, 생명은 지위의 높고 낮음과 관계없이 존중되어야 한다는 의식을 드러낸다.'),
    ]),
    boxed('작품 <보기> 핵심', '<p>윗글은 『토끼전』을 고쳐 쓴 한문 소설로 재판을 통해 갈등을 해결하는 송사 설화의 모티프가 나타난다. 용왕과 토끼는 옥황상제가 주관하는 재판 상황에 놓이게 되고, 이 상황에서는 ==지위의 우열보다는 진술의 우위가 판결에 영향==을 미친다. 이 판결의 내용은 지위의 높고 낮음보다 생명의 가치를 존중하는 작가의 의식을 드러내고 있다.</p>'),
    h2('그림으로 보는 공간 이동'),
    fig(art.tg_route()),
    h2('그림으로 보는 송사(재판)의 구도'),
    fig(art.tg_trial(), '지위가 높은 용왕이 아니라, ==진술이 옳은 토끼==가 이긴다. → 지위의 우열보다 진술의 우위가 판결에 영향'),
    h2('구성 단계'),
    stages([
        ('발단', '용궁에서 꾀로 살아 돌아온 토끼가 만수산에서 태평하게 지내며 다시는 용궁 사람들과 상종하지 않겠다고 다짐한다.'),
        ('전개', '갑자기 광풍과 소나기가 몰아치고 뇌공이 나타나 토끼를 천상의 백옥경으로 잡아가며, 뒤이어 용왕 광연도 명을 받아 이른다.'),
        ('위기', '상제의 명에 따라 용왕은 자신의 지위와 병을 내세워 토끼를 달라고 진술하고, 토끼는 죄 없이 죽을 수 없다며 맞서 진술한다.'),
        ('절정', '옥황이 일광노의 의견을 받아들여, 병든 자를 위해 죄 없는 자를 죽일 수 없다고 판결하고 토끼를 만수산으로 돌려보낸다.'),
        ('결말', '용왕이 적혼공을 시켜 토끼를 죽이려 하지만 뇌공의 호송으로 실패하고, 하늘이 내린 화라고 탄식하며 통곡하며 돌아간다.'),
    ]),
    h2('등장인물'),
    chars([
        ('토끼', ['꾀를 써서 용궁에서 살아 돌아온 뒤 만수산에서 태평하게 지내며 다시는 용궁과 상종하지 않겠다고 다짐함.',
                 '옥황 앞에서 자신이 남에게 해를 끼친 적 없음을 밝히고 죄 없이 죽을 수 없다며 생명권을 주장함.']),
        ('용왕(광연)', ['사해의 우두머리라는 지위와 위중한 병을 내세워 토끼의 목숨으로 자신의 병을 고치려 함.',
                      '옥황의 판결에도 승복하지 않고 적혼공을 시켜 토끼를 몰래 죽이려 할 만큼 ==이기적==임.']),
        ('옥황', ['용왕과 토끼의 진술을 듣고 일광노의 의견을 받아들여 공정하게 판결함.',
                 '생로병사는 하늘의 뜻이라며 토끼를 풀어 주어 천명을 누리게 함.']),
        ('적혼공', ['용왕의 신하로, 문밖에서 기다렸다가 토끼를 죽이라는 은밀한 명을 받음.',
                  '뇌공의 위세에 눌려 손도 대지 못하고 용왕과 함께 통곡하며 돌아감.']),
    ]),
    h2('핵심 구절 분석'),
    quotes([
        ('두세 치밖에 안 되는 혀로 만승의 임금을 유혹하여', '토끼가 자신의 ==말솜씨에 대한 자부심==을 드러냄'),
        ('비록 소장의 구변이나 양평의 지혜라도 이보다 낫지 못할 거야', '고사(소장·양평)를 바탕으로 자신의 지혜를 자랑함'),
        ('이후에 다시는 동해 가를 밟지도 말고 … 살아갈 뿐야', '만수산으로 돌아온 것에 대한 만족감과 다짐'),
        ('한 떼의 검은 구름이 … 광풍이 일어나 소나기가 쏟아진다', '비현실적 상황 / 토끼는 날씨 변화를 우연이 아니라 ‘용왕의 조화’라고 여김'),
        ('이는 반드시 용왕이 상제에게 고하여 나를 죽이려 하는구나', '문지기의 말을 듣고서야 잡혀 온 이유를 짐작함 → 자신의 처지에 대한 부정적 인식'),
        ('소신은 모든 관리들의 장으로서 직책이 사해의 우두머리가 되어', '용왕이 ==자신의 지위를 내세우며== 진술을 시작함'),
        ('몸의 위태로움이 바늘 방석에 앉은 듯하고', '직유를 통해 병이 위중함을 강조함'),
        ('굶은 자가 밥을 얻은 듯하고 … 고목에 꽃이 핀 듯합니다', '토끼의 생명은 고려하지 않는 ==용왕의 이기적 태도=='),
        ('제왕께서 작은 것을 가지고 큰 것을 바꾼 인자함을 본받아', '하찮은 토끼의 목숨으로 지위 높은 자신을 살려 달라는 요구 = 자신에게 유리한 결과를 기대함'),
        ('수양산에서 고사리 캐 먹다 죽은 백이의 높은 절개를 본받고 동고에서 시를 읊은 도잠의 기풍을', '고사(백이, 도잠)를 인용해 세속의 출세를 구하지 않은 자신의 청렴함과 탈속을 강조함 → 권력을 가진 용왕과 대비됨'),
        ('세상 사람들에게 해를 끼치지 않았는데', '자신의 무고함을 강조하여 용왕의 원망이 부당함을 드러냄'),
        ('절인 생선이 줄에 꾀인 듯하고', '비유를 통해 자신이 고난에 처했음을 부각'),
        ('사는 것을 좋아하고 죽는 것을 싫어하는 마음에 어찌 대소가 있겠습니까?', '지위의 높고 낮음과 상관없이 ==생명은 똑같이 소중하다==는 주제 의식 · 설의적 표현'),
        ('죄 없이 죽게 됨은 속여서라도 살아남과 같지 않으니', '지난번에 용왕을 속인 일은 살기 위한 정당한 행동이었다고 변호함'),
        ('어찌 감히 삶을 구하겠으며', '불리한 결과를 예상하는 말(재판에 대한 확신이 아님)'),
        ('강자를 누르고 약자를 도와 공정한 처결을 하소서', '일광노가 토끼의 진술을 지지함'),
        ('낳으면 늙고 늙으면 죽는 것은 인간의 일상적 일이오', '생사는 천명이라는 ==판결의 근거==(판결을 망설이는 이유가 아님)'),
        ('병이 들어 일찍 죽는 자나 혹 상처를 입어 죽는 자는 모두 다 명이니 어찌 원혼이겠는가?', '용왕이 병으로 죽더라도 그것은 천명이므로 토끼를 희생시킬 이유가 없다는 판결의 논리'),
        ('너는 문 밖에 그가 나오는 것을 기다리고 있다가 바로 죽여라', '판결에 승복하지 않는 용왕의 이기적이고 집요한 태도'),
        ('하늘이 망해놓은 화이니', '용왕의 시도가 실패함을 보여 주어 주제를 강조함(옥황과의 새로운 갈등 예고 ✕)'),
    ]),
    keypoints([
        ('중심 사건', '토끼와 용왕이 천상의 옥황 앞에서 송사를 벌이고, 옥황이 토끼의 손을 들어 주어 토끼가 목숨을 보전함.'),
        ('핵심 갈등', '자신의 병을 고치려고 토끼의 목숨을 빼앗으려는 용왕 ↔ 죄 없이 죽을 수 없다며 생명을 지키려는 토끼'),
        ('의의', '「토끼전」의 결말에 송사 장면을 덧붙여 ==강자의 횡포를 비판==하고, 생명은 지위의 귀천과 관계없이 존중되어야 한다는 의식을 드러냄.'),
    ]),
]

# ---------- 02 춘향전 ----------
CH = [
    work_head('02', '작자 미상', '춘향전', ['고전 소설', '판소리계 소설', '2022학년도 3월 학평'], 'ch'),
    art.ch_banner(),
    h2('작품 개관'),
    table([
        ('갈래', '고전 소설, 판소리계 소설'),
        ('성격', '해학적, 풍자적'),
        ('주제', '**신분적 제약을 극복한 사랑과 정절**'),
        ('특징', '판소리 사설의 영향으로 ==4·4조의 율문체와 산문체==가 섞여 나타남 / ==꿈이라는 전기적 장치==를 통해 춘향의 전생을 밝히고 이 도령과의 재회를 암시함'),
        ('해제', '조선 후기의 대표적인 판소리계 소설로, 기생의 딸 춘향과 양반 자제 이 도령의 신분을 뛰어넘는 사랑을 그렸다. 수록 장면은 수청을 거부한 춘향이 신관 사또 변학도에게 매를 맞고 칼을 쓴 채 옥에 갇힌 뒤의 이야기로, 비장한 옥중 장면과 이 도령의 급제 장면을 이어 서사의 긴장과 기대감을 높인다.'),
    ]),
    boxed('작품 <보기> 핵심 — 황릉묘 모티프', '<p>서사적 모티프란 전체 이야기를 구성하는 작은 이야기 단위이다. 이 작품에서는 황릉묘의 주인이자 정절의 표상인 아황 부인과 여영 부인이 등장하는 ==황릉묘 모티프==가 사용되었다. 이는 천상계와 인간 세상, 꿈과 현실의 대응을 형성하면서 공간적 상상력을 풍요롭게 하는 동시에 주인공의 또 다른 정체성을 드러낸다.</p>'
          '<p>서사적 모티프는 작품을 읽는 독자에게 서사 이해의 실마리를 제공함으로써 작품의 전개 방향을 예측하게 한다. 황릉묘 모티프에서 ‘머지않아 장경성을 다시 만나 부귀영화를 누릴 것’이라는 두 부인의 말을 감안하여, 독자는 이어지는 내용에서 ‘내가 죽을 꿈이로다’라는 춘향의 말보다는 ==이 도령이 과거에 급제하는 상황==에 주목하며 두 인물의 재회를 예상할 것이다.</p>'),
    h2('한눈에 보는 구성 — 현실·꿈·현실, 그리고 교차'),
    fig(art.ch_dream()),
    h2('그림으로 보는 꿈속 여정'),
    fig(art.ch_map(), '『손에 든 봉황 부채 한 번 부치고 두 번 부치니』 → 비현실적인 방법으로 순식간에 공간을 이동함 = 꿈속 공간의 초월적 성격'),
    h2('한눈에 보는 전생과 현생'),
    fig(art.ch_past()),
    h2('구성 단계'),
    stages([
        ('발단', '매를 맞고 칼을 쓴 춘향을 보고 춘향 어미가 신관 사또를 원망하며 통곡하고, 향단도 춘향의 처지를 슬퍼한다.'),
        ('전개', '옥에서 잠든 춘향은 꿈속에서 황릉묘 시녀들을 따라 동정호, 악양루, 군산 등을 지나 소상강의 황릉묘에 이른다.'),
        ('위기', '아황·여영 부인은 춘향이 전생에 장경성과 희롱한 죄로 귀양 왔으며, 곧 그를 다시 만나 부귀영화를 누릴 것이라고 알려 준다.'),
        ('절정', '꿈에서 깬 춘향은 죽을 꿈이라며 탄식하고, 벌레와 귀신 소리가 들끓는 옥중에서 고통과 근심을 토로한다.'),
        ('결말', '서울에서 학업에 힘쓴 이 도령이 태평과에 응시해 ‘강구문동요’라는 글제로 가장 먼저 글을 내고 급제한다.'),
    ]),
    h2('등장인물'),
    chars([
        ('춘향', ['신관 사또의 수청을 거부하다 매를 맞고 옥에 갇혀 고난을 겪음.',
                 '꿈에서 아황·여영에게 재회를 예언받지만 이를 ==죽을 꿈으로 여기며 절망==함.',
                 '옥중의 고통 속에서도 이 도령을 그리워하며 정절을 지킴.']),
        ('춘향 어미', ['무남독녀 춘향에게 의탁하려 했던 늙은 어머니로, 신관 사또를 원망하며 통곡함.',
                    '기생이 수절해서 무엇하느냐며 춘향의 고집을 한탄하는 ==현실적인 인물==임.']),
        ('향단', ['춘향의 몸종으로, 매 맞은 춘향을 걱정하며 정성껏 원미와 미음을 쑤어 옴.',
                 '도련님이 오기 전에 춘향이 죽게 될까 봐 안타까워함.']),
        ('이 도령', ['서울에서 밤낮으로 공부하여 글솜씨가 당대 제일이 됨.',
                   '태평과에서 가장 먼저 글을 내 급제하고 임금 앞에 나아감.']),
    ]),
    h2('핵심 구절 분석'),
    quotes([
        ('기생이라 하는 것이 수절이 다 무엇이냐?', '춘향의 수절을 못마땅해하는 춘향 어미의 ==현실적인 태도=='),
        ('열 소경의 외막대 같은 네가', '열 명의 소경이 의지하는 하나뿐인 지팡이 = 매우 소중한 존재를 비유함'),
        ('한양 계신 도련님이 내년 삼월 오신댔는데', '도련님의 약속을 언급하는 사람은 춘향 어미가 아니라 ==향단=='),
        ('백옥 같은 저 다리에 유혈이 웬일이며, 실낱같이 가는 목에 큰 칼이 웬일이오?', '대구와 직유로 매를 맞은 춘향의 참혹한 처지를 부각함'),
        ('칼머리 세워 베고 우연히 잠이 드니', '잠으로 들어가는 부분(==입몽==) — 현실에서 초월적 공간으로 넘어가는 계기'),
        ('소녀들은 황릉묘 시녀로서 부인의 명을 받아 낭자를 모시러 왔사오니', '천상의 존재가 춘향을 직접 부름 = 춘향이 비범한 인물임을 암시'),
        ('소상강 만 리 밖 멀고도 먼 곳인데, 어떻게 가잔 말인가?', '춘향이 현실의 거리를 의식함 → 이어지는 비현실적 이동과 대비됨'),
        ('석두성을 바삐 지나 한산사 구경하고, … 악양루에서 잠깐 쉬고', '중국의 명승지를 차례로 열거 = 판소리 사설 특유의 ==장면 확장과 율격(4음보)=='),
        ('숲속 원숭이 자식 찾는 슬픈 소리, 나그네 마음 처량하다', '애상적인 자연물에 옥에 갇힌 춘향의 처량한 처지를 투영함'),
        ('대나무는 숲을 이루어 아황 여영 눈물 흔적 뿌려 있고', '‘소상반죽’ 고사 — 순임금을 그리워한 두 부인의 눈물 자국이 대나무에 남았다는 이야기로 ==정절의 상징== → 이 도령을 기다리는 춘향과 연결됨'),
        ('향기 진동하고 옥으로 만든 장식 소리 쟁쟁하여 하늘나라가 분명하다', '정절의 상징인 아황·여영이 등장함. 향기, 장식 소리 같은 ==감각적 묘사==로 천상계를 그림'),
        ('너는 부용성 영주궁의 운화 부인 시녀로서 … 머지않아 장경성을 다시 만나', '전생(운화 부인 시녀–장경성)과 현생(춘향–이 도령)이 대응됨, ==재회를 예언=='),
        ('달나라 구경하려다가 발을 잘못 디뎌 깨달으니', '꿈에서 현실로 돌아오는 계기(==각몽==)'),
        ('내가 죽을 꿈이로다', '춘향은 꿈을 ==비관적으로 해석==함'),
        ('죽을 먹어도 이죽을 먹고, 밥을 먹어도 이밥을 먹지', '옥중에서도 이 도령을 그리워하는 마음'),
        ('궂은 비는 부슬부슬, 천둥은 우루루, 번개는 번쩍번쩍, 도깨비는 휙휙', '음성 상징어를 열거해 옥중의 음산하고 무서운 분위기를 생생하게 드러냄'),
        ('나라가 태평하고 백성이 평안하니 태평과를 보려 하여', '태평성대에 치르는 과거 — 이 도령이 급제하여 ==상황이 반전될 것을 예고=='),
        ('글자마다 붉은 점이요 구절마다 붉은 동그라미를 치는구나', '이 도령의 글솜씨가 탁월함을 보여 줌'),
    ]),
    keypoints([
        ('중심 사건', '수청을 거부해 옥에 갇힌 춘향이 꿈에서 재회를 예언받지만 절망 속에서 고난을 견디고, 그사이 이 도령이 과거에 급제하는 사건.'),
        ('의의', '꿈이라는 ==전기적 장치==로 춘향의 앞날을 암시하고, 옥중 장면과 급제 장면을 교차시켜 서사적 기대감을 높이며, 신분을 뛰어넘는 사랑과 정절의 가치를 부각함.'),
    ]),
]

# ---------- 03 흥보전 ----------
HB = [
    work_head('03', '작자 미상', '흥보전', ['판소리계 소설', '국문 소설', '공통국어2 1-(3)'], 'hb'),
    art.hb_banner(),
    h2('작품 개관'),
    table([
        ('갈래', '판소리계 소설, 국문 소설'),
        ('성격', '해학적, 풍자적, 교훈적'),
        ('배경', '시간: 조선 후기 / 공간: 전라도와 경상도 경계'),
        ('주제', '**형제간의 우애와 권선징악 / 빈부 간의 갈등**'),
        ('특징', '해학과 풍자를 통해 웃음을 유발함 / 조선 후기의 사회상과 세태가 반영됨'),
        ('해제', '판소리 사설 「흥보가」를 바탕으로 기록된 판소리계 소설이다. 교과서 수록 부분은 가난한 흥보가 매품을 팔아 돈을 벌고자 하였으나 끝내 매품을 팔지 못하고 집으로 돌아오는 부분이다. 극심한 가난에 처한 서민들의 생활상이 잘 나타나 있으며, 이를 심각하거나 비극적인 분위기로 그리지 않고 ==해학적이고 과장되게 표현하여 웃음을 유발==하고 있다.'),
    ]),
    h2('형성 과정'),
    fig(art.hb_origin()),
    h2('전체 구성'),
    stages([
        ('발단', '심술 고약한 형 놀보가 부모의 유산을 독차지하고 착한 동생 흥보를 쫓아냄'),
        ('전개', '흥보가 놀보의 집에 식량을 구하러 갔지만 매만 맞고 돌아오고, 흥보는 ==매품을 팔아 돈을 벌고자 하지만 실패함== ← 교과서 수록 부분'),
        ('위기', '흥보가 다리가 부러진 제비를 치료해 주고, 다음 해 제비는 흥보에게 박씨 하나를 물어다 줌'),
        ('절정', '박씨를 심어 열린 박에서 금은보화가 나와 흥보는 부자가 되고, 이 소문을 들은 놀보는 일부러 제비 다리를 부러뜨린 후에 고쳐 줌. 놀보도 박씨를 얻었으나 그 박씨에서 온갖 몹쓸 것이 나와 벌을 받음'),
        ('결말', '흥보가 형 놀보에게 자신의 재물을 나누어 주고, 놀보는 개과천선하여 형제가 화목하게 삶'),
    ]),
    h2('교과서 수록 부분의 흐름'),
    flow([
        '흥보가 매품을 팔기로 하고 ==마삯(닷 냥)==을 받아 집으로 옴 — 삯은 삼십 냥',
        '매품팔이를 걱정하는 아내에게 흥보가 ‘불기에도 구실이 있다’고 말함',
        '매품을 팔러 가는 흥보에게 ==자식들이 여러 가지 물건을 사 달라고 함==',
        '흥보가 엄숙한 병영에 도착함 — ‘내가 분명 저승에 들어왔나 보다.’',
        '매품을 팔러 온 사람들과 만남',
        '사람들이 ==가난을 자랑==하고, 이를 들은 흥보가 매품 팔기를 포기함',
        '매를 맞지 않고 돌아왔다는 말에 흥보 아내가 기뻐함',
        '흥보 부부가 가난한 처지를 서러워하면서도 희망을 품고자 함',
    ]),
    h2('그림으로 보는 가난 자랑'),
    fig(art.hb_poverty(), '일반적으로는 자랑의 대상이 되기 어려운 ‘가난’을 자랑하는 ==역설적인 상황== → 서로 경쟁해서 매품을 팔아야 할 정도로 가난한 백성들의 형편을 알 수 있음'),
    '<div class="two">'
    + boxed('가난 자랑 장면의 효과', '<ul><li>극심한 가난에 처한 인물들의 모습을 통해 당대 사회를 ==풍자==함</li><li>인물들이 자신의 가난한 처지를 ==과장되게 표현하여 웃음을 유발==함</li></ul>', 'note')
    + boxed('매품팔이로 알 수 있는 당대 사회상', '<p><b>매품팔이</b>: 남의 매를 대신 맞아 주고 삯을 받던 일</p><ul><li>매품을 팔아 생계를 이어 갈 정도로 극심한 가난을 겪는 사람들이 존재함</li><li>죄를 지은 사람이 제대로 벌을 받지 않고 돈으로 죗값을 대신할 사람을 살 수 있음 → ==부정부패가 심하고, 물질주의적 가치관이 만연함==</li></ul>', 'note')
    + '</div>',
    h2('해학적 요소 — 흥보와 자식들의 대화'),
    table([
        ('허황된 요구 ①', '“오동철병 하나 사다 주오.” (오동철병: 검붉은 빛이 나는 구리로 만든 병) → “고의 벗은 놈이 어디다 차게야?”'),
        ('허황된 요구 ②', '“남수주 비단으로 만든 큰 창옷 한 벌 사다 주오.” → “고의 벗은 놈이 어디다 입게야?”'),
        ('허황된 요구 ③', '큰아들이 동생들을 꾸짖더니 “담비 가죽 탕평채에 모초의 한 놈과, 한포단 허리띠 비단 주머니 … 쇠거울 돌 거울”까지 ==더 많은 물건을 요구=='),
        ('효과', '돈을 벌기 위해 매품팔이까지 해야 하는 아버지의 처지를 헤아리지 못하는 ==철없는 자식들의 모습==이 상황에 맞지 않아 웃음을 유발함 / 흥보: “너희 놈들이 내 마른 불기를 대중방으로 아는 놈들이로구나.”'),
    ], 'ov sm'),
    h2('판소리계 소설의 특징이 드러나는 부분'),
    table([
        ('운율감', '『이내 몸이 정승 되어 평교자에 앉아 볼까, 육판서 하였으면 초헌 위에 앉아 볼까, …』 → 운율감이 느껴지는 문장(장황한 사설)'),
        ('창자의 말투', '『하직하고 돌아오며, 탄식하고 집에 들어가니, 흥보 아내 거동 보소.』 → 판소리 창자의 말투가 남아 서술자가 독자에게 말을 거는 듯함'),
        ('서술자 개입', '『이놈 아주 거기서 계정을 먹더니라.』(인물 평가) / 『뉘 아니 슬퍼하리.』'),
        ('언어의 혼용', '서민층의 속어 ‘후레아들 놈들’ + 양반층의 한자어·고사 ‘아황’, ‘여영’ → 다양한 계층의 언어가 뒤섞임'),
    ], 'ov sm'),
    h2('핵심 구절 분석'),
    quotes([
        ('“애기 어멈, 게 있는가. … 대장부 한 걸음에 삼십 냥이 들어가네.”', '돈을 벌어 집으로 돌아온 흥보의 자부심과 당당함이 드러남'),
        ('본읍 좌수 대신으로 병영 가서 곤장 맞기로 삼십 냥에 결단하고', '죄를 지은 사람을 대신하여 매를 맞고 돈을 버는 것이 가능했던 ==당시의 시대상=='),
        ('“아버지 말씀을 들으니 호사가 큼직하오. … 오동철병 하나 사다 주오.”', '허황된 요구 ① — 아버지의 처지를 헤아리지 못하는 철없는 자식들'),
        ('조자룡이 강을 넘던 청총마나 있으면 … 몇 밤 자고 가잔 말가.', '병영까지 가는 길이 멀고 순탄하지 않음을 나타냄'),
        ('쳐다보니 대장이 지휘하는 깃발이요 내려다보니 순시하는 깃발이로다', '대구적 표현 / 이어지는 도군뢰의 외양 묘사로 ==엄숙한 병영==의 모습을 나타냄'),
        ('“나 말씀이오? 조선 제일 가난 흥보를 모르시오.”', '자신의 처지를 과장하여 드러냄'),
        ('“장자가 무엇하러 와 계시오?”', '흥보를 부자(장자)라 칭하며 자신이 더 가난한 사람임을 드러냄'),
        ('“그리 말고 서로 가난 자랑하여 아무라도 제일 가난한 사람이 팔아 갑세.”', '자랑의 대상이 되기 어려운 ‘가난’을 자랑하는 ==역설적인 상황=='),
        ('“얼씨구나 즐겁도다. 우리 낭군 병영 내려갔다 매 아니 맞고 돌아오니, 이런 영화 또 있을까.”', '흥보의 아내가 ==돈보다 남편의 안위를 더 중시==하고 있음이 드러남'),
        ('“배고픔을 생각하여 음식 노래 불러 보자. …”', '배고픔을 잊기 위해 음식 노래를 부름 = 가난한 처지로 인한 슬픔이 극대화됨'),
        ('아황 여영 설움이요, 홍곡가를 지어 내던 왕소군의 설움이요, …', '==중국 고사 속의 인물들==을 활용하여 자신의 설움을 강조함'),
        ('샘물같이 솟아 나오는 눈물 가랑비같이 흩뿌리며 목이 막혀 기절하더니', '직유법, 과장법'),
        ('“마음만 옳게 먹고 의롭지 않은 일 아니하면 장래 한때 볼 것이니 서러워 말고 살아나세.”', '앞으로 좋은 일이 생길 것을 암시함 — 고전 소설의 일반적인 주제인 ==‘권선징악(勸善懲惡)’=='),
        ('청산은 높이 솟아 있고 온갖 꽃이 화려하고 찬란하게 피어 있는 때', '인물의 슬픈 처지와 대조됨'),
    ]),
    '<div class="two">'
    + boxed('학습 활동 — 인물의 성격', '<ul><li><b>흥보</b>: 가장으로서의 책임감이 강하다.</li><li><b>흥보 아내</b>: 남편에 대한 애정이 깊다.</li><li><b>자식들</b>: 철이 없다.</li></ul>', 'note')
    + boxed('학습 활동 — 놀보에 대한 풍자', '<p>『놀보는 심사가 고약하여 사람마다 오장육보로되 놀보는 오장칠보였다.』</p><ul><li><b>풍자의 대상</b>: 놀보</li><li><b>풍자의 방법</b>: 심사가 고약한 놀보를 ‘심사보’라는 장기가 하나 더 있다는 의미로 ==‘오장칠보’==라고 우스꽝스럽게 표현하고, 심술궂은 악행을 구체적으로 나열하며 비웃음</li></ul>', 'note')
    + '</div>',
    boxed('학습 활동 — 가난 자랑 장면과 당대 사회', '<ul><li><b>웃음을 유발하는 까닭</b>: 인물들이 자신의 가난한 처지를 해학적이고 과장되게 표현하였기 때문</li><li><b>비판할 수 있는 문제점</b>: 돈으로 죄를 대신할 정도로 물질주의적 가치관이 팽배하고 윤리 의식이 약화되었으며 사회 질서가 무너졌다.</li></ul>', 'note'),
]

# ---------- 04 미스터 방 ----------
MB = [
    work_head('04', '채만식', '미스터 방', ['현대 소설', '풍자 소설', '공통국어2 1-(3) 학습 활동'], 'mb'),
    h2('작품 개관'),
    table([
        ('갈래', '단편 소설, 세태 소설, 풍자 소설'),
        ('성격', '풍자적, 현실 비판적'),
        ('시점', '전지적 작가 시점'),
        ('배경', '시간: 광복 직후 / 공간: 서울'),
        ('주제', '**권력을 좇아 자신의 이익만 추구하는 세태와 인간상 비판**'),
        ('특징', '당대 현실에 대한 비판의식을 드러냄 / 풍자의 대상이 되는 인물의 행적을 사실적으로 서술함'),
        ('앞부분 줄거리', '짚신 장수의 아들 방삼복은 길거리에서 신기료장수를 하며 살다가, ==광복 직후의 혼란기==에 기회를 엿보다 미군 장교 S 소위의 통역이 되어 권세를 누리게 된다. 한편 친일파 백 주사는 광복 후 군중들의 습격으로 재산을 모두 잃고 도망쳤다가 어느 날 우연히 방삼복을 만난다.'),
    ]),
    h2('한눈에 보는 권력의 위계와 이중적 태도'),
    fig(art.mb_power()),
    h2('등장인물'),
    table([
        ('미스터 방', '보잘것없이 살다가 광복 직후 미군 장교의 통역이 되어 권세를 누림 / 백 주사의 부탁을 흔쾌히 들어주겠다며 자신의 권력을 뽐냄 → ==자기 과시적이고 허세가 심함=='),
        ('백 주사', '친일 행위를 반성할 줄 모르고 빼앗긴 재산을 되찾는 것에만 급급함 / 과거에 얕잡아 보던 방삼복이 권력을 얻자 방삼복에게 굽신거리며 청탁함 → ==역사의식이 부족하고 탐욕스러움=='),
    ], 'ov sm'),
    h2('그림으로 보는 웃음 유발 장면'),
    fig(art2.mb_comic(), '양칫물이 쏟아지는 모습을 ==백절 폭포에 빗대어 과장==하고, S 소위에게 잘못을 비는 방삼복의 모습을 우스꽝스럽게 표현 → 방삼복의 허위가 폭로되어 통쾌함을 줌'),
    h2('핵심 구절 분석'),
    quotes([
        ('“자네가, 저, 저, 방, 방…….”', '출세하여 나타난 미스터 방에 대한 백 주사의 놀라움'),
        ('“허, 살 때가 됐답니다.”', '살 때: 전성기, 한창때'),
        ('옛날의 영화가 꿈이 되고, 일조에 몰락하여 가뜩이나 초상집 개처럼 초라한 자기가 또 한 번 어깨가 옴츠러듦을 느끼지 아니치 못하였다', '꿈(일장춘몽)·일조(하루아침) / 초상집 개: 돌보아 주는 이 없이 초췌한 사람을 비유한 말 / 어깨가 옴츠러듦: 자신감이 없음'),
        ('그 힘을 빌려 분풀이와 빼앗긴 재물을 도로 찾을 여망이 있을 듯싶었다', '백 주사가 불쾌함을 참은 이유 — ==미스터 방의 권세를 빌려 재산을 되찾기 위해=='),
        ('“머, 지금 당장이래두, 내 입 한 번만 떨어진다 치면, 기관총 들멘 엠피가 백 명이구 천 명이구 들끓어 내려가서, 들이 쑥밭을 만들어 놉니다, 쑥밭을.”', '미스터 방의 ==허세== / 엠피: 군사 경찰의 구실을 하는 병과, 또는 그런 군인'),
        ('“흰 말이 아니라 참 이승만 박사두 내 말 한마디면, 고만 다 제바리유.”', '백 주사의 부탁을 승낙하며 자신의 권세를 과시함'),
        ('미스터 방이 그 걸쭉한 양칫물을 노대 아래로 아낌없이 좍 뱉는 바로 그 순간이었다', '미스터 방이 양칫물을 뱉는 순간과 S 소위가 뒤로 물러나 얼굴을 드는 순간이 ==공교롭게 일치=='),
        ('일변 허둥지둥 버선발로 뛰쳐나와 손바닥을 싹싹 비비는 미스터 방의 턱을', '백 주사 앞에서와 달리 미군 앞에서는 꼼짝을 못하고 굽신거리는 미스터 방의 ==이중적인 모습=='),
        ('철컥 어퍼컷으로 한 대 갈겼더라고.', '미스터 방이 권세를 잃게 될 것을 암시함'),
    ]),
    boxed('해학과 풍자의 전통', '<p>「흥보전」에서 놀보의 심술을 ‘오장칠보’로 비꼬았듯이, 「미스터 방」에서는 권력에 기대어 허세를 부리는 인물을 우스꽝스럽게 그린다. → ==부정적인 인물을 우스꽝스럽게 그려 비꼬면서 비판하는 풍자의 전통==이 이어지고 있음을 확인할 수 있다.</p>', 'note'),
]


TK, WB, MID = sections2.make(dict(work_head=work_head, h2=h2, table=table, boxed=boxed, fig=fig, stages=stages, chars=chars,
                                    quotes=quotes, flow=flow, keypoints=keypoints, gtable=gtable))


# ---------- 앞쪽: 한눈에 보기 ----------
def overview(toc):
    cards = [
        ('tg', '01', '토공전', '작자 미상', '고전 소설 · 우화 소설', '강자의 횡포에 대한 비판과 약자의 생명권 옹호', '천상 백옥경의 송사 → 지위보다 진술의 우위'),
        ('ch', '02', '춘향전', '작자 미상', '판소리계 소설', '신분적 제약을 극복한 사랑과 정절', '옥중의 꿈(황릉묘) + 이 도령의 급제 교차'),
        ('hb', '03', '흥보전', '작자 미상', '판소리계 소설 · 국문 소설', '형제간의 우애와 권선징악 / 빈부 간의 갈등', '매품팔이 · 가난 자랑 → 해학과 풍자'),
        ('mb', '04', '미스터 방', '채만식', '단편 · 세태 · 풍자 소설', '권력을 좇아 자신의 이익만 추구하는 세태와 인간상 비판', '양칫물 → 백절 폭포, 위에는 굽신 아래에는 허세'),
        ('tk', '05', '탄궁가', '정훈', '가사', '궁핍한 삶에 대한 한탄과 가난을 분수로 받아들이는 안분지족의 태도', '생활 속 가난의 사실적 묘사 → 가난 귀신과의 대화 → 체념적 수용'),
        ('wb', '06', '흰 바람벽이 있어', '백석', '현대시', '가난하고 외로운 삶에 대한 성찰과 이를 고결한 운명으로 받아들이는 자세', '흰 바람벽 = 스크린 → 그리운 사람들 → 운명론적 자기 긍정'),
    ]
    c = ''
    for kind, no, t, a, g, th, pt in cards:
        pg = toc.get(t, '')
        c += (f'<div class="oc">{art.icon_card(kind)}<div class="ob"><div class="on">{no} <b>「{e(t)}」</b> <span>{e(a)}</span><i>{pg and f"p. {pg}"}</i></div>'
              f'<div class="og">{e(g)}</div><div class="ot"><b>주제</b> {e(th)}</div><div class="op"><b>포인트</b> {e(pt)}</div></div></div>')
    pansori = boxed('판소리계 소설이란?', '<p><b>개념</b>: 판소리의 대본인 판소리 사설이 소설로 정착된 작품 (「춘향전」, 「흥보전」)</p>'
                    '<ul><li>조선 후기의 ==서민 의식==을 폭넓게 담아냄</li><li>판소리의 영향으로 ==운율감==이 느껴지는 표현이 많이 나타나며, 판소리 창자의 말투가 남아 ==서술자가 독자에게 말을 거는 듯한 표현==이 자주 나타남</li>'
                    '<li>다양한 계층에서 사용하는 ==언어가 뒤섞여== 나타남 (서민층의 일상어·속어 + 양반층의 한자어·한문투)</li></ul>', 'note')
    mid = (f'<div class="oc midc"><div class="ob"><div class="on">07 <b>중세 국어 문법 — 개념 정리</b><i>{toc.get("중세 국어 문법", "") and "p. " + str(toc.get("중세 국어 문법"))}</i></div>'
           '<div class="ot">훈민정음 제자 원리 · 자음·모음 체계 · 표기법 · 어두 자음군 · 조사 · ㄱ 약화 · ㅎ 종성 체언 · 의문문 · 높임 · 명사형</div></div></div>')
    return (f'<section class="ovp"><div class="kicker">CONTENTS</div><h1 class="big">한눈에 보는 여섯 작품 + 중세 국어</h1>'
            f'<div class="ocs">{c}</div>{mid}{h2("먼저 알아 둘 개념")}{pansori}{fig(art.hs_concept())}</section>')


def final_table():
    rows = [
        ('토공전', '고전 소설, 우화 소설', '동물 의인화, 천상의 송사(재판) 장면, 고사 인용, 설의적 표현', '강자의 횡포에 대한 비판과 약자의 생명권 옹호'),
        ('춘향전', '고전 소설, 판소리계 소설', '꿈(전기적 장치), 황릉묘 모티프, 4·4조 율문체와 산문체, 옥중 장면과 급제 장면의 교차', '신분적 제약을 극복한 사랑과 정절'),
        ('흥보전', '판소리계 소설, 국문 소설', '과장과 열거, 운율감, 서술자 개입, 다양한 계층의 언어, 해학과 풍자', '형제간의 우애와 권선징악 / 빈부 간의 갈등'),
        ('미스터 방', '단편 소설, 세태 소설, 풍자 소설', '전지적 작가 시점, 과장된 비유(백절 폭포), 상황의 반전, 인물 행적의 사실적 서술', '권력을 좇아 자신의 이익만 추구하는 세태와 인간상 비판'),
        ('탄궁가', '가사', '유사한 통사 구조의 반복, 고사 인용, 설의법, 생활 속 궁핍의 사실적 묘사, 가난의 의인화와 대화 형식', '궁핍한 삶에 대한 한탄과 가난을 분수로 받아들이는 안분지족의 태도'),
        ('흰 바람벽이 있어', '현대시, 자유시', '흰 바람벽을 스크린처럼 쓰는 구성, ‘그런데’를 통한 시상 전환, 반복과 열거, 공감각적 심상', '가난하고 외로운 삶에 대한 성찰과 이를 고결한 운명으로 받아들이는 자세'),
    ]
    b = ''.join(f'<tr><th>「{e(a)}」</th><td>{e(g)}</td><td>{e(p)}</td><td><b>{e(th)}</b></td></tr>' for a, g, p, th in rows)
    return (f'<section class="pg"><div class="kicker">FINAL CHECK</div><h1 class="big">여섯 작품 최종 점검</h1>'
            f'<table class="cmp"><thead><tr><th>작품</th><th>갈래</th><th>핵심 장치·표현</th><th>주제</th></tr></thead><tbody>{b}</tbody></table>'
            + boxed('시험 직전 체크', '<ul>'
                    '<li>「토공전」: 판결은 ==지위가 아니라 진술의 우위==로 결정 / ‘하늘이 망해놓은 화’는 용왕의 실패(옥황과의 새 갈등 예고 ✕)</li>'
                    '<li>「춘향전」: 도련님의 약속을 말한 사람은 ==향단== / 춘향은 꿈을 ==비관적으로== 해석(‘내가 죽을 꿈이로다’) / 태평과 = 상황 반전 예고</li>'
                    '<li>「흥보전」: 흥보 아내는 매를 맞지 않고 돌아온 남편을 보고 ==기뻐함== / 가난 자랑 = 역설적 상황 / ‘이놈 아주 거기서 계정을 먹더니라’ = 서술자 개입</li>'
                    '<li>「미스터 방」: 백 주사가 불쾌함을 참은 이유 = ==재산을 되찾기 위해== / 미군 앞에서 굽신 = 이중적 모습 / 어퍼컷 = 권세 상실 암시</li>'
                    '<li>「탄궁가」: ‘온가지로 협박’하는 주체는 ==가난 귀신== / [C] 종의 반응 = 종들 사이 갈등 ✕ / ‘네 말도 다 옳도다’ = 인식의 전환 → 체념적 수용</li>'
                    '<li>「흰 바람벽이 있어」: ‘높고’ = 자기 긍정 / [B]·[C]는 그리움(소외된 사람들에 대한 연민 ✕) / ‘오늘 저녁’ = 내적 성찰의 시간</li>'
                    '<li>두 작품 모두 ‘하늘’이 운명을 정함 — 흰 바람벽은 ==동질감에서 위안==(긍정적 수용), 탄궁가는 ==비교에서 절망==(체념적 수용)</li>'
                    '</ul>', 'keyb')
            + '</section>')


CSS = f'''
@page{{size:A4;margin:17mm 15mm 16mm}}
html,body{{margin:0;padding:0;background:#fff}}
body{{font-family:'NanumBarunGothic','Noto Sans CJK KR',sans-serif;font-size:9.6pt;line-height:1.62;color:#1c2333;-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all}}
.pg{{break-before:page}}
b{{font-weight:700;color:#29334A}}
.hl{{background:linear-gradient(transparent 58%,#E6DCCF 58%);font-weight:700;color:#29334A}}
.q{{font-family:'NanumMyeongjo',serif}}
.kicker{{font-family:'NanumSquare';font-weight:800;font-size:8.5pt;letter-spacing:2.5px;color:#9a8470;border-bottom:.6pt solid #BDA895;padding-bottom:1mm;margin-bottom:2mm}}
h1.big{{font-family:'NanumSquare';font-weight:800;font-size:20pt;color:#29334A;margin:0 0 4mm}}
.wh{{display:flex;align-items:center;gap:4mm;border-bottom:2pt solid #29334A;padding-bottom:2.5mm;margin-bottom:3mm}}
.wno{{font-family:'NanumSquare';font-weight:800;font-size:28pt;color:#BDA895;line-height:1}}
.wt{{flex:1}}
.wa{{font-family:'NanumSquare';font-size:9.5pt;color:#6b7387;font-weight:700}}
h1.wtitle{{font-family:'NanumSquare';font-weight:800;font-size:22pt;color:#29334A;margin:.3mm 0 1.2mm;line-height:1.15}}
.tag{{display:inline-block;font-family:'NanumSquare';font-weight:700;font-size:8pt;color:#29334A;background:#F6F2EC;border:.6pt solid #BDA895;border-radius:10px;padding:.3mm 2.6mm;margin-right:1.5mm}}
svg.ico{{width:19mm;height:19mm;flex:0 0 19mm}}
svg.art{{width:100%;height:auto;display:block}}
svg.banner{{margin-bottom:3mm}}
h2{{font-family:'NanumSquare';font-weight:800;font-size:12pt;color:#29334A;margin:4.5mm 0 2mm;display:flex;align-items:baseline;gap:2mm;break-after:avoid}}
h2 span{{border-left:4pt solid #BDA895;padding-left:2mm}}
h2 em{{font-style:normal;font-size:9pt;color:#9a8470}}
table{{width:100%;border-collapse:collapse;break-inside:avoid}}
table.ov th{{width:19mm;background:#29334A;color:#fff;font-family:'NanumSquare';font-weight:700;font-size:9pt;padding:1.6mm 2mm;border-bottom:.6pt solid #fff;vertical-align:middle}}
table.ov td{{padding:1.6mm 3mm;border-bottom:.6pt solid #E6DCCF;background:#fff}}
table.ov tr:nth-child(even) td{{background:#FBF9F6}}
table.ov.sm th{{width:25mm}}
.bogi,.note,.keyb{{border:1pt solid #BDA895;border-radius:2.5mm;padding:2.5mm 3.5mm 1.8mm;margin:3mm 0;break-inside:avoid;background:#FBF9F6}}
.bogi .bt,.note .bt,.keyb .bt{{font-family:'NanumSquare';font-weight:800;font-size:10pt;color:#29334A;margin-bottom:1.2mm}}
.bogi p,.note p{{margin:0 0 1.2mm}}
.bogi p{{font-family:'NanumMyeongjo';font-size:9.3pt;line-height:1.7}}
.note ul,.keyb ul{{margin:0;padding-left:4.5mm}}
.note li,.keyb li{{margin-bottom:.8mm}}
.keyb{{background:#29334A;border-color:#29334A;color:#fff}}
.keyb .bt{{color:#BDA895}}
.keyb b{{color:#E6DCCF}}
.keyb .hl{{background:none;color:#BDA895}}
.kp{{display:flex;gap:3mm;padding:1.2mm 0;border-top:.5pt solid #3e4a66}}
.kp:first-of-type{{border-top:none}}
.kk{{flex:0 0 18mm;font-family:'NanumSquare';font-weight:800;color:#BDA895}}
.two{{display:flex;gap:3mm}}
.two>div{{flex:1;margin:2mm 0}}
.two>table{{flex:1;margin:1.5mm 0 2.5mm}}
table.gt{{margin:1.5mm 0 2.5mm}}
table.gt th{{background:#29334A;color:#fff;font-family:'NanumSquare';font-weight:700;font-size:8.8pt;padding:1.3mm 2mm;border:.6pt solid #29334A}}
table.gt td{{border:.6pt solid #E6DCCF;padding:1.2mm 2mm;font-size:9pt;line-height:1.5}}
table.gt td:first-child{{background:#F6F2EC;font-weight:700;color:#29334A}}
p.pt{{margin:1mm 0 2.5mm;font-size:9.2pt}}
.mid{{font-family:'NanumBarunGothic YetHangul','NanumBarunGothic',sans-serif}}
.mid table.gt td{{text-align:left}}
.midc{{margin-bottom:2mm}}
.keep{{break-inside:avoid}}
.midc .ot{{margin-top:1mm}}
figure{{margin:1mm 0 2.5mm;break-inside:avoid}}
figcaption{{font-size:8.8pt;color:#3e4a66;margin-top:1.2mm;padding-left:2mm;border-left:2pt solid #E6DCCF}}
.stages{{border:1pt solid #29334A;border-radius:2.5mm;overflow:hidden;break-inside:avoid}}
.st{{display:flex;border-top:.6pt solid #E6DCCF}}
.st:first-child{{border-top:none}}
.sk{{flex:0 0 14mm;background:#29334A;color:#BDA895;font-family:'NanumSquare';font-weight:800;display:flex;align-items:center;justify-content:center;border-top:.6pt solid #3e4a66}}
.st:first-child .sk{{border-top:none}}
.sv{{padding:1.4mm 3mm}}
.chars{{display:grid;grid-template-columns:1fr 1fr;gap:2.5mm}}
.ch{{border:1pt solid #E6DCCF;border-radius:2.5mm;padding:2mm 3mm 1mm;break-inside:avoid}}
.cn{{font-family:'NanumSquare';font-weight:800;color:#29334A;font-size:10.5pt;margin-bottom:.8mm;border-bottom:1.4pt solid #BDA895;display:inline-block}}
.ch ul{{margin:0;padding-left:4mm}}
.ch li{{margin-bottom:.6mm}}
table.qt{{break-inside:auto}}
table.qt th{{background:#29334A;color:#fff;font-family:'NanumSquare';font-weight:700;font-size:9pt;padding:1.4mm 2mm}}
table.qt td{{padding:1.15mm 2.5mm;font-size:9.1pt;line-height:1.5;border-bottom:.6pt solid #E6DCCF;vertical-align:top}}
table.qt tr{{break-inside:avoid}}
td.qq{{width:47%;font-family:'NanumMyeongjo';font-size:9pt;background:#FBF9F6;border-right:.6pt solid #E6DCCF}}
ol.flow{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:1.8mm 3mm;break-inside:avoid}}
ol.flow li{{display:flex;gap:2mm;align-items:flex-start;border:1pt solid #E6DCCF;border-radius:2mm;padding:1.5mm 2.5mm}}
.fn{{flex:0 0 5.5mm;height:5.5mm;border-radius:50%;background:#29334A;color:#BDA895;font-family:'NanumSquare';font-weight:800;font-size:8.5pt;display:flex;align-items:center;justify-content:center;margin-top:.4mm}}
.ocs{{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-bottom:2mm}}
.oc{{display:flex;gap:3mm;border:1pt solid #BDA895;border-radius:3mm;padding:3mm;background:#fff}}
.oc svg.ico{{width:16mm;height:16mm;flex:0 0 16mm}}
.on{{font-family:'NanumSquare';font-size:9pt;color:#9a8470;font-weight:800}}
.on b{{font-size:12.5pt}}
.on span{{color:#6b7387;font-weight:700;font-size:8.5pt}}
.on i{{font-style:normal;float:right;color:#29334A}}
.og{{font-family:'NanumSquare';font-weight:700;font-size:8.5pt;color:#3e4a66;margin:.5mm 0 1mm}}
.ot,.op{{font-size:8.8pt;line-height:1.5;margin-bottom:.6mm}}
.ot b,.op b{{display:inline-block;background:#29334A;color:#fff;font-size:7.5pt;border-radius:2px;padding:0 1.3mm;margin-right:1mm}}
.op b{{background:#BDA895;color:#29334A}}
table.cmp th,table.cmp td{{border:.6pt solid #BDA895;padding:2.2mm 2.5mm;vertical-align:middle}}
table.cmp thead th{{background:#29334A;color:#fff;font-family:'NanumSquare'}}
table.cmp tbody th{{background:#F6F2EC;font-family:'NanumSquare';color:#29334A;width:20mm}}
table.cmp td:nth-child(2){{width:28mm}}
'''

COVER = '''<!doctype html><html><head><meta charset="utf-8"><style>@page{{size:A4;margin:0}}html,body{{margin:0}}
.cv{{position:relative;width:210mm;height:297mm;background:#fff url('file://{img}') no-repeat;background-size:210mm 297mm;overflow:hidden}}
.l{{position:absolute;right:14mm;bottom:21mm;text-align:right;font-family:'NanumSquare';font-weight:800;color:#29334A}}
.l1{{font-size:19pt;margin-bottom:5.5mm}}.l2{{font-size:21pt}}
.t{{position:absolute;left:15mm;bottom:18.5mm;font-family:'NanumSquare';font-weight:800;font-size:31pt;color:#29334A}}</style></head>
<body><div class="cv"><div class="l"><div class="l1">{l1}</div><div class="l2">{l2}</div></div><div class="t">{tag}</div></div></body></html>'''

PRINT_JS = r'''
const { chromium } = require('playwright');
(async () => {
  const [,, inp, out, head] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + inp, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  const opt = { path: out, format: 'A4', printBackground: true, preferCSSPageSize: true };
  if (head) Object.assign(opt, { displayHeaderFooter: true,
    headerTemplate: `<div style="width:100%;margin:0 15mm;padding-bottom:1.2mm;border-bottom:.5pt solid #BDA895;display:flex;justify-content:space-between;font-family:'NanumSquare';font-size:7.5pt;color:#6b7387"><span style="font-weight:800;color:#29334A;letter-spacing:1px">RICH ACADEMY</span><span>${head}</span></div>`,
    footerTemplate: `<div style="width:100%;margin:0 15mm;display:flex;justify-content:space-between;font-family:'NanumSquare';font-size:7.5pt;color:#6b7387"><span>이재규T</span><span style="font-weight:800;color:#29334A"><span class="pageNumber"></span></span></div>` });
  await p.pdf(opt); await b.close();
})();
'''


def render(html_text, out, tmp, head=''):
    hp = os.path.join(tmp, 'x.html'); open(hp, 'w').write(html_text)
    js = os.path.join(tmp, 'p.js'); open(js, 'w').write(PRINT_JS)
    subprocess.run(['node', js, hp, out, head], check=True)


def doc(toc):
    secs = [overview(toc)]
    for part in (TG, CH, HB, MB, TK, WB):
        secs.append('<section class="pg">' + ''.join(part) + '</section>')
    secs.append('<section class="pg mid">' + ''.join(MID) + '</section>')
    secs = [mk(s) for s in secs]
    secs.append(final_table())
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(secs)}</body></html>'


def main():
    with tempfile.TemporaryDirectory() as tmp:
        toc = {}
        for _ in range(2):   # 작품 시작 쪽 찾기(쪽 번호는 표지 다음 쪽부터 1)
            render(doc(toc), f'{tmp}/b.pdf', tmp, HEAD)
            txt = [re.sub(r'[\s\x01]+', '', p.extract_text() or '') for p in PdfReader(f'{tmp}/b.pdf').pages]
            new = {}
            for t in ('토공전', '춘향전', '흥보전', '미스터방', '탄궁가', '흰바람벽이있어'):
                key = f'「{t}」'
                name = {'미스터방': '미스터 방', '흰바람벽이있어': '흰 바람벽이 있어'}.get(t, t)
                new[name] = next(i + 1 for i in range(1, len(txt)) if key in txt[i])
            new['중세 국어 문법'] = next(i + 1 for i in range(1, len(txt)) if '중세국어문법—개념정리' in txt[i])
            if new == toc: break
            toc = new
        render(COVER.format(img=os.path.join(ROOT, 'brand', 'cover_all_around_korean_navy.jpg'), l1='부산외고 1학년 기말고사 대비',
                            l2='문학·중세 국어 최종 요약 자료', tag='국어'), f'{tmp}/c.pdf', tmp)
        w = PdfWriter()
        for f in (f'{tmp}/c.pdf', f'{tmp}/b.pdf'):
            for p in PdfReader(f).pages: w.add_page(p)
        out = os.path.join(OUTDIR, TITLE + '.pdf')
        w.write(out)
        print('ok', out, len(w.pages), 'pages', toc)


if __name__ == '__main__':
    main()
