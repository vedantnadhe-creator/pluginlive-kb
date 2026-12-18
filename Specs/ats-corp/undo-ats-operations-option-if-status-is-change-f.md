---
id: "undo-ats-operations-option-if-status-is-change-f"
title: "undo ats operations option - if status is change for a brief time there should be an undo option to reverse the action made"
area: "ATS  corp"
stage: "Design"
design_required: true
bypass_reason: ""
owners: {"pm":"d7f9490f-1c46-48f0-a0df-25ca5de6cf25","design":null,"dev":null,"qa":null}
created_by: "d7f9490f-1c46-48f0-a0df-25ca5de6cf25"
version: 24
updated_at: "2026-12-18T18:42:29.665Z"
design_status: "building"
design_session: "WA-mxtav3hh"
design_app: "corporate-react-v2"
design_preview: "https://corporate.design.dev.pluginlive.com/v2"
design_floor: 389608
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
- The toast reads e.g. "Moved 3 candidates to Offer" with an **Undo** control and an explicit **Dismiss** (✕) control, and stays visible for **20 seconds** (initial default; expected to be tuned after real usage, not a hard constant). The toast/bar is fixed to the viewport and must stay fully on-screen at every supported viewport size — never clipped or pushed off the bottom edge.
- **The candidate row updates to the new status immediately** (optimistic), the same as any status change today — there is no separate "Applying…" pending visual state on the row. The only visible sign the action is still reversible is the toast/pending-action surface and its Undo control.
- **Undo works from anywhere in the app within the 20s window**, not only while the toast is still on screen — dismissing the toast (✕) or navigating away does not forfeit the ability to undo; the pending action needs a persistent (not toast-bound) representation for this to be reachable (see Design).
- Clicking **Undo** at any point before the window closes:
  - Reverts the jrsm stage / `stage_dispatches` / offer-status rows — and the row's display — back to their immediately-prior value for every candidate in that action.
  - Adds a reversal entry to `role_activity_events` (not a silent rewrite) so the audit trail shows "moved then undone" rather than erasing history.
  - Guarantees no side-effect mail (assessment invite, offer mail, reminder) is sent for the undone action.
- **A second status-changing action on a candidate that is still inside an earlier action's pending window** does not block or silently clobber the first — the row simply updates to reflect the newest action, and the effective delay before anything actually commits (invisibly, on the backend) stacks with whatever pending window was already running on that candidate.
- Letting the window expire commits the action for real — side-effects (invite mail, offer mail) fire only then, same timing semantics as today, just delayed by 20s, with no visible change to the row at that point since it already looked committed.
- Coexists with the existing ↻ Undo offer answer control — both are kept; the toast/Undo is the fast first-20-seconds path, the hover control remains for after.

## Acceptance criteria

1. **AC-1** Given a recruiter moves one or more candidates to a stage, rejects them, or marks them Offered on the Roles v2 role page, when the action completes, then a toast appears naming the action and candidate count with **Undo** and **Dismiss** controls, fully visible on-screen (never clipped or overflowing the viewport), and the affected rows update to the new status immediately.
2. **AC-2** Given a pending action (toast visible, dismissed, or the recruiter has navigated elsewhere), when the recruiter triggers Undo at any point within the 20s window — from the toast or from wherever the pending action is still surfaced — then every candidate in that action reverts, in the UI and in the data, to its exact prior stage/status with no confirm dialog, and a reversal entry is written to `role_activity_events`.
3. **AC-3** Given a status change whose normal flow sends an email or assessment invite (e.g. a stage move that dispatches an assessment, or Mark Offered), when the recruiter clicks Undo inside the window, then that email/invite is never sent.
4. **AC-4** Given the 20s window expires without Undo, then the status change's side effects (mail, invite) fire exactly as they do today, with no visible change to the row at that point since it already showed the new status.
5. **AC-5** Given an Offer Accepted/Rejected action is undone via the toast, then the existing ↻ Undo offer answer control is unaffected and still works on any already-committed offer answer.
6. **AC-6** Given a candidate already has a pending (not-yet-committed) action, when a second status-changing action is made on that same candidate before the first one commits, then the second action does not block, error, or silently discard the pending one on the backend — the row shows the latest status, and Undo (if triggered) reverts to the state immediately before that latest action.
7. **AC-7** Given the recruiter dismisses the toast (✕) or navigates away from the role page while a 20s window is running, then Undo remains available from elsewhere in the app for the rest of that window — the system does not require the toast to stay mounted to allow Undo.
8. **AC-8** This applies to Roles v2 (`corporate-react-v2` + `corporate-node`) only — v1 legacy-role status changes are unaffected and keep today's immediate, non-undoable behaviour.
9. **AC-9** The toast/pending-action bar renders fully within the viewport on every supported screen size (including smaller/zoomed viewports) — it never extends past the bottom edge or becomes partially unreachable.

