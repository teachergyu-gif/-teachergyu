"""띠 다듬은 사본 미리 만들기(병렬): python3 prep_trim.py q 2020_03 ... / python3 prep_trim.py h 2020_03 ..."""
import sys
import compose
for e in sys.argv[2:]:
    (compose.src if sys.argv[1] == 'q' else compose.hsrc)(e)
    print('trim', sys.argv[1], e, flush=True)
