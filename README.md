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

자동 검증: `python3 -m unittest -v`. 임시 저장소의 합성 변경으로 실제 Gemini 호출한 결과는 `실행증거.txt`와 `파라미터-반복증거.txt`에 있습니다. GitHub에 비공개 저장소로 업로드했으므로 평가자가 접근하려면 별도 권한이 필요합니다. 학습자의 설명 능력은 별도 확인이 필요합니다.
