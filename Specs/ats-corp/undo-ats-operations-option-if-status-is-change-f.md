---
id: "undo-ats-operations-option-if-status-is-change-f"
title: "Roles v2: Undo status changes"
area: "ATS  corp"
stage: "Build"
design_required: true
bypass_reason: ""
owners: {"pm":"d7f9490f-1c46-48f0-a0df-25ca5de6cf25","design":null,"dev":null,"qa":null}
created_by: "d7f9490f-1c46-48f0-a0df-25ca5de6cf25"
version: 69
updated_at: "2026-12-21T05:44:04.208Z"
design_status: "approved"
design_session: "WA-mxtav3hh"
design_app: "corporate-react-v2"
design_preview: "https://corporate.design.dev.pluginlive.com/v2"
design_floor: 389645
feature: "roles-v2"
subfeature: "roles-v2/applicants"
---

# Roles v2: Undo status changes

## Why

Recruiters change candidate status a lot in Roles v2 — Move to a Stage, Reject (Not selected), Mark Offered, Offer Accepted/Rejected — often on multi-select bulk rows. A wrong row, a mis-click on "Reject" instead of "Move", or a bulk action fired on the wrong filter currently has no quick way back: the recruiter has to manually re-find the candidate and move them again, and by then a side-effect (assessment invite mail, offer mail) may already have gone out. Today's only safety net is a confirm-before-you-act dialog on Move/Accept/Reject/Mark Offered, plus one narrow, separate undo — the confirm-gated ↻ **Undo offer answer** hover control (corporate-react-v2, since 2026-11-27 DEV / 2026-11-30 UAT) — which only covers reverting an offer *answer* and has no time pressure. This spec replaces both of those older safety nets with a single, faster one: act immediately with no confirm step, then a brief Undo window covers mistakes across every status-changing action, not just offer answers.

## Outcome

After any candidate status-changing action in Roles v2, the recruiter sees a brief, dismissible confirmation (toast) with an **Undo** action. Clicking Undo within the window reverts the status change exactly, with no confirm dialog and no email/notification ever sent for the undone action. This cuts accidental-action recovery from "find the candidate again and manually move them back" to one click, and prevents candidates receiving a mail for an action the recruiter immediately reversed.

## What

- A toast/snackbar appears immediately after a status-changing action on the Roles v2 role page (`corporate-react-v2` `/v2/roles/:id`), for **every** such action, single-candidate and bulk alike (same window for both — no special-casing bulk):
  - **Move to a Stage** (any round, including Rejected / Not selected)
  - **Mark Offered**
  - **Offer Accepted** / **Offer Rejected**
- **No pre-action confirm dialog** for any of the above — the action applies immediately on click/selection, with the toast + Undo as the only safety net. This replaces today's "are you sure?" confirms on Move/Accept/Reject/Mark Offered.
- **The existing ↻ Undo offer answer hover control is removed** (it sat on the right side of the candidate row) — the toast's Undo is now the only way to undo any status change, offer answers included.
- The toast reads e.g. "Moved 3 candidates to Offer" with an **Undo** control and an explicit **Dismiss** (✕) control, anchored to the **bottom-left** of the viewport, and stays visible for **20 seconds** (initial default; expected to be tuned after real usage, not a hard constant). The remaining time is shown as a **linear, bottom-anchored depleting progress bar** on the toast itself (not a circular/ring loader, not numeric "Xs" text). The toast must stay fully on-screen at every supported viewport size — never clipped or pushed off the screen edge.
- **The candidate row updates to the new status immediately** (optimistic), the same as any status change today — there is no separate "Applying…" pending visual state on the row. The only sign the action is still reversible is the toast itself and its depleting bar.
- **There is no persistent pending-action tray or popover.** Undo is only available through the toast itself, while it's visible. Dismissing the toast (✕) or navigating away from the role page ends the toast's undo window early: the action commits immediately (its side-effect mail/invite, if any, fires right away rather than waiting out the rest of the 20s), since there is no other place left to trigger Undo from.
- Clicking **Undo** at any point while the toast is still showing:
  - Reverts the jrsm stage / `stage_dispatches` / offer-status rows — and the row's display — back to their immediately-prior value for every candidate in that action.
  - Adds a reversal entry to `role_activity_events` (not a silent rewrite) so the audit trail shows "moved then undone" rather than erasing history.
  - Guarantees no side-effect mail (assessment invite, offer mail, reminder) is sent for the undone action.
- **A second status-changing action on a candidate that is still inside an earlier action's pending window** does not block or silently clobber the first — the row simply updates to reflect the newest action, and the effective delay before anything actually commits (invisibly, on the backend) stacks with whatever pending window was already running on that candidate.
- Letting the window expire (toast times out naturally) commits the action for real — side-effects (invite mail, offer mail) fire only then, same timing semantics as today, just delayed by 20s, with no visible change to the row at that point since it already looked committed.
- **After the 20s window closes, an offer answer can still be switched directly** (Accepted ↔ Rejected, per the existing state-transition rules), but there is no dedicated control to send it back to "awaiting answer" anymore, since the old hover control is gone — flagged in Open questions.

