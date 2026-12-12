# 참고 자료 및 제출 구조 비교

각 참고 저장소의 GitHub 기본 브랜치와 로컬 복사본의 HEAD가 일치함을 확인했다. 아래는 파일 구조 비교이며, 상대방의 모든 기능 완성도를 검증한 결과는 아니다.

| 구분 | 주요 구성 | 자체 작업과 차이 |
|---|---|---|
| 이상원 | `src`, `tests`, `docs`, `presentation`, `scripts`, 패키지 설정과 Makefile | 패키지·발표 자료가 분리되어 있다. 자체 작업은 단일 CLI와 표준 라이브러리 테스트, 실제 호출 텍스트 증거에 집중했다. |
| 백예진 | `gitgen`, `tests`, `docs`, `main.py`, 의존성 목록 | 기능별 패키지가 있고 사용 설명이 자세하다. 자체 작업은 함수 단위로 책임을 분리하고 별도 의존성을 두지 않았다. |
| 자체 | `main.py`, `test_main.py`, 평가·실행 증거 문서, Codex 훅 | Gemini 실제 호출 결과를 별도 텍스트로 기록했다. 업로드한 저장소는 비공개여서 평가자에게 별도 접근 권한이 필요하다. |

참고 GitHub 저장소: [이상원](https://github.com/shannonlee-dev/git-ai-assistant), [백예진](https://github.com/bllancck/B3-2.git-ai-generator). 실제 제출: [자체 저장소](https://github.com/cauchy-P/codyssey-b3-2-git-draft).
