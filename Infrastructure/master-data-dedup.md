# Master data: de-duplication and duplicate prevention

Masters: skills (`student.skills`), departments (`institute.streams`), degrees, specialisations (`institute.specialisation_master`), domains, industries, designations, functions (`corporate.*`), cities (`admin.mongo_db_cities`).

## The key

Two names are the same master when their **key** matches: lower case, everything but letters and digits removed ("B.E." = "BE", "Computer  Science" = "computer science"). Skills also keep `+` and `#`, so C, C++ and C# stay apart. Cities add the state. Different words stay different ("Civil" ≠ "Civil Engineering", "&" ≠ "and").

## Clean-up (DEV + UAT 2026-11-27, PROD 2026-12-09)

`~/scripts/master_dedup` (UAT copies in `~/master_dedup` on the UAT box):

- `master_dedup.py plan <dir>` (read-only) finds duplicate groups and every column that holds their ids, including JSON, arrays and `role_application_*` snapshots. The survivor is the row with the most references, then the oldest. `apply <dir>` backs up every changed row into `master_dedup_bk.<run>_*`, re-points references, deactivates the duplicates (never deletes), names the survivor in its best spelling and records `admin.master_merge_map` (loser → survivor). It runs one transaction per master and verifies that no reference to a loser is left.
- `cascade.py plan|apply <dir>` merges streams + degrees together with the degree–stream links and campus courses that become identical. It runs in one transaction. Kept links get their final pair in one update. Courses keep the row already on the kept link and are reactivated if a merged copy was active.
- `repoint_snapshots.py [--apply]` re-points `role_application_*` snapshot values from merged ids to survivors (the 11-27 run skipped them; fixed 2026-12-01: UAT 530 rows, DEV 185). The snapshots are what role lists and filters read when `APPLIED_SNAPSHOT_READS=true`. `master_dedup.py` now includes these tables.
- Gotchas: run the scans in a dedicated container, because the UAT worker was restarted mid-scan; on UAT this took about 13 min per master. `candidate_ingestion_schema.export_jobs` times out and is treated as history.

## Prevention (DEV + UAT 2026-12-01, PROD 2026-12-09)

- **Code:** every create path reuses the active row with the same key instead of inserting. Lookups prefer the active row, so a merged-away row is never chosen while its survivor exists.
  - institute-node `helpers/masterKey.js` (`findByNameKey`): `Degree/Stream/SpecialisationMaster/domain.create`, `Specialisation.create`, `getSingleDegreeByName`, `getSingleStreamByName`, `getSingleSpecialisationByName`. `getSingleStreamByName` never matched before (the value was quoted into a literal), so create-full minted a new stream per upload.
  - student-node `helpers/skillKey.js` (`findOrCreateSkill`): `SkillMaster.getOrCreateSkill`, `SkillMaster.create` (admin), `Student.updateRoleSkill`, education skills on profile save.
  - corporate-node `helpers/masterKey.js` (`findIdByKey`): role skills (`JobRoleSkills.createSkill`, `CorporateSavedAssetsV2.replaceRoleSkills`), industry, designation and function creates.
- **DB safety net:** unique partial indexes `*_active_name_key_uq` on the key for active rows (DB-Scripts "Master Data Dedup"). A racing insert fails; `findOrCreateSkill` re-reads.
- Commits: institute-node DEV `48e7041` / UAT `561fa3d`; student-node DEV `7bf6d4cc`, `4d295d7b` / UAT `e62f215a`; corporate-node DEV `92b7ac0b` / UAT `6ca2be73`.

## PROD: applied 2026-12-09 18:51-18:55 UTC

819 masters merged (skills 570, streams 129, designations 54, functions 44, specialisations 12, industries 8, cities 2) plus 92 degree-stream links and 465 courses; 8 unique
indexes valid. Checked: 30,547 changed values equal old value with ids mapped, no reference to a merged id left, role eligibility unchanged. Run ids 20261209T185131Z, 20261209T185312Z; changed rows in
`master_dedup_bk`; full OCI backup `pre-dedup-talent-20261209` (30 days). Plan and corrected list: `~/pd-dedup-20261209`.
- **Loose key:** R / R², C / C--, PLC / PL/C, occam / occam-π share a key but are different skills. On PROD they were kept apart by renaming (R-squared, C-minus-minus,
  PL/C (Cornell PL/I), occam-pi). UAT and DEV merged them on 11-27.
