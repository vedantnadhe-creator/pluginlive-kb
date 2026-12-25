# Bulk candidate upload (LIVE on DEV + UAT since 2026-09-01)

An admin uploads the candidate list a placement cell actually sent — any
columns, no template — instead of waiting for each candidate to fill in the
application form. Every uploaded row becomes a **real applicant** on the role:
it appears under Applicants and enters the evaluation workflow exactly like
someone who applied.

PROD is **pending**.

## Where it lives in the product

Two entry points, both the same flow:

- **Create-role wizard → "Invite institutes & NGOs" (step 4)** — an *Upload
  candidates* card below the two invitation columns.
- **Role page → Applicants tab** — in the empty state, and above the pipeline
  once applicants exist, so a list that arrives later still has a home. The
  role header's **⋮ → Upload candidates** jumps here; that menu, next to *Share
  application form*, is where people look for it first, and both entries are
  ways of getting candidates onto a role.

Both offer **Download template** (a two-sheet `.xlsx`, `Candidates` +
`Instructions`) and **Upload candidate list**. The template is a convenience,
never a contract: the pipeline maps whatever columns arrive, so a TPO's own ERP
export works too.

## The mapping review is mandatory

Uploading imports nothing on its own. One LLM call per **workbook** — headers
plus three sample rows, ~1.5K tokens — proposes a header→field mapping, and an
admin confirms or corrects it in a grid before a single row lands. Each row
shows the column, an example value from the file, the destination field, and a
one-clause reason ("sample values are 10-digit").

Mapping once per file rather than reasoning per row is both cheaper and far more
reviewable: a wrong mapping applied to 500 rows is expensive to unpick and
obvious to spot in a grid.

Enforced in the database, not only in service code — `bulk_upload_batches` has a
CHECK preventing a batch leaving `awaiting_mapping` while `confirmed_mapping IS
NULL`.

## Flow

```
upload .xlsx ─▶ corporate-node-v2 stores it (unguessable name)
             ─▶ FDN /api/corporate-bulk/inspect  (fetches the file back by URL)
             ─▶ mapping grid, admin confirms
             ─▶ FDN /api/corporate-bulk/commit
                  · rows → candidates_raw_data (source='corporate_bulk')
                  · returns the applicant projection
             ─▶ corporate-node-v2 enrols each row:
                  insertSubmission() + enqueueScreeningOne()
             ─▶ Applicants tab + evaluation workflow
```

