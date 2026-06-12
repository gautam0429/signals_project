Django Signals & Custom Python Classes Assignment
This repository contains the completed technical assignment covering advanced Django model signals behavior and Python's custom iteration protocols.

Django Signals Assignment
1. Project Overview & Architecture
This project implements a reproducible automated test suite using a custom Django management command to verify three core properties of Django signals:

Synchronicity: Whether handlers block the main execution flow.

Threading: Whether signals execute on the caller's active thread.

Transaction Scope: Whether database modifications made inside a signal respect the atomicity boundaries of the caller.


SIGNALS_PROJECT/
│
├── SIGNALS_PROJECT/
│   ├── __init__.py
│   ├── settings.py      # App registration & SQLite config
│   ├── urls.py
│   └── wsgi.py
│
├── core/
│   ├── __init__.py
│   ├── apps.py          # Connects signals on ready()
│   ├── models.py        # MainModel and LogModel definitions
│   ├── signals.py       # Receiver implementation with tracking prints
│   └── management/
│       └── commands/
│           └── run_signal_tests.py  # Test engine
│
└── manage.py

2. Conceptual Explanations & Proof Analysis
Question 1: Are Django signals executed synchronously or asynchronously?
Answer: By default, Django signals are executed synchronously.

Proof from Log Output: During Scenario 1, the execution log displays [Caller] Saving MainModel instance... and then completely stalls. The signal handler kicks in, triggers an intentional time.sleep(2) delay, and only after the receiver wraps up does control return to the caller. The total duration tracked by the caller reads 2.02 seconds. If execution were asynchronous, the save operation would register near 0.00 seconds while the signal handled its delay in the background.

Question 2: Do Django signals run in the same thread as the caller?
Answer: Yes, Django signals run within the same thread as the invoking process.

Proof from Log Output: The unique operating system thread ID is explicitly tracked and printed in both scopes. The logs show:

---> [Caller Thread ID]: 15176

---> [Signal Thread ID]: 15176

Because these thread identities match perfectly, it proves definitively that execution never forks to a background thread resource.

Question 3: Do Django signals run in the same database transaction as the caller?
Answer: Yes, signals run within the same database transaction block as the execution caller.

Proof from Log Output: In Scenario 2, MainModel.objects.create() is called inside a transaction.atomic() block, immediately triggering the signal receiver which writes a matching record to LogModel. When an explicit ValueError exception is thrown right after, a database rollback is forced. The script then audits the database:

Post-Rollback counts -> MainModel: 0, LogModel: 0

Because the row added by the signal handler was discarded along with the caller's object, it proves that the signal does not commit independently; its lifecycle is tied to the caller's transaction context.


3. Setup and Execution Instructions (Windows cmd)
Follow these commands step-by-step from your root folder to initialize and execute the project:


:: 1. Navigate to your project root folder
cd C:\signals_project

:: 2. Activate your Python virtual environment
venv\Scripts\activate.bat

:: 3. Generate database structural blueprints
python manage.py makemigrations core

:: 4. Build the database tables (SQLite)
python manage.py migrate

:: 5. Execute the automated signal test runner
python manage.py run_signal_tests


4. Verified Log Output Demonstration


==================================================
RUNNING DJANGO SIGNALS TEST SUITE
==================================================

>>> Scenario 1: Checking Sync/Async and Thread Matching
[Caller Thread ID]: 15176
[Caller] Saving MainModel instance...

--- [Signal Receiver Started] ---
[Signal Thread ID]: 15176
[Signal] Artificial sleep starting for 2 seconds...
[Signal] Artificial sleep finished.
[Signal] LogModel entry created inside signal handler.
--- [Signal Receiver Finished] ---

[Caller] Save operation completed in 2.02 seconds.

>>> Scenario 2: Checking Transaction Rollback
Initial counts -> MainModel: 1, LogModel: 1
[Caller] Inside atomic transaction block. Creating MainModel instance...

--- [Signal Receiver Started] ---
[Signal Thread ID]: 15176
[Signal] Artificial sleep starting for 2 seconds...
[Signal] Artificial sleep finished.
[Signal] LogModel entry created inside signal handler.
--- [Signal Receiver Finished] ---

[Caller] Triggering an exception to force rollback...
[Caller] Exception caught successfully.

Post-Rollback counts -> MainModel: 0, LogModel: 0
==================================================


