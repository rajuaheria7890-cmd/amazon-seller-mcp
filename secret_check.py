"""Check the Git index without printing matched content."""
import re
import subprocess
import sys
from pathlib import PurePosixPath

RULES = [
    rb"Atz[ar]\|[\w+./=-]{10,}",
    rb"amzn1\.(?:oa2|application)\.[\w.-]{10,}",
    rb"(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    rb"(?:gh[pousr]_|github_pat_)[\w]{20,}",
    rb"eyJ[\w-]{10,}\.[\w-]{8,}\.[\w-]{8,}",
    rb"""(?i)\b[\w.-]*(?:refresh_token|access_token|client_secret|api_key|approval_key|password|secret_access_key|client_id)["']?\s*[:=]\s*["']?[\w+|./=-]{12,}""",
]
PATTERNS = [re.compile(rule) for rule in RULES]


def suspicious(path, data):
    name = PurePosixPath(path.lower())
    if (name.name == ".env" or name.name.startswith(".env.") and name.name != ".env.example"
            or name.suffix in {".pem", ".key", ".p12", ".pfx", ".csv", ".xlsx", ".tsv"}
            or re.match(r"(credentials|tokens|secrets).*\.json$", name.name)):
        return True
    return any(pattern.search(data) for pattern in PATTERNS)


def main():
    paths = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    blocked = 0
    for raw in filter(None, paths):
        path = raw.decode("utf-8", errors="surrogateescape")
        data = subprocess.check_output(["git", "show", ":" + path])
        if suspicious(path, data):
            print("Review staged file", ascii(path))
            blocked += 1
    print("Flagged files", blocked)
    return int(bool(blocked))


if __name__ == "__main__":
    sys.exit(main())
