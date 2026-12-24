import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "applications.json"
SEED_FILE = BASE_DIR / "data" / "mock-input.json"
APPLICATION_ID_PATTERN = re.compile(r"^APPLICATION-\d{4}$")
ROLES = {"owner", "agent", "requester"}
STATUSES = {"open", "pending", "closed"}
REVIEWER_ROLES = {"recruiter", "viewer"}


def load_applications():
    if DATA_FILE.exists():
        with DATA_FILE.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    with SEED_FILE.open("r", encoding="utf-8") as handle:
        applications = json.load(handle)
    save_applications(applications)
    return applications


def save_applications(applications):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as handle:
        json.dump(applications, handle, indent=2)


def validate_application(application, require_all=True):
    required = {"application_id", "role", "status", "submitted_date", "reviewer_role"}
    if require_all and not required.issubset(application):
        return "Missing required field"
    if "application_id" in application and not APPLICATION_ID_PATTERN.fullmatch(application["application_id"] or ""):
        return "application_id must match APPLICATION-0000"
    if "role" in application and application["role"] not in ROLES:
        return "Invalid role"
    if "status" in application and application["status"] not in STATUSES:
        return "Invalid status"
    if "reviewer_role" in application and application["reviewer_role"] not in REVIEWER_ROLES:
        return "Invalid reviewer_role"
    if "submitted_date" in application and (not isinstance(application["submitted_date"], str) or not application["submitted_date"].strip()):
        return "submitted_date must be a non-empty string"
    return None


class ApplicationHandler(BaseHTTPRequestHandler):
    applications = load_applications()

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        if status == 204:
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self.send_json(200, {"status": "ok"})
            return
        if parsed.path == "/applications":
            filters = parse_qs(parsed.query)
            result = list(self.applications)
            for field in ("status", "role", "reviewer_role"):
                values = filters.get(field)
                if values:
                    result = [item for item in result if item.get(field) == values[0]]
            try:
                offset = int(filters.get("offset", ["0"])[0])
                limit = int(filters.get("limit", [str(len(result))])[0])
            except ValueError:
                self.send_json(400, {"error": "offset and limit must be integers"})
                return
            if offset < 0 or limit < 0:
                self.send_json(400, {"error": "offset and limit must be non-negative"})
                return
            self.send_json(200, {"items": result[offset:offset + limit], "count": len(result)})
            return
        match = re.fullmatch(r"/applications/(APPLICATION-\d{4})", parsed.path)
        if match:
            application = next((item for item in self.applications if item["application_id"] == match.group(1)), None)
            if application:
                self.send_json(200, application)
            else:
                self.send_json(404, {"error": "Application not found"})
            return
        self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if urlparse(self.path).path != "/applications":
            self.send_json(404, {"error": "Not found"})
            return
        application = self.read_json()
        if not isinstance(application, dict):
            self.send_json(400, {"error": "Valid JSON object required"})
            return
        error = validate_application(application)
        if error:
            self.send_json(400, {"error": error})
            return
        if any(item["application_id"] == application["application_id"] for item in self.applications):
            self.send_json(409, {"error": "Application ID already exists"})
            return
        self.applications.append(application)
        save_applications(self.applications)
        self.send_json(201, application)

    def do_PATCH(self):
        match = re.fullmatch(r"/applications/(APPLICATION-\d{4})", urlparse(self.path).path)
        if not match:
            self.send_json(404, {"error": "Not found"})
            return
        updates = self.read_json()
        if not isinstance(updates, dict):
            self.send_json(400, {"error": "Valid JSON object required"})
            return
        if "application_id" in updates:
            self.send_json(400, {"error": "application_id cannot be changed"})
            return
        application = next((item for item in self.applications if item["application_id"] == match.group(1)), None)
        if not application:
            self.send_json(404, {"error": "Application not found"})
            return
        candidate = dict(application)
        candidate.update(updates)
        error = validate_application(candidate)
        if error:
            self.send_json(400, {"error": error})
            return
        application.update(updates)
        save_applications(self.applications)
        self.send_json(200, application)

    def do_DELETE(self):
        match = re.fullmatch(r"/applications/(APPLICATION-\d{4})", urlparse(self.path).path)
        if not match:
            self.send_json(404, {"error": "Not found"})
            return
        application = next((item for item in self.applications if item["application_id"] == match.group(1)), None)
        if not application:
            self.send_json(404, {"error": "Application not found"})
            return
        self.applications.remove(application)
        save_applications(self.applications)
        self.send_json(204, None)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    ApplicationHandler.applications = load_applications()
    server = ThreadingHTTPServer(("127.0.0.1", 8000), ApplicationHandler)
    print("Recruitment application API listening on http://127.0.0.1:8000")
    server.serve_forever()
