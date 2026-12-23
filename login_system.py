"""Login attempt control .
Passwords are stored only as salted PBKDF2 hashes. The clock can be replaced in tests (see test_plan.md).
"""
import hashlib
import hmac
import math
import os
import time
from datetime import datetime
from getpass import getpass

ITERATIONS = 600_000
MAX_ATTEMPTS = 3
LOCK_SECONDS = 5 * 60
SAME_MESSAGE = "Wrong username or password."
LOG_FILE = "login_attempts.log"
DUMMY_SALT = b"0" * 16

now = time.time   # tests can replace this with a fake clock


def hash_password(password, salt=None):
    """Return (salt, hash). A new random salt is made when none is given."""
    salt = salt or os.urandom(16)
    return salt, hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)


def password_matches(password, salt, stored_hash):
    return hmac.compare_digest(hash_password(password, salt)[1], stored_hash)


users = {}     # username -> {"salt": bytes, "hash": bytes, "failed": 0, "locked_until": 0.0}


def add_user(username, password):
    salt, digest = hash_password(password)
    users[username] = {"salt": salt, "hash": digest, "failed": 0, "locked_until": 0.0}


def log_attempt(username, success):
    """Append one line: ISO time, username, SUCCESS or FAILURE. Never log passwords."""
    name = username if username in users else "unknown-user"
    result = "SUCCESS" if success else "FAILURE"
    stamp = datetime.now().isoformat(timespec="seconds")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{stamp} username={name} result={result}\n")


def login(username, password):
    """Return a message for the user."""
    user = users.get(username)
    if user is None:
        hash_password(password, DUMMY_SALT)   # same work as a real check, so the time is similar
        log_attempt(username, False)
        return SAME_MESSAGE

    if now() < user["locked_until"]:
        left = math.ceil(user["locked_until"] - now())
        log_attempt(username, False)
        return f"Account locked. Try again in {left} seconds."
    if user["locked_until"]:                  # the lock has ended
        user["locked_until"] = 0.0
        user["failed"] = 0

    if password_matches(password, user["salt"], user["hash"]):
        user["failed"] = 0
        log_attempt(username, True)
        return f"Welcome, {username}!"

    user["failed"] += 1
    log_attempt(username, False)
    if user["failed"] >= MAX_ATTEMPTS:
        user["locked_until"] = now() + LOCK_SECONDS
        return f"{SAME_MESSAGE} Account locked for {LOCK_SECONDS // 60} minutes."
    return SAME_MESSAGE


if __name__ == "__main__":
    add_user("demo", "Practice-Only-Pass-1")   # a made-up practice password
    print("Practice user: demo (see test_plan.md). Started", datetime.now().isoformat(timespec="seconds"))
    while True:
        name = input("Username (blank to quit): ").strip()
        if not name:
            break
        print(login(name, getpass("Password: ")))
