import json
import os
import signal
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.getenv("PORT", "8107"))
APP_NAME = os.getenv("APP_NAME", "alerts")
APP_VERSION = os.getenv("APP_VERSION", "2.0.0")
STU_ID = os.getenv("STU_ID", "230241")
STU_VARIANT = int(os.getenv("STU_VARIANT", "27"))
ALERT_THRESHOLD_C = os.getenv("ALERT_THRESHOLD_C", "25.5")

START_TIME = time.time()
is_shutting_down = False
server_instance = None


class AlertsHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        sys.stdout.write(f"[{self.log_date_time_string()}] {self.address_string()} - {format % args}\n")
        sys.stdout.flush()

    def do_GET(self):
        if is_shutting_down:
            self._send_json(503, {"status": "shutting_down"})
            return

        if self.path == "/health/live":
            self._send_json(200, {"status": "alive", "app": APP_NAME, "pid": os.getpid()})
        elif self.path == "/health/ready":
            self._send_json(200, {"status": "ready", "app": APP_NAME, "pod": socket.gethostname()})
        elif self.path in ("/", "/info", "/alerts"):
            self._send_json(200, {
                "service": APP_NAME,
                "version": APP_VERSION,
                "message": "SmartHome Alerts Service v2 (Auto-Synced via GitOps)",
                "variant": STU_VARIANT,
                "student_id": STU_ID,
                "port": PORT,
                "alert_threshold_c": ALERT_THRESHOLD_C,
                "pod": socket.gethostname(),
                "uptime_sec": round(time.time() - START_TIME, 2),
            })
        else:
            self._send_json(404, {"error": "Not Found", "path": self.path})

    def _send_json(self, code: int, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def handle_sigterm(signum, frame):
    global is_shutting_down
    is_shutting_down = True
    sys.stdout.write(f"[SHUTDOWN] Signal {signum} received, closing HTTP server...\n")
    sys.stdout.flush()

    def _stop():
        if server_instance:
            server_instance.shutdown()
            server_instance.server_close()

    threading.Thread(target=_stop, daemon=True).start()


def create_server(host: str = "0.0.0.0", port: int = PORT) -> HTTPServer:
    return HTTPServer((host, port), AlertsHandler)


def main():
    global server_instance
    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGINT, handle_sigterm)

    sys.stdout.write(
        f"[STARTUP] service={APP_NAME} version={APP_VERSION} variant={STU_VARIANT} "
        f"student={STU_ID} port={PORT} threshold={ALERT_THRESHOLD_C}\n"
    )
    sys.stdout.flush()

    server_instance = create_server("0.0.0.0", PORT)
    server_instance.serve_forever()


if __name__ == "__main__":
    main()
