---
id: "undo-ats-operations-option-if-status-is-change-f"
title: "undo ats operations option - if status is change for a brief time there should be an undo option to reverse the action made"
area: "ATS  corp"
stage: "Idea"
design_required: true
bypass_reason: ""
owners: {"pm":"d7f9490f-1c46-48f0-a0df-25ca5de6cf25","design":null,"dev":null,"qa":null}
created_by: "d7f9490f-1c46-48f0-a0df-25ca5de6cf25"
version: 4
updated_at: "2026-12-18T17:44:38.298Z"
---

# undo ats operations option - if status is change for a brief time there should be an undo option to reverse the action made

## Why

Recruiters change candidate status a lot in Roles v2 — Move to a Stage, Reject (Not selected), Mark Offered, Offer Accepted/Rejected — often on multi-select bulk rows. A wrong row, a mis-click on "Reject" instead of "Move", or a bulk action fired on the wrong filter currently has no quick way back: the recruiter has to manually re-find the candidate and move them again, and by then a side-effect (assessment invite mail, offer mail) may already have gone out. Roles v2 already ships one narrow undo — the confirm-gated ↻ **Undo offer answer** hover control (corporate-react-v2, since 2026-11-27 DEV / 2026-11-30 UAT) — but it only covers reverting an offer *answer*, requires a confirm dialog, and has no time pressure. There is no equivalent for the much more common actions (stage move, reject, mark offered) and no fast, low-friction "I just did that, undo it" path anywhere in the product.

## Outcome

After any candidate status-changing action in Roles v2, the recruiter sees a brief, dismissible confirmation (toast) with an **Undo** action. Clicking Undo within the window reverts the status change exactly, with no confirm dialog and no email/notification ever sent for the undone action. This cuts accidental-action recovery from "find the candidate again and manually move them back" to one click, and prevents candidates receiving a mail for an action the recruiter immediately reversed.

## What

- A toast/snackbar appears immediately after a status-changing action on the Roles v2 role page (`corporate-react-v2` `/v2/roles/:id`), for both single-candidate and bulk actions:
  - **Move to a Stage** (any round, including Rejected / Not selected)
  - **Mark Offered**
  - **Offer Accepted** / **Offer Rejected** (the manual answer, separate from the existing persistent "Undo offer answer" hover control, which stays as-is for after the toast expires)
- The toast reads e.g. "Moved 3 candidates to Offer · Undo" and stays visible for a fixed, short window (default 8–10s, exact value an open question below).
- Clicking **Undo** before the window closes:
  - Reverts the jrsm stage / `stage_dispatches` / offer-status rows to their immediately-prior value for every candidate in that action.
  - Adds a reversal entry to `role_activity_events` (not a silent rewrite) so the audit trail shows "moved then undone" rather than erasing history.
  - Guarantees no side-effect mail (assessment invite, offer mail, reminder) is sent for the undone action — side-effects tied to the action must be held until the undo window passes, not fired immediately and then also sent on undo.
- Letting the window expire (or navigating away / refreshing) commits the action normally — side-effects fire then, same as today.
- Does not replace the existing ↻ Undo offer answer control; that remains the way back after the toast window has closed.

## Acceptance criteria



## Out of scope



## Design



## Build notes



## Rollout



## Open questions


