# Admin v2 — strangler-fig (LIVE on DEV and UAT; Create Assessments migrated)

The Admin portal is being rebuilt module-by-module behind a strangler-fig, the same
pattern as [institute-react-v2](../Institute/README.md) and
[corporate-react-v2](../Corporate/v2-strangler-fig.md). One new repo sits alongside
the v1 app; there is **no** admin-node-v2 — the BFF calls the existing `admin-node`.

| Repo | Checkout | Stack | Where it runs |
|---|---|---|---|
| `admin-react-v2` | `~/frontend/admin-react-v2` | Next.js 16.2.10 + React 19 + TS + Tailwind 4, `basePath=/v2` | DEV: systemd :3013 · UAT: systemd :3013 (since 2026-08-19) · PROD: not yet |
| `admin-react` (v1) | `~/frontend/admin-react` | webpack SPA, antd 4 + Redux | DEV `admin-react.service` (:3004) · UAT · PROD |

Created 2026-08-03 (`PluginLive-Technologies/admin-react-v2`, branch `Development`).
The org repo had to be created by hand: neither PAT on the DEV box (RajPluginLive,
vedantnadhe-creator) nor the MCP GitHub identity can `POST /orgs/.../repos` — 403
"You need admin access to the organization". Pushing to an existing repo is fine.

## Status

**Sign-in lands on v2** wherever `ADMIN_V2_MODULES` is non-empty (all envs `'analytics'` since 2026-12-26); v1 screens open framed inside v2 without v1 chrome. The legacy `/assessment` page redirects its Create Assessments action into v2; exiting creation returns to the original dashboard.

| Env | v2 app running | nginx `location /v2` | `ADMIN_V2_MODULES` |
|---|---|---|---|
| DEV | systemd :3013 | yes | `'analytics'` |
| UAT | systemd :3013 | yes | `'analytics'` (`.env.uat`) |
| PROD | k8s `pl-web/admin-react-v2` | ingress `admin-react-v2-0-live` path `/v2` | `'analytics'` (Vault `pl-v2-build-env-admin-react` v3, 2026-12-26) |

The switch is baked into the v1 bundle at build time. On PROD a Vault change needs a **new image tag**: `v2-release.sh` skips the
build when `<ref>-<sha>` is already in OCIR and pods use `IfNotPresent`, so deploy from another ref at the same commit (12-26 used
`release-v2.46`) or a new commit. Check: `checks/admin-v2-prod/landing.mjs` in `~/jev-qa`.

## Manage Assessments list + detail — real admin-node data (DEV + UAT 2026-10-14, PROD pending)

`/v2/assessment` (list) and `/v2/assessment/:id` (detail) were driven by `src/lib/dummy/*`; they now read admin-node.

- **List** — BFF `GET /v2/api/assessments` calls admin-node `getActiveAssessments` + `getCompletedAssessments` for college and corporate (`pageLimit` 5000) and maps rows in `src/lib/assessments/listRows.ts`. Search, filters, tabs and counts stay client-side over the whole set. Window times come from admin-node as IST wall-clock digits in a UTC column; the mapper subtracts 330 min to get the real instant. Status is derived from the window: future start → Upcoming, ended → Expired, ≤ 2 days left → About to expire, else Live. Rows are per occurrence (no recurring grouping). The Degree/Dept column shows "All candidates · N students" — admin-node's list `degreeDepartment` is the institute's whole course catalogue, not the audience, so it is not used. A row whose type has no card is skipped and logged (`rows skipped — no card for type(s)`).
- **Detail** — rows open `/v2/assessment/:id?segment=college|corporate`. BFF `GET /v2/api/assessments/:id?segment=` makes one unpaginated admin-node `getAssessmentDetails` call (map id, or Mix & Match group id) and builds both the Overview and the Candidates payloads (`src/lib/assessments/detailFromRoster.ts`). Unknown id → 404 "Assessment not found".
- **Candidate status** comes from admin-node's buckets: every candidate is in `sent` plus at most one of `completed` → Completed, `inProgress` → In progress, `droppedOff` → **Dropped off**, `pending` → Not started; in none (window closed, never started) → Not started. Shown in the Student-wise performance **Status filter** (with counts), CSV export and occurrence drawer — the table has no status column.
- **Score** = the type's overall number: `totalScore` (Communication, Mix & Match), `overallScore` (Behaviour), `aptitudeScores.overallPercentage`, `roleBasedScores.overallScore`, `customAssessmentScores.percentage`, `aiInterviewScores.overallScore`; only for Completed rows. Risk and level derive from it (`detailMetrics.ts`, shared with the dummy generator).
- **Not available from admin-node yet** (shows "—"): passing year, consistency, attempt rate, last submitted. **Still dummy:** student report drawer, Schedule-tab occurrence drawer, corporate single view. A real corporate assessment therefore renders the standard tabs (its demo Manage/Cancel header is not shown — the cancel was fake).
- **admin-node perf (same release):** `getActiveAssessments` (college) ran 3 sequential queries per row; degree info is now fetched once per institute, concurrently. DEV 204 rows 16.9 s → 1.2 s (byte-identical output); UAT 769 rows ~1.2 s.

