"""One-shot cover: render PDF + preview PNG, then commit & push.
Usage:
  python3 covers/new_cover.py concept "<폴더>/<파일명>.pdf" "<제목>" "<학교 학년>" "<과목>"   (자모 계단과 리본)
  python3 covers/new_cover.py homework "<폴더>/<파일명>.pdf" "<제목>" "<학교 학년>" "<과목>" ["1권|2017년 3월 ~ 2019년 6월"]   (과제장 민트)
  python3 covers/new_cover.py lecture "<폴더>/<파일명>.pdf" <sky|sunset> "<제목>" "<위 작은 줄>" "<부제>" "<아래 강조 줄>"   (특강 표지)
  python3 covers/new_cover.py concept-old ...   (예전 남색 표지)
  python3 covers/new_cover.py monthly "<폴더>/<파일명>.pdf" "<문구>"
Paths are relative to covers/. Fonts/playwright come from the session scratchpad node_modules."""
import os, subprocess, sys

COV = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(COV)
import glob
NM = os.environ.get("COVER_NM") or next(iter(sorted(glob.glob("/tmp/claude-0/*/*/scratchpad/node_modules/@kfonts"), key=os.path.getmtime, reverse=True)), "/@kfonts").rsplit("/@kfonts", 1)[0]
OLD_NM = "/tmp/claude-0/-home-user--teachergyu/ccaedf91-0008-5bf5-a455-13038ab5cfd7/scratchpad/node_modules"
env = dict(os.environ, FONT_DIR=NM, NODE_PATH=NM)

kind, rel = sys.argv[1], sys.argv[2]
out = os.path.join(COV, rel)
os.makedirs(os.path.dirname(out), exist_ok=True)

if kind == "concept":  # 개념 표지 = v4 8번 '자모 계단과 리본' (2026-12 통일)
    l1, l2, tag = sys.argv[3:6]
    import shutil, tempfile
    tmp = tempfile.mkdtemp(dir=os.path.dirname(NM))
    subprocess.run(["python3", os.path.join(COV, "v4", "make_v4.py"), l1, l2, tag, tmp, "8"], check=True)
    shutil.move(os.path.join(tmp, "08 자모 계단과 리본.pdf"), out)
    shutil.rmtree(tmp)
    label = f"{l2} {l1}"
elif kind == "homework":  # 과제장 표지 = v4 10번 '과제장 민트' (2026-12 확정); 6번째 값(선택) = 덧붙임 줄 "1권|2017년 3월 ~ 2019년 6월"
    l1, l2, tag = sys.argv[3:6]
    if len(sys.argv) > 6:
        os.environ["COVER_EXTRA"] = sys.argv[6]
    import shutil, tempfile
    tmp = tempfile.mkdtemp(dir=os.path.dirname(NM))
    subprocess.run(["python3", os.path.join(COV, "v4", "make_v4.py"), l1, l2, tag, tmp, "10"], check=True)
    shutil.move(os.path.join(tmp, "10 과제장 민트.pdf"), out)
    shutil.rmtree(tmp)
    label = f"{l2} {l1}"
elif kind == "lecture":  # 특강 표지 (하늘/노을 + 빛망울): theme(sky|sunset) 제목 위작은줄 부제 아래강조줄
    theme, title, eyebrow, sub, foot = sys.argv[3:8]
    subprocess.run(["python3", os.path.join(COV, "lecture", "make_lecture.py"), out, theme, title, eyebrow, sub, foot], check=True)
    label = f"{foot} {title}"
elif kind == "concept-old":  # 예전 남색 ALL AROUND KOREAN 표지
    l1, l2, tag = sys.argv[3:6]
    subprocess.run(["python3", os.path.join(COV, "make_cover.py"), out, l1, l2, tag], check=True, env=env)
    label = f"{l2} {l1}"
else:
    text = sys.argv[3]
    tpl = open(os.path.join(COV, "부산외고 2학년", "monthly_cover.html"), encoding="utf-8").read()
    page = (tpl.replace(OLD_NM, NM).replace("/home/user/-teachergyu/", R + "/")
               .replace("부산외고 2학년 2025학년도 6월 변형문제", text))
    src = os.path.join(os.path.dirname(out), ".monthly_tmp.html")
    open(src, "w", encoding="utf-8").write(page)
    js = """const { chromium } = require('playwright-core');
(async () => { const b = await chromium.launch({executablePath:'/opt/pw-browsers/chromium', args:['--allow-file-access-from-files']});
 const p = await b.newPage(); await p.goto('file://' + process.argv[1]); await p.evaluate(() => document.fonts.ready);
 await p.pdf({path: process.argv[2], format:'A4', printBackground:true, preferCSSPageSize:true}); await b.close(); })();"""
    subprocess.run(["node", "-e", js, src, out], check=True, env=env)
    os.remove(src)
    label = text

png = os.path.join(os.path.dirname(NM), "preview")
subprocess.run(["pdftoppm", "-png", "-r", "50", "-singlefile", out, png], check=True)
print("wrote", out, "\npreview", png + ".png")

subprocess.run(["git", "-C", R, "add", "covers"], check=True)
msg = f"{label} 표지 추가\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_016r59Tk41juewQugUdkdmUS"
subprocess.run(["git", "-C", R, "-c", "user.name=teachergyu", "-c", "user.email=teachergyu@naver.com", "commit", "-q", "-m", msg], check=True)
subprocess.run(["git", "-C", R, "push", "-q", "-u", "origin", "HEAD"], check=True)
print("pushed")
