# Login Attempt Control System

A small Python login system that locks an account for 5 minutes after 3 wrong passwords. It uses only the Python standard library.

## Features

- Passwords stored only as salted hashes (PBKDF2-HMAC-SHA256, 600,000 iterations, random 16-byte salt)
- Hashes compared with `hmac.compare_digest`
- 3 wrong passwords lock the account for 5 minutes, and the message shows the time left
- The counter resets after a successful login
- The same message for an unknown username and a wrong password
- Every attempt is logged with the time, username and result

## Files

| File | Purpose |
|---|---|
| `login_system.py` | The login system |
| `test_login.py` | The 10 tests, using a fake clock |
| `test_login_attempts.log` | The log written by the tests |

## How to run

    python login_system.py

Use the practice user `demo` with the made-up password `Practice-Only-Pass-1`. Press Enter on an empty username to quit. Never type a real password.

In Google Colab, upload the files and run:

    %run login_system.py

To run the tests:

    python test_login.py

The tests replace the clock with a fake one, so the 5-minute lock is tested in seconds.

## Rules

| Rule | Behaviour |
|---|---|
| Wrong password | The counter goes up by 1 |
| 3rd wrong password | The account is locked for 5 minutes |
| During the lock | Even the correct password is refused, with the seconds left |
| After the lock ends | The counter restarts and login works again |
| Correct password | The counter resets to 0 |
| Unknown username | "Wrong username or password." |

## Sample output

    Wrong username or password.
    Wrong username or password. Account locked for 5 minutes.
    Account locked. Try again in 240 seconds.
    Welcome, demo!

## Test results

All 10 tests pass.

| # | Test | Result |
|---|---|---|
| 1 | Correct password | Welcome, counter 0 |
| 2 | Two wrong passwords | Same message both times, not locked |
| 3 | Correct password | Welcome, counter reset |
| 4 | Three wrong passwords | Locked for 5 minutes |
| 5 | Correct password during the lock | Refused, 240 seconds left |
| 6 | Clock moved 5 minutes forward | Welcome |
| 7 | Unknown username | Same message as a wrong password |
| 8 | Stored data | Only salt, hash and counters |
| 9 | Log file | One line per attempt, no passwords |
| 10 | Two users, one locked | The other user can still log in |

## Log format

    2026-12-23T05:34:08 username=demo result=FAILURE

Passwords, hashes and salts are never logged. Unknown usernames are logged as `unknown-user`, because people sometimes type a password into the username box by mistake.

## Security notes

- A dummy hash is computed for unknown usernames, so they take about as long as real ones and the response time doesn't show which usernames exist.
- The lock message appears only for real accounts, so it shows that such an account exists. This is a common trade-off.
- Locking can be used to lock someone else out on purpose.

## Limitations

- Users are stored in memory only and are lost when the program closes.
- It is a practice project and not ready for real use.

## Credits

The skeleton, test plan and logging notes were provided by VirtualWorks for internship practice.
