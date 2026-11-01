import json
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT_DIR = Path(__file__).resolve().parent
CONTESTS_DIR = ROOT_DIR / "contests"
PORT = 8000


def is_valid_contest_name(name):
    return (
        isinstance(name, str)
        and re.fullmatch(r"[a-zA-Z0-9_-]+", name) is not None
        and name not in (".", "..")
    )


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)

        # CSS・JavaScriptを配信
        if parsed.path in ("/style.css", "/script.js"):
            file_path = ROOT_DIR / parsed.path.lstrip("/")

            if not file_path.is_file():
                self.send_error(404)
                return

            content_type = (
                "text/css; charset=utf-8"
                if parsed.path == "/style.css"
                else "application/javascript; charset=utf-8"
            )

            body = file_path.read_bytes()

            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        # HTMLを返す
        if parsed.path in ("/", "/index.html"):
            html = (ROOT_DIR / "index.html").read_bytes()

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        # 問題一覧を返す
        if parsed.path == "/api/problems":
            params = parse_qs(parsed.query)
            contest_name = params.get("contest_name", [""])[0]

            if not is_valid_contest_name(contest_name):
                self.send_json(400, {"error": "Invalid contest name"})
                return

            contest_dir = CONTESTS_DIR / contest_name

            if not contest_dir.is_dir():
                self.send_json(404, {"error": "Contest not found"})
                return

            problems = sorted(
                p.name
                for p in contest_dir.iterdir()
                if p.is_dir() and re.fullmatch(r"[a-zA-Z0-9]+", p.name)
            )

            self.send_json(200, {"problems": problems})
            return

        self.send_error(404)

    def do_POST(self):
        if self.path == "/api/contest":
            self.create_contest()
            return
        if self.path == "/api/test":
            self.run_test()
            return
        self.send_error(404)

    def read_request_json(self):
        length = int(self.headers.get("Content-Length", 0))

        if not 0 < length <= 1024:
            raise ValueError("Invalid request size")

        return json.loads(self.rfile.read(length))

    def create_contest(self):
        try:
            data = self.read_request_json()
            contest_name = data.get("contest_name", "")

            if not is_valid_contest_name(contest_name):
                self.send_json(400, {"error": "Invalid contest name"})
                return

            CONTESTS_DIR.mkdir(parents=True, exist_ok=True)

            result = subprocess.run(
                ["acc", "new", contest_name],
                cwd=CONTESTS_DIR,
                input="a\n",
                capture_output=True,
                text=True,
                timeout=600,
            )

            if result.returncode != 0:
                self.send_json(500, {"error": result.stderr or result.stdout})
                return

            contest_dir = CONTESTS_DIR / contest_name

            if not contest_dir.is_dir():
                self.send_json(500, {"error": "Contest directory was not created"})
                return

            # 各問題フォルダにmain.pyを作成
            for problem_dir in contest_dir.iterdir():
                if problem_dir.is_dir():
                    (problem_dir / "main.py").touch(exist_ok=True)

            self.send_json(
                200,
                {
                    "message": f"{contest_name} の取得が完了しました。",
                    "output": result.stdout,
                },
            )

        except subprocess.TimeoutExpired:
            self.send_json(504, {"error": "Command timed out"})
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
        except Exception as e:
            self.send_json(500, {"error": str(e)})

    def run_test(self):
        try:
            data = self.read_request_json()

            contest_name = data.get("contest_name", "")
            problem_name = data.get("problem_name", "")

            if not is_valid_contest_name(contest_name):
                self.send_json(400, {"error": "Invalid contest name"})
                return

            if not isinstance(problem_name, str) or not re.fullmatch(
                r"[a-zA-Z0-9]+", problem_name
            ):
                self.send_json(400, {"error": "Invalid problem name"})
                return

            problem_dir = CONTESTS_DIR / contest_name / problem_name

            if not problem_dir.is_dir():
                self.send_json(404, {"error": "Problem directory not found"})
                return

            if not (problem_dir / "main.py").is_file():
                self.send_json(404, {"error": "main.py not found"})
                return

            if not (problem_dir / "tests").is_dir():
                self.send_json(404, {"error": "tests directory not found"})
                return

            result = subprocess.run(
                [
                    "oj",
                    "test",
                    "-c",
                    "python main.py",
                    "-d",
                    "tests",
                ],
                cwd=problem_dir,
                capture_output=True,
                text=True,
                timeout=120,
            )

            output = result.stdout + result.stderr

            self.send_json(
                200,
                {
                    "success": result.returncode == 0,
                    "output": output,
                },
            )

        except subprocess.TimeoutExpired:
            self.send_json(504, {"error": "Test timed out"})
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
        except Exception as e:
            self.send_json(500, {"error": str(e)})


if __name__ == "__main__":
    print(f"Server running at http://localhost:{PORT}")

    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()
