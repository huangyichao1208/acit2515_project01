import httpx
TIMEOUT_SECONDS = 5.0
import json
import sys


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

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def format_result(result):
    lines = [
        f"{result['name']} ({result['url']}): {result['result']}"
    ]

    for check in result["checks"]:
        status = "PASS" if check["passed"] else "FAIL"

        lines.append(
            f"  {check['name']}: measured {check['measured']:.1f}, "
            f"required {check['requirement']} - {status}"
        )

    if result["error"] is not None:
        lines.append(f"  Error: {result['error']}")

    return "\n".join(lines)

def main():
    if len(sys.argv) != 4:
        print("Usage: python audit_client.py <audit_definition.json> <hosts.json> <results.json>")
        return
    
    definition_path = sys.argv[1]
    hosts_path = sys.argv[2]
    output_path = sys.argv[3]

    definition = load_json(definition_path)
    hosts = load_json(hosts_path)

    results = []

    for host in hosts:
        client = AuditClient(host)
        result = client.audit(definition)
        results.append(result)
        print(format_result(result))

    output = {
        "audit_id": definition["audit_id"],
        "hosts": results
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4)
    
    print(f"Results written to {output_path}")

if __name__ == "__main__":
    main()