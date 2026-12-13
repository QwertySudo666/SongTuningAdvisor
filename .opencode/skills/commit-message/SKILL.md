---
name: Commit Message
description: Always propose a ready-to-use commit message in the reply after changing files
metadata:
  opencode/autoinvoke: true
---

## Purpose

Every reply that changed the repository must end with a ready-to-use commit
message, so the user can commit without writing one. Do this even when the user
did not ask for a commit.

## When to use

- Any task that creates, edits, renames, or deletes files.
- Any task that changes config, migrations, dependencies, or docs.

Skip it only when the reply contains no file changes (pure questions,
explanations, read-only exploration).

## Workflow

1. Before writing the message, run `git status --short` and `git diff` (plus
   `git diff --cached`) to see the real, final set of changes.
2. Write one message per logical change set. If unrelated changes are mixed,
   say so and provide a message per group.
3. Base the message only on what actually changed. Never claim tests passed
   unless they were run in this task.
4. Prefer the repository's existing commit style (check `git log --oneline -10`).
5. Never include secrets, `.env` contents, tokens, or credentials.

## Message format

- Subject: imperative mood, ≤ 72 characters, no trailing period.
  `Fix Alembic ignoring .env database settings`
- Blank line, then a short body explaining why (the problem), not just what.
- Body bullets (each ≤ 72 chars) for the notable changes.
- If relevant, state the verification line: `Tests: 167 passed`.

## Output

End the reply with a fenced `text` block:

```text
Fix Alembic ignoring .env database settings

Alembic read sqlalchemy.url from alembic.ini, where user:password was
hardcoded, so it never used the app settings and failed with password
authentication errors on the VM.

- build the URL from core.config settings in online and offline modes
- remove the hardcoded URL from alembic.ini
- drop the debug print that corrupted --sql output
- add tests for offline rendering and settings-based URL resolution
```

Do not run `git commit` unless the user asks for a commit. If they do ask,
use the proposed message (adjusting it only for accuracy).