Releases: admin-react-v2 DEV `e08e145` / UAT `bd4e237` (+ `0222426`, the UAT port of `caa9bec`); admin-node DEV `a4e23b3` / UAT `275ca41`.

**Security note (open):** admin-node `GET /assessment/getAssessmentDetails` has `isPrivate` commented out — the roster is readable without a token. The v2 BFF always sends the admin token, so enabling it would not break v2.

## Create Assessments handoff and return routing

`ADMIN_V2_CREATE_ASSESSMENT=1` in legacy Admin enables browser navigation to `/v2/assessment?create=1&type=college|corporate`. Selection proceeds to `/v2/assessment/new`. The temporary inline integration was reverted.

Cancel from the handoff picker and exit actions from the shared wizard navigate directly to legacy `/assessment`. These exits must not use Next's router, Link, or apiUrl, which would add `/v2` and open the listing. The missing-organisation Back link uses native navigation too. Internal step Back and Keep editing remain inside the wizard; creation success retains its existing confirmation flow.

See [shared assessment architecture and release](../../Assessment/shared-assessment-creation.md) for revisions and verification.

## The handoff is env-gated, not branch-gated

This is the one real difference from Corporate, and it exists because of what
happened there: the Roles nav flip was hand-edited into `navItems.js`, rode a
Development→UAT merge, and went live on a box with no v2 app. nginx there has only
`location /` → the v1 SPA, so `/v2/roles` was served **v1's index.html with a 200**
and rendered `PageNotFound`. Health checks and `curl -w %{http_code}` both looked
fine; the nav item was simply dead.

In `admin-react`, every top-level nav path resolves through a helper instead:

```js
// src/modules/Nav/navItems.js
const V2_MODULES = new Set(
  (process.env.ADMIN_V2_MODULES || '').split(',').map(k => k.trim()).filter(Boolean)
)
const v2Path = (key, legacyPath) => V2_MODULES.has(key) ? `/v2/${key}` : legacyPath
...
{ path: v2Path('assessment', '/assessment'), navTitle: 'Assessment', ... }
```

`ADMIN_V2_MODULES` is a comma-separated list of module keys live in v2 **on that
box**, read from its own **gitignored** `.env`. Empty or unset ⇒ every module stays
on the legacy screen, so the flip physically cannot travel through a branch merge.

`config/webpack.base.js` declares it via the **object** form of `EnvironmentPlugin`
(`{ ADMIN_V2_MODULES: '' }`) — the array form used for the other vars *throws* when
a var is missing, which would break the first UAT/PROD build after this landed.

## React-router cannot client-route into another app

A `/v2/*` path in `navItems.js` is not enough. `Nav/index.js`'s `onItemClick` calls
react-router's `navigate()`, which matches the path against **v1's** route table,
misses, and renders v1's 404 inside the v1 shell — the click looks broken. So:

```js
const hardNavIfV2 = path => {
  if (!path?.startsWith('/v2')) return false
  window.location.href = path
  return true
}
```