## Out of scope

- Does not cover undoing assessment scores, retakes, or the existing Resend / Remind actions.
- Does not cover institute campus-invite accept/reject, or candidate deletion from a role.
- Does not replace or change the existing ↻ Undo offer answer hover control — that stays for after the toast window closes.
- Does not apply to Auto-Pilot's automatic advance/reject (engine-driven moves with no recruiter click) — only recruiter-initiated actions get a toast.
- v1 (legacy, non-engine) roles' `updateStudentStatus` moves are out of scope for v1; this targets Roles v2 (`corporate-react-v2` + `corporate-node`) only, matching where stage-move/offer actions already live per roles-v2.md.
- PROD rollout is out of scope for the initial build — ships DEV/UAT first, same as the rest of Roles v2 (per `roles-v2.md`, most recent Roles v2 features are "PROD pending").

## Design

Build this on the **existing shared design-system package** already consumed by `corporate-react-v2` (the `ui` package, versioned — 0.2.6 on UAT per roles-v2.md — also used by the `assessment-creation` wizard) rather than one-off components:
- Use the design-system's own Toast/Snackbar component if one exists there already (the wizard and Roles v2 both already pull shared components from it — check before adding a new one in `corporate-react-v2` itself). Include an explicit Dismiss (✕) alongside Undo — dismissing must NOT forfeit the 20s undo window.
- Pull toast and pending-state copy from the design system's **content catalogue** (the same mechanism behind `empty_states` / `negative_actions` labels per roles-v2.md), so wording stays consistent with the rest of the product and so DEV-only strings don't leak the way the catalogue already had to special-case for UAT (host-stripping rule in roles-v2.md) — don't hardcode toast strings in-component.
- **Z-index:** corporate-react-v2's layering is already tightly tiered (`src/styles/ds/app.css`: `--z-tooltip` 70, `--z-dialog` 80, `--z-popover` 90 — getting this wrong has already caused real bugs, e.g. a drawer at 71 blocking a dropdown at 70). The toast and the persistent pending-action tray need their place in that same token scale, not an ad-hoc z-index — confirm the right tier with design before implementation, since both must sit above normal content but the tray likely needs to coexist with open dialogs/drawers too.
- A **persistent pending-action surface** independent of the toast: since Undo must work "from anywhere in the app" for the full 20s even after the toast is gone or the recruiter navigated away, design a lightweight always-reachable affordance (e.g. a small pending-actions indicator/tray, built from the design system's existing badge/popover primitives rather than new ones) that lists in-flight "Applying…" actions with their own Undo.
- Per-row "Applying…" state on the candidate table (and drawer) for any candidate with a pending action — use the design system's existing status-badge treatment (it already renders committed stage badges) rather than a new visual language, including the stacked case (AC-6) where a second action restarts the window.
- Bulk-action toast copy ("Moved 12 candidates to Offer") vs single-candidate copy — both sourced from the catalogue, not hardcoded.
- Confirm there's no visual collision with the existing confirm dialogs already used for Move/Accept/Reject/Undo-offer-answer today — those still fire before the action is taken; the toast/Applying-state only follows the already-confirmed action.

Preview: https://corporate.design.dev.pluginlive.com/v2 · design session WA-mxtav3hh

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

All six open questions from the first pass are answered and folded into What / AC / Design / Build notes above (20s default window with Dismiss, same window for single and bulk, stacking delay + "Applying…" state for concurrent edits, Undo reachable app-wide, Roles v2 only, both undo mechanisms coexist). Nothing outstanding right now; the 20s figure is expected to be revisited once there's real usage data, per the answer to Q1 — not a new open question, just a known future iteration.
