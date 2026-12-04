import httpx
TIMEOUT_SECONDS = 5.0

class AuditClient:
    def __init__ (self,host):
        self.name = host["name"]
        self.url = host["url"]

    def audit (self,definition):
        url = self.url + "/api/audit"

        try:
            response = httpx.post (
                url,
                json = definition,
                timeout = TIMEOUT_SECONDS
            )

            response.raise_for_status ()
            report = response.json()

            return {
                "name": self.name,
                "url": self.url,
                "result": "PASS" if report["passed"] else "FAIL",
                "checks": report ["checks"],
                "error": None
            }
        except (httpx.ConnectError, httpx.TimeoutException) as error:
            return {
                "name": self.name,
                "url": self.url,
                "result": "CONNECTION ERROR",
                "checks": [],
                "error": str(error)
            }
        except httpx.HTTPStatusError as error:
            return {
                "name": self.name,
                "url": self.url,
                "result": "HTTP ERROR",
                "checks": [],
                "error": f"HTTP {error.response.status_code}: {error.response.text.strip()}"
            }