In the wizard the role does not exist yet (its single `POST /roles` fires from
the same screen's **Create role** button), so the mapping is confirmed first and
committed after the role is created. On the role page the commit is immediate.
Import is ordered **after** role creation deliberately: a failure leaves a
retryable batch rather than an orphan.

## Endpoints

`corporate-node-v2` (admin-authed, holds the shared secret):

| Route | Does |
|---|---|
| `GET /v2/roles/candidate-template.xlsx` | the workbook to hand a placement cell |
| `POST /v2/roles/bulk-upload/inspect` | multipart; returns the proposed mapping. Imports nothing, takes no role id |
| `POST /v2/roles/:id/bulk-upload/commit` | applies the confirmed mapping and enrols applicants |
| `GET /v2/roles/:id/bulk-upload/batches` | per-row import status |

`form-data-normalization` (server-to-server, `X-API-Key`):
`/api/corporate-bulk/{inspect,commit,batches}`.

## What screening judges on

The screening stage used to require a résumé. That is wrong for a campus batch —
those candidates have no file, only a spreadsheet row. The **screening stage
card now offers Resume only / Form only / Resume + form**, stored as
`config.screeningSource` on the stage's free-form JSONB config (no migration).

| Mode | Behaviour |
|---|---|
| `resume` | judge the résumé; with nothing else to fall back on, a candidate with no readable résumé and an empty form is recorded as unscreenable |
| `form` | judge the application answers; the résumé is not read |
| `both` *(default)* | use whatever the candidate has, falling back to answers when there is no résumé |

### Every question reaches the agent

Application answers are stored keyed by **field id**, so screening used to be
handed `{"core_4": "I enjoy helping people…"}` with no idea `core_4` was
*"Why this role?"*. Every qualifying question a recruiter added was unreadable by
the stage whose job is to qualify candidates.

Answers are now resolved against the role's form and rendered as
`Question: answer` lines. A bulk-uploaded candidate never saw a form and its keys
are already the spreadsheet's own headers, so **a question asked as a spreadsheet
column reaches screening the same way**. Checkboxes read Yes/No rather than
`true`, multi-selects are joined, and the budget is 12K characters — anything
still cut is declared in the block rather than dropped silently.

### An unreadable résumé is skipped, not fatal

A dead link, a missing file or a parser that chokes is a problem with the
plumbing, not the person. The résumé is skipped, the application carries the
verdict, and the reason is recorded *and* put in front of the model so a skipped
résumé stays visible instead of quietly becoming a low score. Screening refuses
only when there is genuinely nothing to judge: no readable résumé **and** too
little on the form.

`both` matches the previous behaviour, so roles nobody reconfigures are
unaffected. A résumé that **was** supplied but could not be read still errors
under `resume` and `both` — that signal has caught real parser bugs.

Measured on a 10-candidate campus import: `resume` → all 10 correctly flagged
unjudgeable, `form` → all 10 scored with no errors, `both` → scored via the
answers fallback.

## Exporting a round's applicants

`GET /v2/roles/:id/applicants/export.xlsx?stageId=&stageLabel=&fit=&search=`
(BFF: `/v2/api/roles/:id/applicants/export`), surfaced as **Export to Excel** on
the Applicants heading inside the per-round applicants drawer — the surface
behind the fit chips. It works on **every round**, not just screening: omit
`stageId` for screening, pass it for a later round.

The download mirrors the drawer exactly — the open fit tier, the typed search,
the same order. Rows are recomputed server-side from `getApplicants()` rather
than taken from the caller, so the file is authoritative and the query string
only says which slice to build.

Columns are the fixed set (name, contact, fit, score, the round's per-component
breakdown, stage/outcome, why, applied on) **plus one column per question the
candidate answered**, resolved through the same `labelAnswers` the screening
prompt uses — a form field appears under its question text, a spreadsheet import
under its own column header.

- A question column is dropped only when it says nothing new for **any**
  candidate. Nearly every form asks for name/email/phone, which the sheet
  already has, so it was shipping "Full name" beside "Name" with the same
  string; a column that merely coincides for one person still carries
  information for the rest.
- A candidate the agent could not judge has no rationale but does have an error
  — the Why column shows it rather than leaving an unexplainable blank.

## Reading a score breakdown

Two things routinely confuse people comparing two candidates' breakdowns.

**The tier is not a count of criteria met.** It is the model's holistic 0-100
match score against the stage's own pass bar, with a fixed 20-point medium band
below it (`fit.ts`). At `passBar: 75` that means **Strong >= 75, Medium 55-74,
Weak < 55** (the default screening bar is 80 since 2026-12-15 → Strong >= 80, Medium 60-79) — so a candidate on 53 lands in Weak two points short of Medium, and
a candidate meeting *more* criteria can still score lower, because unmet
REQUIRED criteria pull the score down hard while `(preferred)` ones are not
gates at all.

**The screening pass bar is editable in the builder** (since 2026-09-02). It was
hidden there on the reasoning that a pass bar is an assessment-score gate — but
screening has its own bar in the same `config.passBar` key, `fitTier()` grades
against it, and the read-only stage summary always printed it. So the one number
deciding who advances was visible and unchangeable: a live role sat at 75 while
its best applicant scored 68, and nothing in the builder said why nobody moved.
It shows on the screening stage as **Match score ≥ N%**, distinct from an
assessment round's **Assessment score ≥ N%**.

The stage summary also used to count the builder's empty criterion rows, so
seven criteria plus one unfilled "Add More" line read *"8 criteria"* — one more
than the agent actually judged against, since it drops blanks.

**Criterion names used to drift.** The model paraphrased the names it reported
on — one UAT role showed **62 distinct names for 7 configured criteria across
115 candidates** — so the same criterion appeared under a different label on
each candidate's card and it looked as though the criteria had been edited
between screenings when they had not. Names are now re-applied server-side from
the configured criteria (`alignParameterNames`), and the prompt asks for them
verbatim and in order. A mismatched count keeps the model's own names rather
than pinning a verdict on the wrong criterion. **Verdicts stored before this
keep their old labels; only re-screened candidates pick it up.**

## Gotchas

- **Columns the form never asked reach normalization** (since 2026-11-25, corporate-node Development `40fc530a`,
  UAT `4077e149`). `recordApplicationResponses` appends every answered column the role's Google Sheet lacks to its
  header row (`headersWithAnsweredColumns`, case-insensitive, campus headers excluded) before appending the rows.
  Before, only the form's columns were written, so Class X/XII marks, PG, internship etc. were silently dropped
  and the student was created without them (they stayed visible only as raw answers in the drawer).
- **Percentage cells are read as shown** (same commits). An Excel cell formatted `88.20%` stores `0.882`;
  `readMappedRows` now reads percentage-formatted numeric cells as their display text (`readPercentCellsAsShown`).
  Other cells stay raw (mobiles keep 10 digits). Date cells already arrive as `YYYY-MM-DD` (`cellText`).

- **Only sheets the admin mapped are ingested.** Our own template ships an
  `Instructions` tab; without this guard uploading it created 21 junk candidates
  from its prose. Skipped sheets come back as `skipped_sheets`.
- **`PUBLIC_BASE_URL` differs by environment.** It is the app **origin** on DEV
  but already carries `/v2` on UAT. FDN fetches the uploaded workbook over that
  URL, so the builder normalises both forms — otherwise it produces
  `.../v2/v2/api/uploads/...` and 404s. UAT also sets
  `BULK_UPLOAD_FETCH_BASE_URL` explicitly.
- **The fetch URL is unauthenticated.** FDN has no session, so the workbook is
  stored under an unguessable UUID filename — that name is the only protection.
- **The mapper targets a curated 23-field core**, not all 813 slugs in
  `normalized_columns`; that table is self-appending and holds junk like
  `checkbox_testing`. Unmapped columns pass through to `raw_data` untouched for
  the normalization worker, exactly as before.
- **Model is `COLUMN_MAPPER_MODEL`** (default `gemini-2.5-pro`, via the LiteLLM
  gateway). `claude-opus-5` is the intended model once an Anthropic key is
  registered on the gateway.
- **De-duplication is one application per email per role** — the same rule the
  apply form enforces, so re-running an import tops up rather than duplicating.
- **Résumé links are stored but not fetched.** A `Resume Link` column lands in
  `cv_url`; nothing downloads or parses it yet.
- **`chatJson` has no JSON repair**, so roughly 1 in 10 screenings can die on a
  malformed model reply. Pre-existing, affects all screening, not just imports.

## Schema

`candidate_ingestion_schema` (in `uat_pluginlive`, **shared by DEV and UAT**):

- `candidates_raw_data.job_role_id` / `.corporate_id` + `source='corporate_bulk'`
- `bulk_upload_batches` — one row per workbook; proposed vs confirmed mapping
- `candidate_resume_assets` — résumé provenance (created, not yet written to)

DB-Scripts: `Corporate Bulk Candidate Upload/20260831T083545Z__corporate_bulk_candidate_upload.sql`.
Applied DEV + UAT 2026-08-31; PROD pending.

## Deploying

`form-data-normalization` is **excluded from push-to-Development CI/CD** — deploy
it with `./auto_deploy.sh form-data-normalization <branch>` on the target box.
`corporate-react-v2` uses `./auto_deploy.sh corporate-react-v2 UAT` (menu 24);
`corporate-node-v2` is **not** in the UAT deploy menu and is pulled, built and
restarted by hand (`systemctl restart corporate-node-v2.service`).

## Sheet preview on drop (since 2026-11-26, DEV + UAT; PROD pending)

On the role screens (Create role › Add candidates, role page › Add candidates) a dropped XLSX/CSV is read at once
through this pipeline's `inspect`: the column mapper (headers + sample values) finds the name / email / phone columns
whatever they are called ("Candidate Name", "Name of the Student" + "Last Name", "College Mail", "WhatsApp No.", or a
header like "Details" whose values are names). `inspect` now returns per sheet `preview: [{name, email, mobile}]` — the
proposed mapping applied to every row with the same `_apply_mapping` commit uses (first + last name joined, ExcelReader's
"N/A" blanks dropped, 9876543210.0 → 9876543210). corporate-node passes it through; corporate-react-v2
(`useAddCandidates` → `readRoleSheet`) lists it read-only (Name / Email / Phone, first 50 then "and N more"); rows with
no valid email or a duplicate are counted in the "skipped" notice. Takes ~3–4 s (the mapper call). Continue is
unchanged: it still inspects + commits the original file, so each sheet costs one extra mapper call and leaves one
unused `awaiting_mapping` batch. The assessment wizard keeps admin-node's fixed-alias reader. FDN DEV `7d746a5`→
Development / UAT `2fae4f0`; corporate-node UAT `8b72694b`; corporate-react-v2 UAT `04b7255`.

## Form filled from CVs and sheet columns (since 2026-12-03, DEV + UAT; PROD pending)

Role page / Create role → **Add candidates** now fills each candidate's **application form answers** before they enter
the pipeline. The preview is unchanged and stays fast (name / email / phone only). On **Update Candidates**
(`commitUpload`), if any row has a CV we stored at preview or a column that is not a form question, the rows are parked in
the private bucket (`<BULK_PREFIX><corporateId>/<batchId>.pending.json`) and the roles-v2 queue job **`intake.enrich`**
(`services/RoleUploadEnrichService.js`) runs:

- **CV rows**: the stored CV (`role-applications/recruiter-cvs/…`, key read back from the signed link in "Upload CV (PDF)")
  is read against the role's form by the apply page's autofill (`RoleApplyService.suggestFromResume`, task
  `pl/corp-apply-autofill`; answers go through `validateAnswers`, so choice/number/date rules hold). 3 CVs at a time.
- **Sheet rows**: columns `bulkRowToItems` could not place (now flagged `extra: true`) are matched to form questions by
  label (spacing/punctuation-insensitive), then by **one model call per upload** (task **`pl/corp-sheet-form-map`**, text,
  gemini-3.8-flash → gpt-6-luna, 30 s); a mapping is kept only for a real non-file question, each question once.
- Only **blank** answers are filled — what the recruiter / sheet gave wins. Any failure records the row as uploaded.
  Then the same intake as before (`recordApplicationResponses` → sheet → normalization), plus activity
  `applicants.bulk_enriched` with counts. Candidates appear after this (~20–40 s for a few CVs); the success toast says so.
- Without the engine queue (`ROLES_V2_ENGINE_ENABLED` off) or with nothing to fill, commit records at once, as before.

Columns that match no form question stay `extra` items: the candidate drawer lists them under **"Additional details (from
upload)"** and the applicants **Export Sheet leaves them out** (the export follows the form). Uploads made before this were
not re-filled.

