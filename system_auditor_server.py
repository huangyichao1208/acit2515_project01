from flask import Flask

class SystemAuditorServer:
    def __init__ (self):
        self.app = Flask(__name__)

        self.app.add_url_rule (
            "/api/status",
            view_func=self.status,
            # Pass the method itself so Flask can call it when a request arrives.
            methods = ["GET"]
        )

    def status (self):
        return {"status": "online"}

def create_app ():
    return SystemAuditorServer().app

def main ():
    app = create_app()
    app.run (host = "127.0.0.1", port = 5000, debug = True)

if __name__ == "__main__":
    main()