## Acceptance criteria

1. **AC-1** Given a recruiter moves one or more candidates to a stage, rejects them, or marks them Offered on the Roles v2 role page, when the action is triggered, then it applies immediately with **no confirm dialog**, and a toast appears at the **bottom-left** of the screen, naming the action and candidate count, with **Undo** and **Dismiss** controls and a **linear, bottom-anchored depleting progress bar** (no circular loader, no numeric seconds text) showing the time left, and the affected rows update to the new status immediately.
2. **AC-2** Given the toast is visible, when the recruiter clicks Undo before it closes (by timeout or dismiss), then every candidate in that action reverts, in the UI and in the data, to its exact prior stage/status with no confirm dialog, and a reversal entry is written to `role_activity_events`.
3. **AC-3** Given a status change whose normal flow sends an email or assessment invite (e.g. a stage move that dispatches an assessment, or Mark Offered), when the recruiter clicks Undo while the toast is still showing, then that email/invite is never sent.
4. **AC-4** Given the 20s window expires naturally without Undo or Dismiss, then the status change's side effects (mail, invite) fire exactly as they do today, with no visible change to the row at that point since it already showed the new status.
5. **AC-5** Given an Offer Accepted/Rejected action is undone via the toast while it's still showing, then the candidate returns to Offered (awaiting answer). Given the toast has already closed (timed out or dismissed), the recruiter can still switch the answer directly (Accepted ↔ Rejected), but there is no dedicated control to return the candidate to "awaiting answer" — the old ↻ Undo offer answer hover control is removed.
6. **AC-6** Given a candidate already has a pending (not-yet-committed) action, when a second status-changing action is made on that same candidate before the first one commits, then the second action does not block, error, or silently discard the pending one on the backend — the row shows the latest status, and Undo (if triggered from that new action's toast) reverts to the state immediately before that latest action.
7. **AC-7** Given the recruiter dismisses the toast (✕) or navigates away from the role page while its 20s window is still running, then the action commits immediately (its side-effect mail/invite, if any, fires right away) — there is no pending-action tray or other surface for Undo to remain reachable from.
8. **AC-8** This applies to Roles v2 (`corporate-react-v2` + `corporate-node`) only — v1 legacy-role status changes are unaffected and keep today's immediate, non-undoable behaviour.
9. **AC-9** The toast renders fully within the viewport, anchored bottom-left, on every supported screen size (including smaller/zoomed viewports) — it never extends past the screen edge or becomes partially unreachable, and its time-remaining indicator is a linear depleting bar, never a circular loader or digit-based text (no "Undo available for Xs" anywhere in this feature).
10. **AC-10** Given Move to a Stage, Reject, Mark Offered, or Offer Accepted/Rejected, then no "are you sure?" confirm dialog appears at any point before the action — the toast + Undo is the only safety net.

## Out of scope

- Does not cover undoing assessment scores, retakes, or the existing Resend / Remind actions.
- Does not cover institute campus-invite accept/reject, or candidate deletion from a role.
- Does not apply to Auto-Pilot's automatic advance/reject (engine-driven moves with no recruiter click) — only recruiter-initiated actions get a toast.
- v1 (legacy, non-engine) roles' `updateStudentStatus` moves are out of scope for v1; this targets Roles v2 (`corporate-react-v2` + `corporate-node`) only, matching where stage-move/offer actions already live per roles-v2.md.
- PROD rollout is out of scope for the initial build — ships DEV/UAT first, same as the rest of Roles v2 (per `roles-v2.md`, most recent Roles v2 features are "PROD pending").
- A replacement way to send an already-committed offer answer back to "awaiting answer" (beyond the 20s window) is out of scope for this build — the old hover control that did this is removed, and nothing replaces that specific capability here (see AC-5, Open questions).

## Design

Build this on the **existing shared design-system package** already consumed by `corporate-react-v2` (the `ui` package, versioned — 0.2.6 on UAT per roles-v2.md — also used by the `assessment-creation` wizard) rather than one-off components:
- Use the design-system's own Toast/Snackbar component if one exists there already (check before adding a new one). The toast is the **only** surface for Undo — no separate pending-action tray, popover, or badge of any kind.
- **Position: bottom-left of the viewport**, not bottom-right or centered.
- **Window length: 3 seconds** (was 20s, then briefly discussed at 2.5s — settled at 3s). This is tight: the depleting bar's animation duration, the toast's mount time, and the undo-click hit target all need to read clearly in 3s — test this explicitly, since 3s is much less forgiving than the original 20s default.
- **Time remaining is a linear, bottom-anchored depleting progress bar on the toast** (not a circular/ring loader, not numeric "3s"/"2s" text).
- The toast must be reliably anchored within the viewport at every screen size — never clipped or pushed off-screen.
- **No per-row "Applying…" state** — the candidate row shows its new status immediately, same visual treatment as any committed status change today.
- **Remove the pre-action confirm dialogs** on Move to a Stage, Accept, Reject, and Mark Offered — Undo is now the only safety net, so these dialogs (and their copy in the content catalogue) should be removed, not just left unused.
- **Remove the ↻ Undo offer answer hover control** from the candidate row (the right-side hover affordance) — it's superseded by the toast's Undo and should not remain as a second, now-redundant path.
- **Dismiss (✕) and navigating away both end the toast's undo window early** and commit the action — design the Dismiss control (and any route-change handling) to trigger an immediate commit, not a silent background continuation and not a fallback tray.
- Pull toast copy from the design system's **content catalogue** (the same mechanism behind `empty_states` / `negative_actions` labels) — don't hardcode toast strings in-component.
- **Z-index:** fit the toast into the existing token scale in `src/styles/ds/app.css` (`--z-tooltip` 70, `--z-dialog` 80, `--z-popover` 90) — confirm the right tier with design.
- Bulk vs single-candidate toast copy, both from the catalogue.

Preview: https://corporate.design.dev.pluginlive.com/v2 · design session WA-mxtav3hh

## Build notes

- Side-effect holding is the core technical problem: today a stage move or Mark Offered fires its email/invite synchronously (or via immediate BullMQ dispatch) as part of the action. This becomes a **delayed dispatch** — queue the side-effect with a **3s** delay keyed by the `role_activity_events` row id, cancel the queued job on Undo. This delay is invisible to the recruiter: the row already shows the new status; only the mail/invite is held back.
- **Dismiss / navigate-away fires the delayed job immediately** (AC-7): since there's no tray or other surface to offer Undo once the toast is gone, the client needs to tell the backend to run the held dispatch right away rather than waiting out the remaining delay — a "commit now" call on unmount/dismiss, not a silent background timer.
- **Stacking delay (AC-6):** a second action on a candidate with an already-pending (undelivered) dispatch must extend/restart that candidate's delay to a fresh 3s from the new action — per-candidate there is at most one pending dispatch job at a time, and a new action cancels the old queued job and enqueues a new one with its own 3s delay and its own revert target.
- `PENDING_WINDOW_MS` in `src/lib/pendingActions.ts` (design preview) needs to change from 20000 to 3000 to match; the toast's `--undo-dur` CSS variable in `undoToast.ts` is already driven off `action.durationMs`, so it follows automatically once the constant changes.
- Reuse the existing activity-event model (`role_activity_events`, `stageMove { reason, by, at, from, to }` per roles-v2.md) for both the pending-action record and the revert entry, rather than a new table.
- `corporate-node`'s existing endpoints (`/final-round/decision`, `/applicants/offers`, the Move/Resend routes) are the natural place to add the delayed-dispatch + cancel/commit-now logic; `isDecisionApplicable`'s state-transition rules (roles-v2.md) still gate what a revert is allowed to produce.
- Bulk actions: one toast for the whole batch, but each candidate's delayed dispatch is tracked and cancellable independently.
- `corporate-node-v2` is not involved (Roles already moved off it per roles-v2.md); build happens against `corporate-node` + `corporate-react-v2` only (AC-8).
- **Removing confirm dialogs:** the build guard `tests/offer-marks-confirm.test.cjs` (prebuild, per roles-v2.md) exists specifically to check the confirm-before-action flow; it needs to be rewritten or removed to match the new no-confirm behaviour.
- **Removing the hover control:** delete the ↻ Undo offer answer UI (component + its call into the `offered` (undo) decision) from the candidate row. Confirm whether the backend `isDecisionApplicable` transition path for `offered` (undo) is still reachable from anywhere else before removing it server-side.
- No "Applying…" row state to build, and no shared/global pending-action store either — Undo is scoped entirely to the toast component's own lifetime. There is no pending-action tray/popover to build or remove — the design preview's toast-only implementation (`pendingActions.ts` / `undoToast.ts` / `atsUndoWindowMock.ts`) already reflects this; only the window-length constant needs updating.

## Rollout

DEV → UAT → PROD, following the same path as the rest of Roles v2 (per `roles-v2.md`, most Roles v2 features ship DEV+UAT first with PROD pending). No DB migration expected unless the revert needs its own event subtype on `role_activity_events` — confirm during build notes before assuming none.

## Open questions

1. **Offer-answer reversal after the 3s window:** with the ↻ Undo offer answer hover control removed, is direct Accepted ↔ Rejected switching enough, or does the product need a replacement way to send a committed offer answer back to "awaiting answer" once the window has passed? Currently out of scope (see Out of scope). A 3s window makes this more likely to matter in practice than the original 20s did, since recruiters have far less time to catch a mistake.
2. The window length has moved twice already (20s → briefly discussed 2.5s → settled at 3s). Worth confirming 3s is deliberate and not a typo for "30s", given how much shorter it is than every value considered so far, and given usability concerns about reacting within 3 seconds, especially for bulk actions where the recruiter has multiple names to read in the toast.
3. **Reversed from an earlier decision:** Undo was originally meant to be reachable "from anywhere in the app" via a persistent pending-action surface (open question #4 in the first pass). That surface is now removed — Undo only works while the toast itself is on screen, and dismissing/navigating away commits the action early. Flagging this explicitly since it's a direct reversal, not a refinement.
   - **Answer (Kushal Siddesh  PM, 2026-12-18):** reverse this please
