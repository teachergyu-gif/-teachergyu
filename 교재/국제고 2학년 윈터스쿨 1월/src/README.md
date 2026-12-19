# 국제고 2학년 윈터스쿨 1월 교재: 학원 자료 양식 시험판

원본 한글 파일(`원본/`)의 1단원(2019-9평 CDS 프리미엄)을 `brand/RICH_자료양식_강사용_v1.0.md`대로 Word로 다시 짠 것.

- 순서: `python3 hwp_extract.py Section0` → `python3 extract.py` → `python3 make.py <파일 이름>`
- 문제는 함초롬돋움 8.5pt 2단, 어휘와 사고구술은 나눔바른고딕 1단, 문제 해설은 나눔바른고딕 2단.
- 글꼴: 나눔바른고딕(fonts-nanum), 함초롬돋움(npm `@noonnu/hcr-dotum`의 woff를 ttf로 바꿔 설치, 굵게는 합성).
- PDF는 LibreOffice로 뽑는다. LibreOffice는 Word의 한글 어절 줄 나눔, 한글과 영문 사이 간격 끔 설정을 읽지 않으므로
  `topdf.py`가 출력용 사본에서만 간격 설정을 끄고, 어절 중간에서 줄이 나뉜 곳 앞에 줄바꿈을 넣어 다시 뽑는다(배포용 docx는 그대로).
- `make.py`는 1쪽 두 단 아래 여백을 재서 절반을 지문 문단 사이와 문항 사이에 나눈다.
- 원본 수정 내역: `fixlog.txt`.
