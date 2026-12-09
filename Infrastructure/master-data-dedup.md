# Master data: de-duplication and duplicate prevention

Masters: skills (`student.skills`), departments (`institute.streams`), degrees, specialisations (`institute.specialisation_master`), domains, industries, designations, functions (`corporate.*`), cities (`admin.mongo_db_cities`).

## The key

Two names are the same master when their **key** matches: lower case, everything but letters and digits removed ("B.E." = "BE", "Computer  Science" = "computer science"). Skills also keep `+` and `#`, so C, C++ and C# stay apart. Cities add the state. Different words stay different ("Civil" ≠ "Civil Engineering", "&" ≠ "and").

## Clean-up (DEV + UAT 2026-11-27, PROD pending)

`~/scripts/master_dedup` (UAT copies in `~/master_dedup` on the UAT box):

- `master_dedup.py plan <dir>` (read-only) finds duplicate groups and every column that holds their ids, including JSON, arrays and `role_application_*` snapshots. The survivor is the row with the most references, then the oldest. `apply <dir>` backs up every changed row into `master_dedup_bk.<run>_*`, re-points references, deactivates the duplicates (never deletes), names the survivor in its best spelling and records `admin.master_merge_map` (loser → survivor). It runs one transaction per master and verifies that no reference to a loser is left.
- `cascade.py plan|apply <dir>` merges streams + degrees together with the degree–stream links and campus courses that become identical. It runs in one transaction. Kept links get their final pair in one update. Courses keep the row already on the kept link and are reactivated if a merged copy was active.
- `repoint_snapshots.py [--apply]` re-points `role_application_*` snapshot values from merged ids to survivors (the 11-27 run skipped them; fixed 2026-12-01: UAT 530 rows, DEV 185). The snapshots are what role lists and filters read when `APPLIED_SNAPSHOT_READS=true`. `master_dedup.py` now includes these tables.
- Gotchas: run the scans in a dedicated container, because the UAT worker was restarted mid-scan; on UAT this took about 13 min per master. `candidate_ingestion_schema.export_jobs` times out and is treated as history.

## Prevention (DEV + UAT 2026-12-01, PROD pending)

- **Code:** every create path reuses the active row with the same key instead of inserting. Lookups prefer the active row, so a merged-away row is never chosen while its survivor exists.
  - institute-node `helpers/masterKey.js` (`findByNameKey`): `Degree/Stream/SpecialisationMaster/domain.create`, `Specialisation.create`, `getSingleDegreeByName`, `getSingleStreamByName`, `getSingleSpecialisationByName`. `getSingleStreamByName` never matched before (the value was quoted into a literal), so create-full minted a new stream per upload.
  - student-node `helpers/skillKey.js` (`findOrCreateSkill`): `SkillMaster.getOrCreateSkill`, `SkillMaster.create` (admin), `Student.updateRoleSkill`, education skills on profile save.
  - corporate-node `helpers/masterKey.js` (`findIdByKey`): role skills (`JobRoleSkills.createSkill`, `CorporateSavedAssetsV2.replaceRoleSkills`), industry, designation and function creates.
- **DB safety net:** unique partial indexes `*_active_name_key_uq` on the key for active rows (DB-Scripts "Master Data Dedup"). A racing insert fails; `findOrCreateSkill` re-reads.
- Commits: institute-node DEV `48e7041` / UAT `561fa3d`; student-node DEV `7bf6d4cc`, `4d295d7b` / UAT `e62f215a`; corporate-node DEV `92b7ac0b` / UAT `6ca2be73`.

## PROD plan (read-only, 2026-12-09, not applied)

`~/pd-dedup-20261209`: `fast.py` finds the tables holding ids in one pass, then runs the stock planner (about 25 min in all). 819 duplicates: skills 570, streams 129,
designations 54, functions 44, specialisations 12, industries 8, cities 2; cascade 92 degree-stream links and 465 campus courses.
- **The key is too loose for some skills:** R / R², C / C--, PLC / PL/C, occam / occam-π share a key but are different. Kept apart in `final/plan.json`; they need renaming
  (`final/00_skill_renames.sql`) before the unique index. UAT and DEV merged them on 11-27.
- **PROD-only trigger `update_job_roles_trigger`** (not on UAT) rebuilds `eligibility_criteria` / `domain_ids` on every update of a CORPORATE role and logs it. The merge touches 670 such
  roles; a read-only rebuild matches 653 exactly and changes only specialisations on 17. Disable it inside the merge transaction.

## PROD order

1. Read-only plan (heavy, about 544 tables / 14 GB; run at night).
2. Review.
3. Create `admin.master_merge_map` (DB-Scripts).
4. DB backup.
5. `apply`, then `cascade.py`.
6. Verify.
7. Create the unique indexes (they fail if any duplicate is left).
8. Deploy the three services.