- **`update_job_roles_trigger`** exists on PROD only and rebuilds a role's eligibility on every update: it is disabled inside each merge transaction (`apply_fast.py`).
- **Tool rewritten** (`~/scripts/master_dedup/master_dedup.py`, old copy `.bak-20261209`): one pass per column and every merged id checked. In rehearsal the old one held locks
  for 16 min, then rolled back because a row changed after the plan. `plan_fast.py` scans once; `verify_rows.py` and `check.py` verify. Rehearse on a restored copy first.
- `search_engine.mv_skills` is not on the twice-daily refresh: run `search_engine.refresh_one('mv_skills')` after a merge.

## PROD order

1. Read-only plan (heavy, about 544 tables / 14 GB; run at night).
2. Review.
3. Create `admin.master_merge_map` (DB-Scripts).
4. DB backup.
5. `apply`, then `cascade.py`.
6. Verify.
7. Create the unique indexes (they fail if any duplicate is left).
8. Deploy the three services.

## State master (since 2026-12-11, DEV + UAT; PROD pending)

Two copies must stay equal, same ids: `user_management.states` (all state dropdowns, role locations) and
`admin.mongo_db_states` (form normalization, student profile). Both hold India's 28 states + 8 UTs as active rows:

- Pondicherry renamed Puducherry (same id). The city row stays "Pondicherry", alias "Puducherry".
- Dadra and Nagar Haveli + Daman and Diu merged into the Dadra id; the old Daman and Diu row is inactive.
- Ladakh added (`6939f0c0e0338a14ae73ac01`); Leh and Kargil moved to it.
- Kenmore, Narora, Natwar, Paschim Medinipur and Vaishali (not states) are inactive.

Script: DB-Scripts `Master Data Dedup/20261211T044911Z__state_master_current_uts.sql`. It also updates saved student,
application, campus, university and role rows, is idempotent, and refuses to commit unless both masters match with 36
active rows. Changed values are kept in `admin.state_master_backup`; the rollback is at the end of the file (tested on DEV).
UAT took 9 s. Not covered: misspelt states in saved records ("Tamilnadu", "Orissa"), and the typed lists in v1
corporate Mandates and the admin maps.

## Unused junk master rows deleted (2026-12-18, DEV + UAT + PROD)
Rows that are junk by name (the `masterNameGuard` rules: marks, years, NIL/NA/None, replies, wrong kind, plus demo/test
college names) **and** used by nothing were hard-deleted. "Used" = the id appears in any of 90 reference columns
(students, role-application snapshots, role eligibility JSON, courses, links, events, rules, assessments, users, form ingest).
Every delete re-checks students, snapshots, roles and users in the same transaction; all FKs are RESTRICT.

| Env | Degrees | Departments | Specialisations | Skills | Campuses | Parent institutes |
|---|---|---|---|---|---|---|
| DEV | 10 | 6 | 3 | 1 | 12 | 12 |
| UAT | 36 | 9 | 2 | 3 | 14 | 14 |
| PROD | 215 | 13 | 20 | 9 | 30 | 26 (3 kept: subscriptions / matcher log) |

- Kit: `~/scripts/master_junk_20261218` on the DEV box (`export.sh <env>` → `analyze.py <env>` → `build_apply.py <env>`;
  per env `backup.json`, `apply.sql`, `undo.sql`). Writes via `whatsapp-engineer/scripts/cs-query.sh` (role `pl_cs_rw`,
  cannot read `candidate_ingestion_schema`, cannot create temp tables).
- **Undo:** `cs-query.sh <env> -f <env>/undo.sql`; tested on DEV (restore 44 → re-delete 44). It needs
  `SET LOCAL search_path TO institute, …` because the campus insert trigger `institute.update_id_func()` uses an unqualified table name.
- Dropdowns read the search-service copies (`search_engine.mv_*`), which refresh nightly at 00:30 IST (`nightly-search-refresh`);
  the deletes show there after that run.
- Junk that is still **in use** (PROD: degrees 406, departments 74, campuses 131 junk + 38 demo, skills 16) was not touched;
  it needs re-pointing first.