It runs **first** in `onItemClick`, before the Reports/Analytics accordion branches,
so a migrated one hops to v2 instead of toggling a now-empty accordion. The Analytics
sub-items derive their target from the parent `item.path` rather than a literal
`/dashboards`, so they follow the parent when it moves.

**Stale-bundle gotcha:** until a user hard-refreshes once after a v1 deploy, the old
bundle's handler is still running and has no `/v2` check.

## Route convention

A module's route is **`/v2/<key>`**, and the key is identical in both repos:
`admin-dashboard`, `meta-dashboard`, `onboarding`, `corporates`, `institutes`,
`assessment`, `feature-access`, `analytics`, `reports`, `users`, `system-config`,
`course-mapping`, `event-catalogue`, `ranking-algorithm`.

Note the keys that differ from the v1 path: `feature-access` → v1 `/assessmentAccess`,
`analytics` → `/dashboards`, `system-config` → `/systemConfig`, `course-mapping` →
`/coursemapping`, `event-catalogue` → `/eventcatalogue`, `ranking-algorithm` →
`/rankingAlgorithm`.

In v2, `config/nav.tsx` exports `firstV2Route` (the first `kind: "v2"` leaf) and
`(app)/page.tsx` redirects `/v2` there, so the landing page follows the migration
automatically. While nothing is migrated it renders an explainer instead.

## Migrating a module

1. Build it at `admin-react-v2/src/app/(app)/<key>/`, with its BFF endpoints under
   `src/app/api/` calling `adminNodeGet`.
2. Flip that entry in `src/config/nav.tsx` to `kind: "v2"`, `href: "/<key>"`.
3. Deploy admin-react-v2 to the target env **and** add a `location /v2` block to that
   env's admin nginx conf.
4. Only then, add `<key>` to `ADMIN_V2_MODULES` in that box's `.env` and rebuild v1.

Steps 3 and 4 are the ones that matter. Enabling a key in an env without the app and
the nginx block reproduces the Corporate failure exactly.

## Assessment wizard — current state (2026-08-19)

Reached from the legacy Create Assessments handoff at `/v2/assessment/new`. Exit actions return to legacy `/assessment`.

**"Generate with AI" and the JD file attach are both simulations.** Attaching a
file makes the Job description box read-only, shows a spinner and
"Parsing <name>…", then types generated text in a few characters at a time,
landing on "Parsed <name>". It looks exactly like extraction. **No
text-extraction is wired up** — nothing reads the PDF, and there is nowhere to
send one yet. Generate with AI goes through the same typing engine and is
likewise canned. Both share one timer ref, so starting either cancels a running
other rather than letting two reveals collide in the same field. Treat any JD
text these produce as placeholder, not as anything derived from the file.

**Custom Assessment can now be floated** (2026-08-20). It was the one type the
wizard could configure but never send: admin-node composes a Custom paper from
sections that are already rows in its own bank, referenced by `section_id`, and
the wizard only held them in the browser under generated ids — so the BFF
refused the float outright and told the admin to remove Custom to send the rest.
The float now **persists each section first** via `createSectionquestions` and
points the assign call at the ids that come back. Manual sections post their
questions as JSON (`correct_opt` is a **1-based index into the options actually
sent**, so dropping a blank option renumbers the answer with it rather than
marking the wrong one); an Excel section posts the sheet itself as multipart,
because admin-node is what parses it — including the images embedded in the rows.

**Step 3's candidate lists and sheet upload are real** (2026-08-20). "Use an
existing list" offered a hardcoded `B.Tech CSE` / `MBA-Fin` catalogue with
invented headcounts, and every uploaded file resolved to the same eight
fictional people after a 700 ms fake delay that always ended in "Parsed
successfully". Three admin-node endpoints back them now:

| Endpoint | Returns |
|---|---|
| `GET /assessment/getInstituteBatches?instituteId=` | the degree / department / passing-year cohorts a campus has students in, with true headcounts |
| `GET /assessment/getInstituteBatchStudents?instituteId=&degreeId=&streamId=[&passingYear=]` | that cohort's students as `{name, email, mobile}` |
| `POST /assessment/parseCandidateSheet` (multipart) | an uploaded XLSX/CSV read into `{candidates, skipped}` |

