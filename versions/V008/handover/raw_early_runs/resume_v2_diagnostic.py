"""Resume the original locked V2 runner; expose HTTP error bodies without editing it.
Place beside feedback_v2.py and run with Python. No settings or logs are modified
by this wrapper; the original runner alone appends successful responses.
"""
import json
import sys
import urllib.error
from pathlib import Path
import feedback_v2 as v2


def main():
    try:
        v2.run()
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode('utf-8', errors='replace')
        print(f'\nOllama HTTP status: {exc.code}', flush=True)
        print(f'Endpoint: {exc.url}', flush=True)
        print('Ollama error body:', flush=True)
        try:
            print(json.dumps(json.loads(raw), indent=2, ensure_ascii=True), flush=True)
        except ValueError:
            print(raw or '(empty response body)', flush=True)
        print('Stopped. Existing completed experiment rows are retained.', flush=True)
        return 1
    except urllib.error.URLError as exc:
        print(f'Ollama connection error: {exc.reason}', flush=True)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
