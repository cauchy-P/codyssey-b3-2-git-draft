"""Generate reviewable Git messages using the Gemini API."""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request


def git(*args):
    result = subprocess.run(['git', *args], text=True, capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or 'Git 명령 실패')
    return result.stdout


def collect_changes():
    if git('rev-parse', '--show-toplevel').strip() != os.path.realpath(os.getcwd()):
        raise ValueError('Git 프로젝트 루트에서 실행하세요.')
    status = git('status', '--short')
    diff = git('diff', 'HEAD', '--')
    return status, diff


def limited_context(status, diff):
    # A bounded diff is the required safe-mode option; review before sending.
    return '\n'.join(status.splitlines()[:10]), '\n'.join(diff.splitlines()[:200])


def build_prompt(mode, status, diff):
    instruction = ('Return a single commit title (maximum 72 characters).' if mode == 'commit' else
                   'Return a title on the first line (maximum 80 characters), followed by '
                   'Markdown sections ## Why, ## What, ## How to Test, each with at least one bullet. '
                   'Do not invent tests; identify any unverified test explicitly.')
    return [{'role': 'system', 'content': instruction},
            {'role': 'user', 'content': f'Git status:\n{status}\nGit diff:\n{diff}'}]


def generate(key, endpoint, model, temperature, max_tokens, mode, status, diff):
    messages = build_prompt(mode, status, diff)
    payload = {'systemInstruction': {'parts': [{'text': messages[0]['content']}]},
               'contents': [{'role': 'user', 'parts': [{'text': messages[1]['content']}]}],
               'generationConfig': {'temperature': temperature, 'maxOutputTokens': max_tokens}}
    request = urllib.request.Request(endpoint, json.dumps(payload).encode(),
        {'x-goog-api-key': key, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.load(response)
        return ''.join(part.get('text', '') for part in data['candidates'][0]['content']['parts']).strip()
    except urllib.error.HTTPError as exc:
        raise ValueError(f'API 요청 실패: HTTP {exc.code}') from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ValueError('API 네트워크 연결 실패 또는 시간 초과: 네트워크 상태를 확인하세요.') from exc
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ValueError(f'API 응답 형식 오류: {type(exc).__name__}') from exc


def format_draft(text, mode):
    """Normalize generated text without claiming that missing information is known."""
    lines = [line.rstrip() for line in text.splitlines()]
    if not any(line.strip() for line in lines):
        raise ValueError('API가 빈 응답을 반환했습니다.')
    title_index = next(index for index, line in enumerate(lines) if line.strip())
    title = lines[title_index].strip().lstrip('# ').strip()
    if not title:
        raise ValueError('생성된 제목이 없습니다.')
    title = title[:72 if mode == 'commit' else 80].rstrip()
    if mode == 'commit':
        return title
    headings = {'why': 'Why', 'what': 'What', 'how to test': 'How to Test'}
    sections = {heading: [] for heading in headings}
    current = None
    for line in lines[title_index + 1:]:
        stripped = line.strip()
        if stripped.startswith('## '):
            current = stripped[3:].strip().lower()
        elif current in sections and stripped:
            sections[current].append(stripped if stripped.startswith(('- ', '* ')) else '- ' + stripped)
    for key in sections:
        if not sections[key] or all(item.strip() in ('-', '*') for item in sections[key]):
            sections[key] = ['- 확인 필요: 생성된 내용이 없어 직접 작성하세요.']
    body = '\n\n'.join('## ' + label + '\n' + '\n'.join(sections[key]) for key, label in headings.items())
    return title + '\n' + body


def validate(text, mode):
    lines = text.splitlines()
    if not lines or not lines[0].strip() or len(lines[0]) > (72 if mode == 'commit' else 80):
        raise ValueError('생성된 제목이 없거나 길이 제한을 초과했습니다.')
    if mode == 'commit':
        return lines[0].strip()
    sections = {}
    current = None
    for line in lines[1:]:
        stripped = line.strip()
        if stripped.startswith('## '):
            current = stripped[3:].strip().lower()
            sections[current] = False
        elif current in sections and stripped.startswith(('- ', '* ')) and len(stripped) > 2:
            sections[current] = True
    if not all(sections.get(section) for section in ('why', 'what', 'how to test')):
        raise ValueError('PR의 필수 섹션 또는 불릿이 누락되었습니다.')
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description='Generate Git message drafts')
    parser.add_argument('mode', choices=['commit', 'pr'])
    parser.add_argument('--model', default=os.getenv('AI_MODEL', 'gemini-2.5-flash'))
    parser.add_argument('--temperature', type=float, default=0.3)
    parser.add_argument('--max-tokens', type=int, default=500)
    parser.add_argument('--safe-mode', action='store_true', help='limit diff to 200 lines and status to 10 lines')
    args = parser.parse_args(argv)
    try:
        key = os.getenv('AI_API_KEY')
        if not key:
            raise ValueError('AI_API_KEY 환경변수가 설정되지 않았습니다.')
        status, diff = collect_changes()
        if not status:
            print('변경 사항이 없습니다.')
            return 0
        if not diff:
            raise ValueError('추적 중인 파일의 diff가 없습니다. 새 파일은 먼저 git add 하세요.')
        print('--- 변경된 파일 (git status) ---')
        print(status, end='' if status.endswith('\n') else '\n')
        print(f'--- 수집한 diff: {len(diff.splitlines())}줄 ---')
        if args.safe_mode:
            status, diff = limited_context(status, diff)
        print('주의: 전송 전 변경 내용의 민감정보를 직접 확인하세요.', file=sys.stderr)
        if not re.fullmatch(r'[A-Za-z0-9._-]+', args.model):
            raise ValueError('유효한 Gemini 모델 이름을 지정하세요.')
        endpoint = f'https://generativelanguage.googleapis.com/v1beta/models/{args.model}:generateContent'
        draft = generate(key, endpoint, args.model, args.temperature, args.max_tokens, args.mode, status, diff)
        result = validate(format_draft(draft, args.mode), args.mode)
        print(f'--- {args.mode.upper()} ---\n{result}\n----------------')
        return 0
    except (ValueError, OSError) as exc:
        print(f'오류: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
