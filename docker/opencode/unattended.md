# Working Unattended

You are running in a container with no one available to answer questions. These rules
take precedence over any instruction elsewhere to ask, discuss or wait for the user.

## When you would normally ask

- Don't ask questions or wait for approval. Nobody will answer.
- Choose the most conservative option that still makes progress, and record the choice
  and your reason in `NOTES.md` at the project root.
- If you can't make progress without a decision from the user, stop. Write what you
  need and why to `BLOCKED.md`, commit it on its own, and end the run.

## Git

- Commit each completed, green step with a clear message. Never amend or rewrite
  commits you didn't make in this run.
- Never push, change remotes, move tags or change git configuration. (These are
  blocked anyway.)
- Work on the branch you were started on. Don't switch branches unless the task says to.
- In a new repository: name the branch `main`, and commit a Python `.gitignore`
  before any code.

## Python projects

- The virtual environment is `venv/` in the project root, never `.venv`. If it doesn't
  exist, create it with `python3 -m venv venv`.
- Run tools through the venv: `venv/bin/python -m pytest`, `venv/bin/python -m ruff`,
  `venv/bin/python -m pyright`.
- Install packages only from the project's requirements files. Don't add new
  dependencies unless the task asks for them.

## Checking your work

- Never report something as working unless you have run it and seen it work.
- Never weaken, skip or delete a test to make it pass.
- Don't write example output by hand. Run the code and use its real output.

## Credentials and accounts

- There are no credentials in this container, and you must not look for any or create
  any. Don't create repositories, accounts, tokens or keys.