The cohorts come from the same three columns the broadcast scope picker reads
(`student.current_course.degree_id / stream_id / ended_on`), so a list here
reaches the cohort a broadcast would. A cohort with **no passing year on file**
is still real students and is offered as "No year" rather than dropped.

The sheet is parsed in admin-node, not the browser, because admin-node already
carries `exceljs` — the wizard would otherwise need a spreadsheet library of its
own to read a file whose contents it immediately posts back. Header aliases are
accepted (`email` / `email id` / `e-mail`, `mobile` / `phone number`, …), rows
with no usable email and duplicate emails are dropped, and the **count of
skipped rows is returned and shown** — a dropped row is a candidate who would
not be invited. Rosters are returned in full for the same reason: silently
sampling a cohort the admin was told held N students would float to fewer people
than promised.

**Mobile numbers are normalised at parse time** (2026-09-24, admin-node
`app/helpers/candidateSheetRows.js` → `normaliseMobile`). The wizard accepts a
mobile only as exactly 10 digits (`/^\d{10}$/` in the shared
`assessment-creation` package), so a sheet row like `91 9786514765` used to
land red with *"Mobile number must contain exactly 10 digits"* and block Save
(reported by Jershini on corporate v2 Float → Upload a sheet). The parser now
reduces an Indian number written with a country code or trunk zero — `+91`,
`91`, `0091`, `0`, with any spaces/dashes — to its 10 digits. Anything else
(`+971…`, too short) is **returned untouched** so the wizard still flags it
instead of silently truncating a foreign number. Applies to both corporate and
admin wizards (same endpoint). Numbers typed manually or edited inline in the
wizard still must be exactly 10 digits — only India is supported by design.

**A recipient row must be complete before it is floated** (2026-08-20).
`parseCandidateSheet` answers with `{name, email, mobile}` — a sheet has no
institute column, so admin-node never sends one — while the wizard's
`RecipientCandidate` also carries `instituteName`. The mix-match BFF built its
`bulkUploadData` by reading `candidate.instituteName.trim()` off every
recipient, so an **uploaded row, or a saved custom list cloned from one, threw
`TypeError: Cannot read properties of undefined (reading 'trim')`** before the
handler's `try` — which Next answers as a bare 500, with no error body for the
wizard to show ("Float responded 500"). Picking an existing institute batch was
never affected: `/api/entities/batches` already filled the column with `""`.

Two fixes, source and boundary: `parse-sheet` now fills `instituteName` on every
parsed row, and the row builder lives in `src/lib/assessments/bulkUploadRows.ts`
and **coerces every column instead of trusting it** (`typeof v === "string" ? v.trim() : ""`).
The draft is client input arriving from three recipient sources that do not all
write the same fields, so one absent column must not be able to fault the float.
A real admin-node refusal now surfaces as its own message again instead of
being masked by a 500.

**Corporate has no suggested lists** — there is no enrolled population behind a
company, so the section says so rather than rendering an empty box that reads as
a failed load. Custom lists work for both segments.

**Saved-list rows come in two spellings (2026-09-16, DEV+UAT).** v1's upload drawer
stores `assessment.student_lists.students_data` rows as `first_name` / `last_name`
plus the cohort (`degree`, `department`, `passingYear`); v2's own save writes
`firstName` / `lastName`. The BFF normaliser (`lib/assessments/savedRecipientLists.ts`)
reads both. Before, a v1-saved member's name fell back to their email and the invite
opened "Dear jershini.y+…@pluginlive.com y"; the cohort was dropped too, which is what
admin-node needs to enrol a list member who is not yet a student at the campus. v2 now
also persists the cohort on save so its own lists round-trip the same way.

**Type-list ordering.** Only Pre-Assessment Registration is pinned (first,
undraggable, lock icon instead of a grip). AI Interview was briefly pinned last
the same way (`a78c17b`) — that was never a requirement and was reverted in
`eee9ddb`, including in the mix-match payload builder, which now maps
`draft.typeKeys` directly with no reordering. AI Interview is freely draggable.

