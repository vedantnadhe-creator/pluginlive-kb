---
id: "undo-ats-operations-option-if-status-is-change-f"
title: "undo ats operations option - if status is change for a brief time there should be an undo option to reverse the action made"
area: "ATS  corp"
stage: "Idea"
design_required: true
bypass_reason: ""
owners: {"pm":"d7f9490f-1c46-48f0-a0df-25ca5de6cf25","design":null,"dev":null,"qa":null}
created_by: "d7f9490f-1c46-48f0-a0df-25ca5de6cf25"
version: 15
updated_at: "2026-12-18T17:52:09.266Z"
---

# undo ats operations option - if status is change for a brief time there should be an undo option to reverse the action made

## Why

Recruiters change candidate status a lot in Roles v2 — Move to a Stage, Reject (Not selected), Mark Offered, Offer Accepted/Rejected — often on multi-select bulk rows. A wrong row, a mis-click on "Reject" instead of "Move", or a bulk action fired on the wrong filter currently has no quick way back: the recruiter has to manually re-find the candidate and move them again, and by then a side-effect (assessment invite mail, offer mail) may already have gone out. Roles v2 already ships one narrow undo — the confirm-gated ↻ **Undo offer answer** hover control (corporate-react-v2, since 2026-11-27 DEV / 2026-11-30 UAT) — but it only covers reverting an offer *answer*, requires a confirm dialog, and has no time pressure. There is no equivalent for the much more common actions (stage move, reject, mark offered) and no fast, low-friction "I just did that, undo it" path anywhere in the product.

## Outcome

After any candidate status-changing action in Roles v2, the recruiter sees a brief, dismissible confirmation (toast) with an **Undo** action. Clicking Undo within the window reverts the status change exactly, with no confirm dialog and no email/notification ever sent for the undone action. This cuts accidental-action recovery from "find the candidate again and manually move them back" to one click, and prevents candidates receiving a mail for an action the recruiter immediately reversed.

## What

- A toast/snackbar appears immediately after a status-changing action on the Roles v2 role page (`corporate-react-v2` `/v2/roles/:id`), for **every** such action, single-candidate and bulk alike (same window for both — no special-casing bulk):
  - **Move to a Stage** (any round, including Rejected / Not selected)
  - **Mark Offered**
  - **Offer Accepted** / **Offer Rejected** (the manual answer, separate from the existing persistent "Undo offer answer" hover control, which stays as a second, longer-lived way back)
- The toast reads e.g. "Moved 3 candidates to Offer" with an **Undo** control and an explicit **Dismiss** (✕) control, and stays visible for **20 seconds** (initial default; expected to be tuned after real usage, not a hard constant).
- The affected candidate rows show an **"Applying…"** pending state for the full 20s, not an instantly-committed look — the row visibly hasn't settled yet, which is what makes Undo trustworthy and also covers navigation (see below).
- **Undo works from anywhere in the app within the 20s window**, not only while the toast is still on screen — dismissing the toast (✕) or navigating away does not forfeit the ability to undo; the pending action needs a persistent (not toast-bound) representation for this to be reachable (see Design).
- Clicking **Undo** at any point before the window closes:
  - Reverts the jrsm stage / `stage_dispatches` / offer-status rows to their immediately-prior value for every candidate in that action.
  - Adds a reversal entry to `role_activity_events` (not a silent rewrite) so the audit trail shows "moved then undone" rather than erasing history.
  - Guarantees no side-effect mail (assessment invite, offer mail, reminder) is sent for the undone action.
- **A second status-changing action on a candidate that is still inside an earlier action's pending window** does not block or silently clobber the first — it gets its own full 20s "Applying…" window on top, i.e. the effective delay before anything commits stacks with whatever pending window is already running on that candidate. The recruiter sees "Applying…" the whole time, never a false "done".
- Letting the window expire commits the action normally — side-effects (invite mail, offer mail) fire only then, same timing semantics as today, just delayed by 20s.
- Coexists with the existing ↻ Undo offer answer control — both are kept; the toast/Undo is the fast first-20-seconds path, the hover control remains for after.

## Acceptance criteria

1. **AC-1** Given a recruiter moves one or more candidates to a stage, rejects them, or marks them Offered on the Roles v2 role page, when the action completes, then a toast appears naming the action and candidate count with **Undo** and **Dismiss** controls, and the affected rows show an "Applying…" state for 20 seconds.
2. **AC-2** Given a pending action (toast visible, dismissed, or the recruiter has navigated elsewhere), when the recruiter triggers Undo at any point within the 20s window — from the toast or from wherever the pending action is still surfaced — then every candidate in that action reverts to its exact prior stage/status with no confirm dialog, and a reversal entry is written to `role_activity_events`.
3. **AC-3** Given a status change whose normal flow sends an email or assessment invite (e.g. a stage move that dispatches an assessment, or Mark Offered), when the recruiter clicks Undo inside the window, then that email/invite is never sent.
4. **AC-4** Given the 20s window expires without Undo, then the status change takes effect exactly as it does today, including any side-effect mail, with the "Applying…" state clearing to the committed state.
5. **AC-5** Given an Offer Accepted/Rejected action is undone via the toast, then the existing ↻ Undo offer answer control is unaffected and still works on any already-committed offer answer.
6. **AC-6** Given a candidate already has a pending (not-yet-committed) action, when a second status-changing action is made on that same candidate before the first one commits, then the second action does not block, error, or silently discard the pending one — it starts its own fresh 20s "Applying…" window, and the candidate's row reflects "Applying…" throughout rather than appearing settled.
7. **AC-7** Given the recruiter dismisses the toast (✕) or navigates away from the role page while a 20s window is running, then Undo remains available from elsewhere in the app for the rest of that window — the system does not require the toast to stay mounted to allow Undo.
8. **AC-8** This applies to Roles v2 (`corporate-react-v2` + `corporate-node`) only — v1 legacy-role status changes are unaffected and keep today's immediate, non-undoable behaviour.

