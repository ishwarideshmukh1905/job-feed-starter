
"""HTTP API for the fresher job feed."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from jobfeed.feed import load, search

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


class JobFeedHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed_url = urlparse(self.path)

        if parsed_url.path != "/jobs":
            self.send_json(404, {"error": "Endpoint not found"})
            return

        params = parse_qs(parsed_url.query)

        city = params.get("city", [None])[0]
        query = params.get("q", [None])[0]

        try:
            jobs = load(str(DATA_FILE))

            results = search(
                jobs,
                city=city,
                role_contains=query,
                fresher_only=True
            )

            self.send_json(200, results)

        except (OSError, json.JSONDecodeError) as error:
            self.send_json(500, {"error": "Unable to load jobs"})

    def send_json(self, status, data):
        response = json.dumps(data, ensure_ascii=False).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def run():
    server = HTTPServer(("127.0.0.1", 8000), JobFeedHandler)

    print("Job Feed API running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop the server.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
