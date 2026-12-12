import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from unittest.mock import patch
import main


class DraftTests(unittest.TestCase):
    def test_pr_structure_and_title_limits(self):
        valid = 'Add feature\n## Why\n- Need it\n## What\n- Add it\n## How to Test\n- Run tests'
        self.assertEqual(main.validate(valid, 'pr'), valid)
        for invalid in [valid.replace('- Run tests', ''), 'x' * 81 + '\n' + valid]:
            with self.assertRaises(ValueError):
                main.validate(invalid, 'pr')
        with self.assertRaises(ValueError):
            main.validate('x' * 73, 'commit')

    def test_context_limit(self):
        status, diff = main.limited_context('\n'.join(map(str, range(20))), '\n'.join(map(str, range(300))))
        self.assertEqual(len(status.splitlines()), 10)
        self.assertEqual(len(diff.splitlines()), 200)

    def test_format_draft_repairs_structure_without_claiming_tests(self):
        draft = 'x' * 100 + '\n## What\nchanged file'
        result = main.format_draft(draft, 'pr')
        self.assertEqual(len(result.splitlines()[0]), 80)
        self.assertIn('## What\n- changed file', result)
        self.assertIn('## How to Test\n- 확인 필요:', result)
        self.assertEqual(main.validate(result, 'pr'), result)
        commit = main.format_draft('x' * 100 + '\n- ignored', 'commit')
        self.assertEqual(len(commit), 72)
        self.assertEqual(main.validate(commit, 'commit'), commit)
        with self.assertRaises(ValueError):
            main.format_draft('  \n', 'pr')

    def test_cli_outputs_and_options_with_mocked_api(self):
        settings = {'AI_API_KEY': 'test-key'}
        for mode in ('commit', 'pr'):
            stdout = io.StringIO()
            with patch.dict(os.environ, settings), patch('main.collect_changes', return_value=(' M file', 'diff')), \
                 patch('main.generate', return_value='A title\n## What\n- change') as generate, \
                 contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main.main([mode, '--model', 'test-model', '--temperature', '0.7', '--max-tokens', '200']), 0)
            self.assertIn('A title', stdout.getvalue())
            self.assertIn(' M file', stdout.getvalue())
            self.assertEqual(generate.call_args.args[3:5], (0.7, 200))
            if mode == 'pr':
                self.assertIn('## How to Test\n- 확인 필요:', stdout.getvalue())

    def test_clean_cli_and_model_validation(self):
        with patch.dict(os.environ, {'AI_API_KEY': 'key'}), patch('main.collect_changes', return_value=('', '')), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main.main(['commit']), 0)
            self.assertIn('변경 사항이 없습니다', output.getvalue())
        with patch.dict(os.environ, {'AI_API_KEY': 'key'}), \
             patch('main.collect_changes', return_value=(' M file', 'diff')), \
             contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main.main(['commit', '--model', '../../other']), 1)

    def test_gemini_request_and_response(self):
        import json
        response = io.BytesIO(json.dumps({'candidates': [{'content': {'parts': [{'text': 'A title'}]}}]}).encode())
        with patch('urllib.request.urlopen', return_value=response) as request:
            self.assertEqual(main.generate('test-key', 'https://example.invalid', 'test-model', 0.4, 100, 'commit', ' M file', 'diff'), 'A title')
        body = json.loads(request.call_args.args[0].data)
        self.assertEqual(body['generationConfig']['maxOutputTokens'], 100)
        self.assertEqual(body['generationConfig']['temperature'], 0.4)
        self.assertIn('diff', body['contents'][0]['parts'][0]['text'])
        self.assertEqual(request.call_args.args[0].get_header('X-goog-api-key'), 'test-key')

    def test_real_git_clean_and_changed(self):
        previous = os.getcwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                subprocess.run(['git', 'init', '-q'], check=True)
                subprocess.run(['git', 'config', 'user.email', 'test@example.invalid'], check=True)
                subprocess.run(['git', 'config', 'user.name', 'Test'], check=True)
                Path('sample.txt').write_text('before\n')
                subprocess.run(['git', 'add', 'sample.txt'], check=True)
                subprocess.run(['git', 'commit', '-qm', 'Add sample'], check=True)
                self.assertEqual(main.collect_changes(), ('', ''))
                environment = os.environ.copy()
                environment['AI_API_KEY'] = 'test-key'
                cli = subprocess.run([sys.executable, str(Path(main.__file__)), 'commit'],
                                     env=environment, text=True, capture_output=True)
                self.assertEqual(cli.returncode, 0)
                self.assertIn('변경 사항이 없습니다', cli.stdout)
                Path('sample.txt').write_text('after\n')
                status, diff = main.collect_changes()
                self.assertIn('sample.txt', status)
                self.assertIn('+after', diff)
            finally:
                os.chdir(previous)

    def test_missing_key_and_api_failure(self):
        with patch.dict(os.environ, {'AI_API_KEY': ''}), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main.main(['commit']), 1)
        with patch('urllib.request.urlopen', side_effect=OSError('network unavailable')):
            with self.assertRaises(OSError):
                main.generate('key', 'https://example.invalid', 'model', 0.3, 100, 'commit', 'status', 'diff')
        with patch('urllib.request.urlopen', side_effect=urllib.error.URLError('unavailable')):
            with self.assertRaisesRegex(ValueError, '네트워크 연결 실패'):
                main.generate('key', 'https://example.invalid', 'model', 0.3, 100, 'commit', 'status', 'diff')


if __name__ == '__main__':
    unittest.main()
