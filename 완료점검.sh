#!/bin/sh
cd "$(dirname "$0")" || exit 1
python3 -m unittest -v || exit 1
printf '%s\n' '미확인: 파라미터 차이 반복 재현성, GitHub 제출, 학습자 설명 평가.' >&2
exit 1
