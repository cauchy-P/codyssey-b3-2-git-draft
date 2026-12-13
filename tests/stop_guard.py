"""Codex Stop/SubagentStop hook: continue when automated verification fails."""
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
try:
    json.load(sys.stdin)
    result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-q'], cwd=root,
                            capture_output=True, text=True, timeout=20)
    failed = not (root / 'tests' / 'test_main.py').is_file() or result.returncode != 0 or os.getenv('CODEX_HOOK_SELF_TEST_FAIL') == '1'
except (OSError, ValueError, subprocess.TimeoutExpired):
    failed = True
if failed:
    print(json.dumps({'decision': 'block', 'reason': 'B3-2 자동 검증이 실패했습니다. 실패 원인을 확인하고 수정한 뒤 다시 검증하세요.'}, ensure_ascii=False))
else:
    print(json.dumps({'systemMessage': 'B3-2 자동 검증 통과. 학습자의 설명 평가는 확인 전까지 미확인입니다.'}, ensure_ascii=False))
