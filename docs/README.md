# Git 변경 초안 생성기

Python 3.10 이상과 Git이 필요합니다. 프로젝트 루트에서 실행합니다.

```sh
export AI_API_KEY='발급받은 Gemini 키'
python3 main.py commit --safe-mode
python3 main.py pr --safe-mode --model 모델명 --temperature 0.3 --max-tokens 500
```

Gemini `generateContent` REST API를 사용합니다. 기본 모델은 `gemini-2.5-flash`이며 `--model` 또는 `AI_MODEL`로 바꿀 수 있습니다. Python 표준 라이브러리만 사용합니다. 키를 파일이나 저장소에 넣지 마세요. [Gemini API 문서](https://ai.google.dev/api/generate-content)를 참고했습니다.

안전 모드는 상태 10줄과 diff 200줄로 전송 범위를 제한합니다. 이 제한은 비밀정보를 제거하지 않으므로 전송 전에 변경 내용을 반드시 확인하세요. 새 파일만 변경된 경우 Git에서 먼저 스테이징하세요. 생성된 제목은 길이 제한에 맞게 자르고, PR의 누락 섹션에는 직접 작성해야 한다는 표시를 넣습니다. 뜻이 잘릴 수 있으므로 생성 결과를 검토 후 직접 적용합니다. 실행당 API 요청은 한 번이며 요금은 제공자 정책에 따릅니다.

출력 형식 예시(설명용):

```text
--- COMMIT ---
Add input validation
----------------
--- PR ---
Add input validation
## Why
- 입력 오류를 다루기 위해
## What
- 검증을 추가
## How to Test
- 검증 방법을 확인
----------------
```

자동 검증: `python3 -m unittest discover -s tests -v`. 임시 저장소의 합성 변경으로 실제 Gemini 호출한 결과는 `run-evidence.txt`, `temperature-evidence.txt`, `token-limit-evidence.txt`에 있습니다. 이 저장소는 공개되어 있습니다. 학습자의 설명 능력은 별도 확인이 필요합니다.

Codex의 Stop/SubagentStop 훅을 `.codex/hooks.json`에 설정했다. 자동 검증 실패 시 이어서 수정하도록 요청하며, 수동 평가 미확인은 `tests/completion-check.sh`가 비영 종료로 표시한다. 훅은 프로젝트를 작업 루트로 열고 Codex에서 검토·신뢰해야 실행되며, 실제 자동 발동은 아직 확인하지 못했다. 정상 입력 및 임시 복사본에서 테스트를 고의로 실패시킨 경우 각각 알림과 차단 결정을 확인했다.
바보바보
로컬 단위 테스트 파일 `tests/test_main.py`는 로컬 작업 공간에서 관리합니다. 공개 저장소에는 실행 기록과 완료 점검 스크립트가 포함됩니다.