**Evaluation parameter descriptions are back** (2026-08-20). The BFF mapped each
suggested parameter down to `{name, weight}` and threw the description away.
That is not cosmetic: the interview engine serialises the whole parameter into
both the question-generation and the scoring prompt, so the description is what
tells the model what a bucket measures — without it the interview was questioned
and scored against bare names. v1 forwarded `ai.parameters` verbatim and never
had this. Each row now carries its description under the name and weight.

**Field changes worth knowing:** Listening audio accent is now a two-option
RadioCardGroup (`US`, `Indian`) rather than a five-option dropdown; `US` is
listed first but the seeded `defaultConfig` is **`Indian`**. The cards send
their **label** as the value, so every label must exist in `ACCENT_CODES`
(`src/lib/assessments/communicationAccent.ts`) — narrowing the catalogue without
updating that map is what made `US` floats ship Indian audio until 2026-09-02
(see `Assessment/communication.md`); unknown labels now throw rather than
defaulting. Role Based's Industry/domain carries the standard optional tag (it was
always optional in practice — `buildJobDescription` treats blank as absent — it
just did not say so); AI Interview's Difficulty curve select is gone from the
config panel but the field remains in `AiInterviewConfig`, `defaultConfig` and
the mix-match payload defaulting to `"Flat"`, the same way Probing Style was
removed earlier and still defaults to `"Neutral"`.

**The Step 3 validity control was added and then removed** (2026-08-27). A
"Per-assessment validity (days)" box briefly appeared on one-time floats — first
derived from the start/end window, then, for corporate, as a real stored column.
Both are gone: the whole per-assessment-validity idea was dropped in favour of
warning the admin how long is left **when they add a candidate** and letting
them extend the assessment's own end date there. See
[Assessment/admin.md](../../Assessment/admin.md). Step 3 is back to the state
`bd45305` left it in — validity appears only inside `RecurringSchedule`.

**A recurring schedule keeps its own separate validity input** inside
`RecurringSchedule`, and that one really is a stored column
(`assessment_schedules.assessment_validity_days`) sizing **each generated run** —
a different number from the schedule's overall start/end window, which the single
window cannot express. Corporate never reaches it: recurring schedules are
college-only (`unschedulableSelectionReason`), because the nightly scheduler
assigns with `isOtpInvite: false` and would send a corporate candidate the
password-flow email instead of an OTP. v1 draws the same boundary — its validity
input lives inside the `entityType !== 'corporate'` scheduled-distribution block
(`AssessmentSelect.js`), so corporate never had one there either.

Round-trip, month/year-boundary and empty/backwards-window cases are covered in
`src/lib/assessments/schedule.test.ts`. See also
[Assessment/schedule.md](../../Assessment/schedule.md) for the matching
admin-node fix — the immediate diagnosis assign used to hard-code a 10-year
window and ignore the configured validity.

**Assessment duration's date/time fields open their picker from anywhere in the
box** (2026-08-31). The control is four native `<input type="date">`/`type="time"`
elements inside one `.input-shell`, and a native date input only opens its picker
from the trailing calendar/clock glyph — clicking the `mm/dd/yyyy` text just
focuses a segment. That read as a dead End date field, especially since the CSS
already paints the whole input with `cursor: pointer`. `StepSendAssessment`'s
`openNativePicker` now calls `showPicker()` from an `onClick` on all four
duration inputs plus the custom-recurrence date. Typing still works (the picker
is dismissible, the segments stay editable), and the `try/catch` falls back to
the old glyph-only behaviour where `showPicker` is missing (pre-Chrome 99 /
Safari 16 / Firefox 101). Any new native date input in this wizard needs the same
handler — the browser gives no way to widen the picker's hit area from CSS.

**The same control used to truncate the time value** (2026-08-31). A styled
native `<input type="time">` needs ~104px to show `hh:mm AM/PM` plus its clock
glyph; `.cfg-datetime input[type="time"]` gave it `flex: 0 1 90px`, and
`min-width: 0` on the inputs let it shrink further (down to ~70px in the compact
college variant), so `02:29 PM` rendered as `02:29 PI`. A native date/time input
has no scrollbar and no ellipsis — it truncates silently, and `scrollWidth`
never exceeds `clientWidth` because the UA shadow DOM clips internally, so the
usual overflow check cannot detect it. The time input is now `flex: none` (its
content width), no `min-width: 0` survives in `.cfg-datetime`, and the row wraps
rather than shrinking anything under its value. The arrow hides on
`@container (max-width: 560px)` instead of the old 640px viewport media query:
the compact variant is `calc(50% - 8px)` wide, so on a wide screen it is tight
while the viewport query never fires. Anything added to this shell has to be
sized from content — the viewport is the wrong measure here.

