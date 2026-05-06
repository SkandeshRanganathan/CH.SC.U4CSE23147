import os
import requests
from dotenv import load_dotenv

load_dotenv()

LOG_API_URL = "http://20.207.122.201/evaluation-service/logs"
TOKEN = os.getenv("LOGGING_TOKEN")

VALID_STACK = {"backend", "frontend"}
VALID_LEVEL = {"debug", "info", "warn", "error", "fatal"}
VALID_PACKAGE = {
    "cache", "controller", "cron_job", "db", "domain",
    "handler", "repository", "route", "service"
}

def Log(stack, level, package, message):
    try:
        if not isinstance(stack, str) or stack.lower() not in VALID_STACK:
            return
        if not isinstance(level, str) or level.lower() not in VALID_LEVEL:
            return
        if not isinstance(package, str) or package.lower() not in VALID_PACKAGE:
            return
        if not isinstance(message, str):
            message = str(message)
        if not TOKEN:
            return
        payload = {
            "stack": stack.lower(),
            "level": level.lower(),
            "package": package.lower(),
            "message": message
        }
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }
        requests.post(LOG_API_URL, json=payload, headers=headers, timeout=5)
    except Exception:
        pass