Gateway: `pl/corp-sheet-form-map` registered + granted to the corp-node key on DEV and UAT (normal + forced fallback
verified); **must be registered on PROD before release**. Commits: corporate-node DEV `355ec783`, UAT `432ce5c6`;
corporate-react-v2 DEV `a833bf28`, UAT `5af149cd`. Tests: `test/roleUploadEnrich.spec.js`,
`npm run test:upload-extra-section`. E2E via the real queue on DEV and UAT: a CV filled 18 form answers in ~21 s.

**Gotcha — the queue needs Redis writable.** DEV and UAT corp-node share the Redis on the DEV box (`:6377`, container
`redis-6377`, data on `/data`). On 2026-12-03 `/data` hit 100 % and Redis refused writes (`MISCONF … unable to persist`),
stopping every queue on both envs (AI match, roles engine, this job); `docker builder prune` freed it. Check `df -h /data`.

## Full names on forms with First name + Last name (UAT + PROD 2026-12-10)

`bulkRowToItems` (corporate-node `app/helpers/rolesV2Intake.js`) splits a full name at the **first** space, as the CV parser and normalization do.
It used to split at the last space, so a name whose last word normalization rejected was refilled from the CV and the middle words came out twice
("QA Jev CV 072800" → "QA Jev CV Jev CV 072800"). Fix `fed0c751` (Development), `09cd10a6` (UAT), `8c104e40` (PROD, `v2-release`). Rows saved before the fix keep the doubled name.

## CV links checked at commit + queue intake (DEV + UAT 2026-12-25; PROD pending)

Commit rejects a row (counted `failed`) whose CV link points into our bucket outside
`role-applications/<roleId>/` or `role-applications/recruiter-cvs/<corporateId>/` — this covers
the CV-only upload (browser-built workbook) and workbook CV columns. External (Tally) links pass.
For `intake_mode='queue'` roles the committed rows go to normalization by queue job, not the
Sheet. See `application-intake-queue.md`.
