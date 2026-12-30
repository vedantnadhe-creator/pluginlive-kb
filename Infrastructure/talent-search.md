# Talent search and student versions

Ranked candidate search over a separate `talent` schema, plus a full version history of each
student profile. Live on DEV, UAT and (2026-12-09) PROD. Backend only: no product screen uses it yet.
The only UI is the test page `/talent-search` on `dev.pluginlive.com` (masked PROD copy) and
`uat.pluginlive.com` (real UAT data), behind basic auth.

**PROD (2026-12-09):** worker `pl-v2-form-data-normalization-talent-worker-1` on pl-v2-app (in `services.txt`, so releases roll it), tasks `pl/talent-*` on the v2 gateway, 113,598
students and baseline versions filled (615 MB). `/api/talent` is limited to the internal network by Ingress `form-data-normalization-talent-internal`, because PROD has no
`API_SECRET_KEY` in Vault and uses the default in `config/settings.py`. Set a real key (here and in its callers, e.g. corporate-node) before opening it. "Who changed it" is empty on PROD:
the student-node part was reverted in v1.43.

**PROD full rebuild (2026-12-25, after release-v2.46):** all 118,913 students queued into `talent.event_queue` in 60 batches
of 2,000 (next batch once < 200 open), 20:42–21:05 UTC; 118,913 profiles rebuilt (868 new), 0 failed, worker errors 0. Only 26
new typed values went to AI (the 12-09 build had classified ~60k; cap `TALENT_AI_DAILY_SPELLING_LIMIT` 2,000/day), so AI cost
≈ cents. Script `~/lmsv2-db-merge/talent-rebuild.sh` on DEV (re-runnable; uses plprodadmin). 23,849 students are `is_test`
(kept, visible to tester admins only); 13,015 non-test rows have no name.

**Analytics hidden from the admin v2 sidebar (2026-12-25):** the "Analytics" nav item is commented out in
`admin-react-v2/src/config/nav.tsx` (DEV ce07a5c, UAT c8333f1). The `/v2/analytics` page still opens by URL, and the
old v1 admin "Meta Dashboard" menu still links to it. Ask OLI is reached via **Talent search** in the sidebar.

**Admin Ask OLI on UAT (2026-12-23):** `https://admin.uat.pluginlive.com/v2/analytics` → Ask OLI. FDN UAT bb93513
(360 filters, marks 0 = unknown, tier widening, query_log + reply cache, Gemini without cache_control, `X-Viewer-Id`),
admin-node UAT cfa3f39 (`/meta-dashboard/talent-search`, versions + go back), admin-react-v2 UAT 2802524 (Analytics
page + Ask OLI; UAT keeps its full sidebar and lands on Assessment, "Analytics (new)" added after it; root layout must
import `icon.css` or icons render huge). DB scripts 360 search, query_log, timings/cache applied on UAT. All 47,233 UAT
profiles rebuilt (queued in batches of 2,000, ~9 min). admin-node `.env.uat` gained `NORMALIZATION_API_URL`
(`http://172.17.0.1:5013`) + `NORMALIZATION_API_KEY` (= FDN `API_SECRET_KEY`). UAT gateway `pl/talent-search` stays on
gemini-3.8-flash: gemini-3.1-flash-lite is not a UAT gateway model, and copying the model entry through the API does
not copy the hidden Vertex credentials (it failed with "default credentials not found" and was removed).
The Analytics dashboard tiles are still mock data; only the Ask OLI candidate search is live.

**Search rules + text/date filters (DEV 12-23/24, UAT 2026-12-24; PROD pending).**
- A **must-have means the candidate has it**: musts are a plain `WHERE` (index-only); missing data never passes.
  Nice-to-haves only score. An unranked named college is a "no" for a college-tier must-have. The reply's `matched`
  equals `total` now (kept for the admin heading).
- **Text filters** `email`, `name`, `phone` (ops contains / starts_with / ends_with / eq; phone compares digits only)
  and **date** `registered_at` (after / before / within_days) — `talent.attribute_def` rows of `data_type` text/date,
  read from `student.student_personal_profile` / `student.students` (LEFT JOIN only when used). Trigram indexes
  `spp_primary_email_trgm`, `spp_contact_digits_trgm`, `students_full_name_trgm` + `students_created_at_idx`.
