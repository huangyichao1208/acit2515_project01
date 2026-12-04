from flask import Flask, request
from audit import Audit

class SystemAuditorServer:
    def __init__ (self):
        self.app = Flask(__name__)

        self.app.add_url_rule (
            "/api/status",
            view_func=self.status,
            # Pass the method itself so Flask can call it when a request arrives.
            methods = ["GET"]
        )

        self.app.add_url_rule (
            "/api/audit",
            view_func=self.run_audit,
            methods = ["POST"]
        )

    def status (self):
        return {"status": "online"}

    def run_audit (self):
        definition = request.get_json(silent = True) # error handling

        if definition is None:
            return {"error": "Request body must be JSON"}, 400

        try:
            audit = Audit (definition)
        except (ValueError, KeyError, TypeError) as error:
            return {"error": f"Invalid audit definition: {error}"}, 400

        try:
            report = audit.run()
        except Exception as error:
            return {"error": f"Measurement failed: {error}"}, 500

        return report.to_dict(),200
# Server (Python)
# return {"status": "online"}, 200
#              ↓
#         Flask 
#              ↓
# HTTP Response
# ├── Status Code: 200
# └── Body: {"status": "online"}
#              ↓
# Client (HTTPX)

def create_app ():
    return SystemAuditorServer().app

def main ():
    app = create_app()
    app.run (host = "127.0.0.1", port = 5000, debug = True)

if __name__ == "__main__":
    main()