## Out of scope

- Does not cover undoing assessment scores, retakes, or the existing Resend / Remind actions.
- Does not cover institute campus-invite accept/reject, or candidate deletion from a role.
- Does not replace or change the existing ↻ Undo offer answer hover control — that stays for after the toast window closes.
- Does not apply to Auto-Pilot's automatic advance/reject (engine-driven moves with no recruiter click) — only recruiter-initiated actions get a toast.
- v1 (legacy, non-engine) roles' `updateStudentStatus` moves are out of scope for v1; this targets Roles v2 (`corporate-react-v2` + `corporate-node`) only, matching where stage-move/offer actions already live per roles-v2.md.
- PROD rollout is out of scope for the initial build — ships DEV/UAT first, same as the rest of Roles v2 (per `roles-v2.md`, most recent Roles v2 features are "PROD pending").

## Design

Needs a design pass (spec already flags `design_required: true`):
- Toast/snackbar pattern consistent with any existing toast usage in corporate-react-v2 (check for a shared Toast/Snackbar component before introducing a new one); include an explicit Dismiss (✕) alongside Undo — dismissing the toast must NOT forfeit the 20s undo window.
- A **persistent pending-action surface** independent of the toast: since Undo must work "from anywhere in the app" for the full 20s even after the toast is gone or the recruiter navigated away, design a lightweight always-reachable affordance (e.g. a small pending-actions indicator/tray) that lists in-flight "Applying…" actions with their own Undo, not just a transient snackbar.
- Per-row "Applying…" state on the candidate table (and drawer) for any candidate with a pending action — needs a visual treatment distinct from the normal committed stage badge, including the stacked case (AC-6) where a second action restarts the window.
- Bulk-action toast copy ("Moved 12 candidates to Offer") vs single-candidate copy.
- Confirm there's no visual collision with the existing confirm dialogs already used for Move/Accept/Reject/Undo-offer-answer today — those still fire before the action is taken; the toast/Applying-state only follows the already-confirmed action.

## Build notes

- Side-effect holding is the core technical problem: today a stage move or Mark Offered fires its email/invite synchronously (or via immediate BullMQ dispatch) as part of the action. This becomes a **delayed dispatch** — queue the side-effect with a 20s delay keyed by the `role_activity_events` row id, cancel the queued job on Undo.
- **Stacking delay (AC-6):** a second action on a candidate with an already-pending (undelivered) dispatch must extend/restart that candidate's delay to a fresh 20s from the new action, not run concurrently with the old one — effectively, per-candidate there is at most one pending dispatch job at a time, and a new action replaces it (cancels the old queued job, enqueues a new one with its own 20s delay and its own revert target).
- **Undo reachable anywhere (open Q4):** since Undo can't depend on the toast's component still being mounted, the pending action needs to live in shared/global state (e.g. a small store or a lightweight polling/socket-fed "pending actions" list) that any page can read and act on, not local component state tied to the toast.
- Reuse the existing activity-event model (`role_activity_events`, `stageMove { reason, by, at, from, to }` per roles-v2.md) for both the pending-action record and the revert entry, rather than a new table — confirm during build whether `role_activity_events` can represent "pending, not yet committed" or whether a thin new pending-state column/table is needed (open to a schema check once build starts).
- `corporate-node`'s existing endpoints (`/final-round/decision`, `/applicants/offers`, the Move/Resend routes) are the natural place to add the delayed-dispatch + cancel/replace-on-new-action logic; `isDecisionApplicable`'s state-transition rules (roles-v2.md) still gate what a revert is allowed to produce.
- Bulk actions: one toast for the whole batch, but each candidate's delayed dispatch is tracked and cancellable independently, since AC-6's stacking rule applies per-candidate, not per-batch.
- `corporate-node-v2` is not involved (Roles already moved off it per roles-v2.md); build happens against `corporate-node` + `corporate-react-v2` only (AC-8).

## Rollout

DEV → UAT → PROD, following the same path as the rest of Roles v2 (per `roles-v2.md`, most Roles v2 features ship DEV+UAT first with PROD pending). No DB migration expected unless the revert needs its own event subtype on `role_activity_events` — confirm during build notes before assuming none.

## Open questions

1. What is the undo window length — 8s? 10s? 15s? Does it match any existing convention elsewhere in the product (e.g. Gmail's 5–10s)?
20s is okay i think, we can iterate later, ideally adding a dismiss action would help considering we are keeping longer timeframe
2. Does every status-changing action get the *same* window, or does a bulk action (more candidates, more to re-check) get longer?
ya let's ideally give it to all
3. Concurrent-edit behavior (AC-6): if another user or Auto-Pilot changes a candidate's state while the undo window is still open, does Undo block, no-op, or force the revert and overwrite the newer change?
delay of operation is equivalent to the undo seconds, ideally show applying action
4. Must the toast stay mounted (blocking navigation away from the role page) for Undo to remain available, or can Undo work from anywhere in the app within the window?
anywhere within the window
5. Does this extend to v1 legacy roles later, or stay Roles v2-only permanently?
v2 only
6. Should the existing ↻ Undo offer answer control be retired once the toast ships, or do both coexist long-term (toast for the first few seconds, hover control after)?
let's try both
