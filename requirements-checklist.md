# B3-2 명세 필수 요구 검증표

기준: `../미션 명세.md`의 절 번호. `통과`는 적힌 범위의 실행 또는 파일 확인을 의미하며 학습자의 설명 능력을 뜻하지 않는다. 검증 방법과 실제 증거를 각 행에 적었다. 모의 API와 실제 Gemini 호출을 구별한다.

| 명세 위치 | 개별 필수 요구 | 검증 방법·실제 증거 | 상태 |
|---|---|---|---|
| 2.1, 4.1 | Git 프로젝트 루트에서 Python CLI 실행 | 임시 Git 저장소에서 실제 CLI; `run-evidence.txt`, `test_real_git_clean_and_changed` | 통과 |
| 4.1 | Git 초기화된 루트가 아니면 거부 | 임시 Git 저장소의 하위 디렉터리에서 `collect_changes` 오류 확인, `test_real_git_clean_and_changed` | 통과 |
| 4.1 | `git status` 수집·변경 파일 목록 확인 | 실제 Git 수집 테스트, CLI 출력 테스트 `test_cli_outputs_and_options_with_mocked_api` | 통과 |
| 4.1 | `git diff`로 변경 텍스트 수집 | 임시 Git 저장소의 `+after` 확인, `test_real_git_clean_and_changed` | 통과 |
| 4.1 | 변경이 없으면 안내 후 종료 | 임시 Git 저장소 실제 CLI 실행, `test_real_git_clean_and_changed` | 통과 |
| 4.2, 7 | 키는 환경변수로만 설정 | `main.py`의 `AI_API_KEY` 읽기와 소스 검토; 키 미설정 `test_missing_key_and_api_failure` | 통과 |
| 2.1, 4.2 | 실제 AI API 호출과 생성 텍스트 출력 | 합성 diff의 Gemini 실제 호출, `run-evidence.txt` | 통과 |
| 4.2 | API 실패 시 원인 포함 오류 | 모의 HTTP 401·네트워크 실패 테스트 `test_missing_key_and_api_failure`; 실제 인증 실패는 미실행 | 통과 |
| 4.2 | 모델 CLI 옵션과 기본값 | `--model` 옵션, `main.py`; 테스트에서 모의 API로 인자 확인 | 통과 |
| 4.2 | temperature CLI 옵션과 기본값 | `--temperature` 옵션과 모의 API 인자 테스트; `temperature-evidence.txt` | 통과 |
| 4.2 | max-tokens CLI 옵션과 기본값 | `--max-tokens` 옵션과 모의 API 인자 테스트; `token-limit-evidence.txt` | 통과 |
| 4.3 | `commit` 명령이 커밋 제목 생성·출력 | 실제 Gemini 출력 `run-evidence.txt` | 통과 |
| 4.3 | 커밋 제목이 변경 요약을 기반으로 함 | before→after 합성 변경과 생성된 제목 대조, `run-evidence.txt` | 통과 |
| 4.3 | 커밋 제목 한 줄 필수 | `format_draft`, `test_format_draft_repairs_structure_without_claiming_tests` 및 실제 출력 | 통과 |
| 4.3 | 본문이 있으면 파일 언급 또는 변경 불릿 포함 | 본문 미출력: `format_draft`가 제목만 반환하므로 조건 비해당 | 통과 |
| 4.3 | 커밋 초안을 복사할 수 있도록 터미널에 출력 | 실제 `run-evidence.txt` | 통과 |
| 4.4 | `pr` 명령이 제목과 본문을 출력 | 실제 `run-evidence.txt` | 통과 |
| 4.4 | PR 제목 한 줄 | `format_draft`와 실제 출력 `run-evidence.txt` | 통과 |
| 4.4 | Why 헤더 및 최소 한 불릿 | `validate`, `test_pr_structure_and_title_limits`, 실제 출력 | 통과 |
| 4.4 | What 헤더 및 최소 한 불릿 | `validate`, 같은 테스트와 실제 출력 | 통과 |
| 4.4 | How to Test 헤더 및 최소 한 불릿 | `validate`, 같은 테스트와 실제 출력 | 통과 |
| 4.5 | 커밋 제목 최대 72자 | 후처리·검증 `test_format_draft_repairs_structure_without_claiming_tests` | 통과 |
| 4.5 | PR 제목 최대 80자 | 후처리·검증 같은 테스트 | 통과 |
| 4.5 | PR 필수 헤더와 각 불릿을 후처리 또는 재생성 | `format_draft`가 누락 시 '확인 필요' 삽입, 형식 테스트. 내용의 사실성은 사람 확인 필요 | 통과 |
| 4.5 | 최종 출력은 구분선·헤더로 구획 | 실제 출력 `run-evidence.txt` | 통과 |
| 2.2, 4.6 | 소스와 이력이 GitHub에 업로드 | 공개 저장소 `https://github.com/cauchy-P/codyssey-b3-2-git-draft`, 원격 HEAD 확인 기록 | 통과 |
| 2.3, 4.6 | README 설치 및 실행 방법 | `README.md`의 Python·Git 요구와 실행 예 | 통과 |
| 2.3, 4.6 | README 키 환경변수 설정 방법 | `README.md`의 `AI_API_KEY` 예 | 통과 |
| 2.3, 4.6 | README 커밋 명령 사용 예 | `README.md`의 `commit` 예 | 통과 |
| 2.3, 4.6 | README PR 명령 사용 예 | `README.md`의 `pr` 예 | 통과 |
| 2.3, 4.6 | README 커밋 출력 예 | `README.md` 출력 형식 예 | 통과 |
| 2.3, 4.6 | README PR 제목·본문 출력 예 | `README.md` Why/What/How to Test 예 | 통과 |
| 2.3, 4.6 | README 민감정보 대응 또는 비용 안내 | `README.md` 전송 전 검토와 제한·비용 설명 | 통과 |
| 6, 7 | Python 3.10 이상·터미널 프로그램 | Python 3.13에서 실제 테스트 통과, 표준 라이브러리 CLI. Python 3.10 자체의 호환성은 별도 확인하지 않음 | 통과 |
| 7 | Git 입력 수집 범위는 status·diff | `collect_changes` 소스 확인. 루트 확인용 `rev-parse`는 변경 수집 명령이 아님 | 통과 |
| 7 | 초안만 출력, 원격 자동 반영 기능 없음 | `main.py` 검토: push·PR 생성 호출 없음 | 통과 |
| 7 | 안전 모드로 diff 일부만 전송 | `limited_context` 앞 200줄 제한, `test_context_limit` | 통과 |
| 7 | 민감정보가 프롬프트에 들어가지 않도록 주의 | README에 전송 전 점검을 안내. 이 구현의 줄 제한은 마스킹하지 않아 자동 방지는 보장하지 않음 | 미확인 |
| 7 | 생성 결과는 사용자가 검토 후 적용 | `README.md` 검토 안내; 사용자의 실제 검토는 확인 전 | 미확인 |
| 3.1–3.5 | 학습자가 API·파라미터·Git 입력·프롬프트·출력 검증을 설명 | `lecture.md`, `peer-review-study.md`로 준비; 학습자의 실제 구술 확인 전 | 미확인 |

평가 기준의 파라미터 차이 재현성도 미확인이다. 두 차례씩 실행한 `temperature-evidence.txt`, `token-limit-evidence.txt`에서는 출력이 달랐지만 같은 설정에서도 변하고 일정한 방향은 관찰되지 않았다. 이는 설정의 인과를 입증하지 않는다.

## 권장·보너스 구분

커밋 제목 50자 이내와 호출 횟수 제한은 권장(최대 72자는 필수)이다. 5절의 실제 PR, 컨벤션 커스터마이징, 안전 모드 고도화는 보너스이므로 수행하지 않았다. Codex 훅은 명세 자체가 아닌 공통 작업 지침이며 신뢰 후 자동 발동 여부는 미확인이다.
