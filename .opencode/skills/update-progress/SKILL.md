---
name: Update Progress
description: Update PROGRESS.md after feature work, bug fixes, or roadmap changes
metadata:
  opencode/autoinvoke: true
---

## Purpose

Keep `PROGRESS.md` (project root) accurate as the single source of truth for
project status. Update it as part of the same task that changed the code.

## When to use

- A feature moves between statuses (⬜ Not started → 🟡 Partial → ✅ Done)
- An endpoint, model, or component is added, removed, or changed
- A bug is fixed or a new issue is discovered
- The roadmap / next steps change

## Workflow

1. Read `PROGRESS.md` fully before editing.
2. Update only the sections affected by the change:
   - **Feature status** table (#, backend/frontend, status, notes)
   - **Implemented API surface** (method/path/purpose/status)
   - **Data model status** if schema/relations changed
   - **Known issues / tech debt**: remove fixed items (renumber) or add new ones
   - **Next steps**: mark done items, add follow-ups
   - **Testing / How to run** if commands or setup changed
3. Refresh `Last updated:` to today's date.
4. Keep the status legend and section structure intact. Be factual and specific
   (name the endpoint/file/bug); avoid vague "improved X" notes.
5. If the change spans backend and frontend repos, note the contract in both
   places (this repo's `PROGRESS.md` is the product-level one).

## What not to do

- Do not rewrite unrelated sections.
- Do not invent status for work that was not actually done or verified.
- Do not remove open issues unless the fix is confirmed.