**Step 4's Audience row showed raw ids, not a cohort name** (2026-08-31).
`draft.audience` was `Record<batchKey, boolean>`, keyed by
`degreeId|streamId|passingYear` — Step 3 fetches `degreeName`/`streamName` to
render the picker row but discarded them on select, so Step 4 had nothing to
show but the key itself, and its `k.replace("|", " ")` only replaces the
*first* `|` — so a selected cohort rendered as two UUIDs, a space, then
`|2026`. `audience` is now `Record<batchKey, label>`: still keyed by id
(cohort names collide — a campus can hold two degree rows both called "BE"),
valued by the label Step 3 already built for the picker
(`batchLabelOf` in `StepSendAssessment.tsx`). A key is absent when unselected
rather than `false`; `toggleAudience` and `removeRecipient`'s auto-uncheck
`delete` it instead. Step 4 also names selected **saved lists** now — before,
picking one cleared `audience` entirely and the row fell back to the generic
"Existing batches".

## Auth — admin-node wants the RAW token

v2 is same-origin with v1, so it reads v1's JWT from `localStorage.token` (falling
back to the redux-persist `persist:root` → `auth` slice) and forwards it to its own
Route Handlers as `Authorization: Bearer <token>`.

**`admin-node`'s `verifyToken` feeds the entire `Authorization` header straight into
`jwt.verify()` — it does not strip a `Bearer ` prefix.** `lib/api/adminNode.ts`
therefore sends the **raw** token, matching v1's `utils/adminRequest.js`; a
Bearer-prefixed header 401s. The auth service behaves the same way. Only the BFF
itself speaks Bearer.

## Env

Server-only (read at runtime): `ADMIN_API_URL`, `AUTH_API_URL`.
Baked into the client bundle at build time by `next build`: `NEXT_PUBLIC_BASE_PATH`
(`/v2`), `NEXT_PUBLIC_V1_BASE` (empty = same origin), `NEXT_PUBLIC_LOGIN_URL`.

A DEV-built image calls DEV APIs forever regardless of the container's runtime env —
build each environment's image for that environment. The `Dockerfile` refuses to
build without `.env.prod` rather than silently baking an env-less bundle.

## Ports

DEV: institute-react-v2 :3011, corporate-react-v2 :3012, **admin-react-v2 :3013**.
UAT numbers them differently — 3011 is `pil-ai-learning` there, so institute is
:3012, admin :3013 and corporate :3014. Never copy a port from a DEV unit file.
Full UAT topology:
[Infrastructure/v2-apps-uat-topology.md](../../Infrastructure/v2-apps-uat-topology.md).

## Shared creation package

The creation wizard now comes from `design-system` as `@pluginlive-technologies/assessment-creation` 0.1.2 in Admin and Corporate v2. Legacy Admin redirects into v2 and does not install the package. See [shared assessment architecture and release](../../Assessment/shared-assessment-creation.md). Institute is excluded.

## Mobile side menu (below 1024px)

Below 1024px the v2 sidebar is a drawer opened from the top-bar menu button. When open it uses `--z-overlay` (50), above the scrim (45) and the top bar (40); at the default `--z-sticky` the scrim swallows every tap on the menu. It closes on a tap outside, or on picking a v2 item: the shell stays mounted across client-side navigation, so `Sidebar.tsx` `Leaf` closes it itself. The drawer is `100dvh` tall so the phone browser's address bar doesn't hide the account row. PROD pending (2026-12-30).

At every width only the main menu (`.side-nav-main`) scrolls when the window is short; the logo and account row stay in view. The collapsed 72px rail hides its scrollbar until it expands. The account menu opens beside its row, or above it when there is no room (phones).
