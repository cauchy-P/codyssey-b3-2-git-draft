#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
test -f tests/test_main.py || { printf '%s\n' '테스트 파일이 없습니다: tests/test_main.py' >&2; exit 1; }
python3 -m unittest discover -s tests -v || exit 1
printf '%s\n' '미확인: 파라미터 변경 효과 재현성, 학습자 설명 평가.' >&2
exit 1
