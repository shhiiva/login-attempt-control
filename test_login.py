"""Runs the 10 tests from the test plan with a fake clock."""
import os
import login_system as ls

ls.LOG_FILE = "test_login_attempts.log"
if os.path.exists(ls.LOG_FILE):
    os.remove(ls.LOG_FILE)
fake = [1000.0]
ls.now = lambda: fake[0]
ls.add_user("demo", "Practice-Only-Pass-1")
ls.add_user("other", "Another-Made-Up-Pass-2")
GOOD, BAD = "Practice-Only-Pass-1", "wrong-guess"
results = []


def record(n, what, output, ok):
    results.append(ok)
    print(f"Test {n}: {'PASS' if ok else 'FAIL'} - {what}\n   {output}")


m = ls.login("demo", GOOD)
record(1, "correct password", m, m.startswith("Welcome") and ls.users["demo"]["failed"] == 0)
a, b = ls.login("demo", BAD), ls.login("demo", BAD)
record(2, "two wrong passwords", f"{a} | {b}", a == b == ls.SAME_MESSAGE and ls.users["demo"]["locked_until"] == 0)
m = ls.login("demo", GOOD)
record(3, "correct password resets counter", m, m.startswith("Welcome") and ls.users["demo"]["failed"] == 0)
ms = [ls.login("demo", BAD) for _ in range(3)]
record(4, "three wrong passwords lock the account", ms[2], "locked for 5 minutes" in ms[2])
fake[0] += 60
m = ls.login("demo", GOOD)
record(5, "correct password during the lock (60 s later)", m, m.startswith("Account locked") and "240" in m)
fake[0] += 5 * 60
m = ls.login("demo", GOOD)
record(6, "after the lock ends", m, m.startswith("Welcome"))
m = ls.login("unknown-user", GOOD)
record(7, "unknown user gives the same message", m, m == ls.SAME_MESSAGE)
dump = repr(ls.users)
record(8, "stored data has only salt and hash", sorted(ls.users["demo"]),
       sorted(ls.users["demo"]) == ["failed", "hash", "locked_until", "salt"] and GOOD not in dump and BAD not in dump)
log = open(ls.LOG_FILE).read()
record(9, "log has time, username and result, no passwords", f"{len(log.splitlines())} lines",
       GOOD not in log and BAD not in log and all(" username=" in l and " result=" in l for l in log.splitlines()))
for _ in range(3):
    ls.login("other", BAD)
m1, m2 = ls.login("other", GOOD), ls.login("demo", GOOD)
record(10, "locking one user does not lock another", f"other: {m1} | demo: {m2}",
       m1.startswith("Account locked") and m2.startswith("Welcome"))
print(f"\n{sum(results)} of {len(results)} tests passed")