- **Exclude mode** on any filter ("not", "other than"): `NOT coalesce(match,false)`, keeps candidates with no data,
  never scores. Chip prefix "Not: ".
- @pluginlive.com accounts are test students → shown only to tester admins (`X-Viewer-Id`), so "email ends with
  @pluginlive.com" returns 0 for a non-tester.
- DB script `Talent Search/20261224T071217Z__talent_text_date_filters.sql`: the index part sets `search_path` to
  `public` because `gin_trgm_ops` lives there and FDN's UAT connection defaults to `candidate_ingestion_schema`.
- UAT: FDN 54de68b, admin-node 71dd0ae (schema accepts the new ops + exclude + Ask OLI invite routes; needs
  `ROLES_V2_INTERNAL_TOKEN` = corporate-node's, added to `.env.uat` 12-24), admin-react-v2 e2140c1.
- **Talent search page on UAT (2026-12-24, admin-react-v2 UAT `0bf67c8`):** `/v2/talent-search` (Ask OLI as a
  full page: OLI searching/no-results states, recent searches, reset confirm, **Invite to a role** with real
  invites), the amber **New** tag on its sidebar item, the site-wide OLI guide hidden on that page, and the
  signed-out fix (a v1 screen framed in the v2 shell sends the whole tab to sign-in).
- **UAT admin now matches DEV (2026-12-24):** sign-in lands on `/v2/talent-search`; the v2 sidebar is DEV's
  (Talent search · Corporates · Institutes · Analytics · every remaining v1 screen framed at `/v2/v1/<path>`,
  Assessment not in the nav), minus LMS courses (Course Builder not on UAT). admin-react-v2 UAT `c1cbdaa`;
  admin-react (v1) UAT `04a94a10` = 62ea0e4 (no v1 header/sidebar when framed), f99541a + 914cb11 (sign-in →
  `/v2/` where `ADMIN_V2_MODULES` is non-empty), cccb807 (in-frame `pl:navigate`), 8c85902 (Check in opens the
  portal in a new tab). UAT `~/frontend/admin-react/.env.uat` now has `ADMIN_V2_MODULES='analytics'` (was empty;
  backup `.env.uat.bak-v2landing-*`). PROD still empty = PROD admins land on v1 `/onboarding`.

## What it never changes

Student tables stay one current row per student, and ATS reads them as before. `institute.tier` is
not used or written by search (it holds unproven legacy values, so search uses its own evidence).
The one exception is **going back to a version**, see below.

## Moving parts

| Part | Where | Notes |
|---|---|---|
| `datanormalization-talent-worker` | form-data-normalization, `python main.py talent_worker` | Its own container. Recreate it with the other siblings. Claims `talent.event_queue` |
| Search API | `POST /api/talent/search` | Needs `X-API-Key`; it returns student data |
| Versions API | `GET /api/talent/students/{id}/versions`, `POST .../versions/{versionId}/restore` | `X-API-Key` |
| Gateway tasks | `pl/talent-classify`, `pl/talent-search` | Registered per environment |
| Who changed it | student-node `app/helpers/studentChangeActor.js` | Prisma middleware calling `talent.note_change` |
| Junk guard | institute-node `app/helpers/masterNameGuard.js` | `kind` = degree, stream or college |

## Flow

1. Triggers on student and master tables queue events. A trigger failure cannot fail the save.
2. The worker classifies values into groups, using rules, then decided spellings, then two AI checks
   that must agree. New spellings go to Default at once and are placed after the save. Limit
   `TALENT_AI_DAILY_SPELLING_LIMIT` (2,000 a day); over that they wait.
3. `talent.student_profile` holds one search row per student.
4. A search makes one AI call to read the sentence into JSON (about $0.0016). Everything else is
   bound SQL composed from `talent.attribute_def`. The AI never writes SQL or sees student data.
   States are match, unknown and no. One person on several rows is listed once (`person_key`).
5. The admin v2 Talent search header shows the real pool (since 2026-12-26; before it was a fixed mock
   1,84,326 and a browser "now"): FDN `GET /api/talent/stats` (X-API-Key, X-Viewer-Id) → admin-node
   `GET /meta-dashboard/talent-stats` (admin JWT only) → BFF `GET /api/analytics/talent-stats`. Count = people
   search can return (one per person, deleted out, **test students only for testers**, so a tester admin sees
   more: UAT 48,092 vs 20,362). "Updated" = newest `student_profile.updated_at`. Cached 60 s per viewer per FDN worker.
   Live DEV + UAT 12-26 (FDN DEV a131e15 / UAT c15b0cc, admin-node 4a78c69 / 87fc303, admin-react-v2 76acd63 /
   0fd94e7); **PROD pending**.

6. **Follow-ups (DEV 2026-12-26, UAT 2026-12-28; PROD pending).** With filters on screen, the page sends
   `{query, current: [filters on screen]}`. The AI gets both and answers with the **complete new list**: untouched
   filters stay, "X instead" / a new value replaces, "remove the ... filter" drops, a contradiction replaces ("only
   freshers" replaces experience ≥ 1), a full new question replaces everything. The page shows that list as
   returned (no merging in the browser). Nothing understood → current filters stay and the band says
   "Not searchable yet: ...". "Remove all filters" goes back to the start. `current` is validated in the BFF and
   admin-node (max 20) and again in FDN. The reply cache key includes the current filters; they are logged in
   `talent.query_log.timings.follow_up_on`. Before this, the AI read a follow-up alone and the browser merged by
   attribute + operator, so filters could never be removed and "only freshers" gave 1–0 years = nobody.
7. **Job titles (DEV + UAT 2026-12-28; PROD pending).** `role` is a broad family (Software Engineering, IT
   Infrastructure...). A specific title goes to the **`job_title`** filter: the AI writes up to 10 phrases (the title's own
   words plus other names for the same job: devops → "devops", "dev ops", "site reliability", "sre") and they are matched
   against the titles candidates typed (`student_profile.role_keys`), from the start of a word; phrases of 3 letters or
   fewer must be a whole word. No per-title mapping to maintain; any title works, and one nobody has gives 0 results with
   the filter shown. A must-have title and family are never both applied (`one_job`): the newer one stands. Scan ~40 ms
   on PROD's 119k profiles. Needs the `job_title` row in `talent.attribute_def` (DB script
   `Talent Search/20261228T054933Z__talent_job_title_filter.sql`), applied **after** the FDN deploy.
8. **Freshers (DEV + UAT 2026-12-28; PROD pending).** "Fresher" = under 1 year, **or** no experience recorded and no job
   listed. A listed job without dates is not a fresher (PROD ~4,000 people, mostly real job titles). PROD before: only
   305 people with exactly 0; now ~106,700 profiles. "More than 3" is `gt`, "at least 3" is `gte`.
   Commits (DEV / UAT): follow-ups FDN 7fa71f3 / 493f1be, admin-node a0d4898 / c268e62, admin-react-v2 7365eaf / ce11802;
   titles + freshers FDN ddcf026, 696b8b3 / a4de2b3, df6d243.

## Jobs, roles and skills

`talent.student_profile.jobs` keeps every job from `student.resume.work_experience` with the title and
company as typed, whether or not the company is one we know. A job is current when
`isCurrentlyWorking` says so; with no flag, a blank, "present" or future end date counts as current.
`current_role` and `previous_role` are searchable on their own; `role` matches either.

Skills come from `current_course.skills`, each job's `skill_set`, `students.skill_ids` and each job's
free-text `skills` (comma-separated). All are searchable by name. Only picked skills go to AI for an
industry hint; free-text phrases (tens of thousands) do not, to keep cost flat.

Industry evidence: worked 1.0, internship 0.7, skill 0.5, role 0.5 (only roles tied to one kind of
employer, `ROLE_INDUSTRIES` in `talent_facts.py`), department 0.3; at least 0.5 to join an industry.
One skill alone is enough today, which may be generous.

## Applied and Assessment filters (live on DEV since 2026-12-28; code on the UAT branches but not deployed there; PROD pending)

"Who applied to Meesho for sales roles in the last 3 days" and "scored above 70 in Communication for Meesho" are
**relation** filters: one application, or one assessment attempt, on which every part must hold together.

- `applied`: company, role, city, dates. Read live from `corporate.job_role_student_map` (`is_applied = 1`), date
  `applied_date` or else `created_at`. City is the job's; a job that lists none uses its company's city. Role is matched
  on words of the job title, with synonyms from the AI.
- `assessment`: type, marks (0 to 100), company, dates. Submitted attempts, linked by email. Marks use the same SQL as the
  corporate screens (`services/assessment_score_sql.py` is a copy of corporate-node `assessmentScoreSql.js`: change both)
  and count only once released. With several attempts, the best one that fits is shown. Behaviour has levels, so no marks.
- Company names: exact name or brand, then whole words, then spelling, word by word. 83% alike or more, and only one such
  company, is used. 65% to 83%, or a tie, gives 0 results with "Did you mean Netflix?" buttons (`unknown_companies` in the
  response). Below that the page says the company is not on PluginLive. Vector search was tested for this and is worse:
  it put "amazon" nearer to Netflix than "netflx". The company list is never sent to the AI. Companies typed by
  colleges (`institute_company_master`) are not searched by name.
- A plain "aptitude/communication above X" still uses the profile score, as before.
- Code: FDN `services/talent_relations.py`; a new relation is one function, its fields, one `talent.attribute_def` row
  (`data_type = 'relation'`) and prompt lines. Marks are worked out per search (about 0.6 s over all UAT attempts).
- **"Did you mean" for job names** (`services/talent_roles.py`, rule set by Kushal 2026-12-30, live on DEV and UAT): only when a
  job name could be the applied **or** the experience filter ("sales executive in Pune"). Words like "applied" / "applicants"
  or "worked" / "ex" / "2 years" settle it without a question. Options are "Applied for this role" / "Worked as this before",
  never a list of roles or companies. A short form alone ("GET") is asked before searching. A role nobody applied for still
  gets close role names.
- Release order: FDN, DB script `*__talent_relation_filters.sql`, admin-node, admin-react-v2.

## Candidate details, sorting and drawer actions (live on DEV and UAT since 2026-12-30; PROD pending)

In form-data-normalization, student-node, admin-node and admin-react-v2, merged to Development 2026-12-30.

- **Details on every result** (`services/talent_details.py`, one query per table for a page): email, phone, gender, age,
  registered date, own city, skills, certifications, education by level, assessment count and average per type, overall
  average, applications with rounds, last 20 activities. `null` = not on record, never 0; `[]` = none. If the read fails the
  fields are left out and the search still answers.
- **Average score** = mean of every released score of submitted, non-practice attempts. The table and the sort use the same one.
- **Rounds** come from `corporate.stage_dispatches` when the service may read it, else from `stage_history` (names only, no
  dates or scores). Below / cleared needs the round's `passBar`.
- **Sort**: `sort` = match | marks | experience | avg_score, `direction` = asc | desc. It orders the whole result; blanks last.
- **Resume**: admin-node `GET /meta-dashboard/talent-students/:id/resume` sends the file, never its link, and opens only known
  file stores. Files in the app's own bucket (`OCI_BUCKET_NAME`) need the
  storage key (off on new DEV); files in our other buckets, such as `pl-uat-public-docs`, open through their public address only.
- **Notes**: `admin.candidate_notes`, PluginLive admins only. Needs the DB-Scripts file
  `Talent Search/20261230T062630Z__candidate_notes_and_round_grants.sql`
  (DEV and UAT done 2026-12-30; PROD pending); without it: "Notes are not set up on this server yet".
- **Edit**: admin-node passes the admin's own token to student-node `GET / PATCH /students/:id/admin-profile`. Name, phone,
  own city/state, education (year, marks, degree + department from the master list) and jobs. Only sent fields change. Email is
  not editable and the phone is the contact number, not the sign-in number. Every edit makes a version and an audit row.
- **Not included**: LMS activity (enrolments do not link to students on DEV); the files button in the search bar (parked).

## College tiers

India has no official tiers. Ours: the brand list (IIT, NIT, IIIT, IIM, AIIMS, IISc, IISER, BITS, NLU)
or a NIRF rank within the top 50 (top half of a short list; a band counts as its bottom) is Tier 1.
Any other NIRF rank, including Innovation and SDG lists, or NAAC A++/A+, is Tier 2. NAAC A or B++ is
Tier 3. NAAC below that or declared over 5 years ago is evidence only. Everything else is Unranked,
meaning unknown. NIRF participants never earn a tier.

Sources (`~/scripts/talent_search/accred`, backup on S3 under `nirf-naac-20261106`): NIRF 2025 from
Internet Archive copies, because nirfindia.org refuses automated fetches; NAAC from the official
workbook of 14-08-2025 plus committee results to 12 Dec 2025. `build_seed.py` rewrites the seed, then
run `talent_seed`, which also replaces `talent.institute_evidence` and re-tiers students in search.

Search matches on the name alone, so a name shared across states earns no tier. `institute.tier` is a
separate live column read by ATS filters, ordering and reports. On PROD it was set for 2,406 institutes
on 2026-11-06 with name plus state/city checks (`build_prod_tiers.py`, undo with `prod_tier_revert.sql`).
About 13,000 PROD institutes still hold an unproven tier 1. DEV and UAT `institute.tier` values were not changed.

**Colleges added by students or forms get no tier (DEV + UAT 2026-11-11, PROD pending).** When a student picks
"Others" or a form upload brings an unknown college, student-node calls institute-node
`POST /institutes/crud/studentcollege`. It used to default `tier` to 1, so every typed-in college looked like
Tier 1 in ATS. Now `institute.tier` is nullable (DB-Scripts `Talent Search/20261111T060101Z__institutes_tier_nullable.sql`)
and that endpoint leaves it NULL; only a caller with evidence sets one. ATS tier filters (`tier = ANY/IN`) skip
NULL rows, views pass NULL through, and corporate-node already reads NULL as no tier. Apply the SQL before
deploying institute-node (Development `d82a1c0`, UAT `97f63b8`), or new student colleges fail on NOT NULL.
Old student-created rows keep their tier 1; there is no `source` column to pick them out safely.

## Versions

Student tables update in place, so `talent.student_version` keeps a full snapshot per change. Writes
queue a `version` event 15 seconds ahead, so one save across tables is one version, and an unchanged
hash adds none. Going back: the live student tables are rewritten from the snapshot, versions off the
path to it turn inactive (never deleted), and the next update branches from it. Login email and phone
are not restored. Going back writes `student.*` from form-data-normalization, a deliberate exception
that skips student-node side effects; move it to a student-node endpoint before offering it outside
the test screens. Deleting a student deletes their history. About 2 KB per version, no retention limit.

**Skills are versioned (since 2026-12-15, DEV + UAT; PROD pending).** Snapshots store `student.skill_ids` (always a
list, so going back restores it, including back to none); the students trigger also watches `skill_ids`
(DB-Scripts `Talent Search/20261215T092352Z__talent_version_skill_ids.sql`, run **before** the code); an empty list is
left out of `snapshot_hash`, so students without skills got no blank version. The journey shows the change as field
`skills` with names, not ids. Versions taken before this have no `skill_ids` and leave skills untouched on restore.
CV skills added by the AI resume match arrive via student-node `/students/:studentId/skills/detected` and show as
System with that route. form-data-normalization DEV 0206d1a + 6ae296c, UAT 29dfa25 + 84a5990. `auto_deploy.sh`
rebuilds only the API container: recreate `datanormalization-talent-worker`, `-worker`, `-export-worker` and `-cron`
on the new image (same env from `docker inspect`; DEV also mounts student-node `auth_creds.json`).

`changed_by` shows the person, "Form upload", or nothing. Raw SQL writes (admin-node
`linkStudentCampus`, `assignmentDb`), background jobs and bulk writes that do not name the student
are not attributed.

## Deploying

Run DB scripts first, in timestamp order (folder `Talent Search` in DB-Scripts): student-node calls
`talent.note_change`. Deploy institute-node before student-node is not required, but the database is.
Then: `talent_seed` **before** starting the worker (otherwise its first events fail and retry), start
`talent_worker`, then `talent_versions_fill` and `talent_fill`. AI decisions travel in the seed files
(`talent_export` adds new ones), so a new environment does not pay for them again.

## Gotchas

- admin v2 BFF calls to admin-node retry once on `EAI_AGAIN` / `ENOTFOUND` / `ECONNREFUSED`
  (`src/lib/api/retryOnNoConnection.ts`): on PROD 12-26 a pod just scaled up by KEDA failed one search with
  `getaddrinfo EAI_AGAIN admin-node.pl-api.svc.cluster.local`. Not retried: resets/timeouts (a write may have run).

- `snapshot.debian.org` outages fail student-node builds in the apt layer. If only app files changed,
  build a small image `FROM student-node:api` with those files.
- DEV CI updates the student-node checkout but may not rebuild the container: check its uptime.
- `auto_deploy.sh` must run from the home folder (`./deploy.sh` is relative).
