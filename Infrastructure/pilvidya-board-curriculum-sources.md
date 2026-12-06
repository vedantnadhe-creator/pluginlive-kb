# PilVidya (aividya) — Board curriculum: official sources

The 2026–27 shared state-board catalogue was published on Aividya UAT on 2 December 2026. The national-board source register is `supabase/seed/official_curriculum_2026_27_sources.json`. Its generator is `official_curriculum_2026_27_topics.py`.

## Where a student's subjects and topics come from

- State-board students at participating schools receive the syllabus for the state on their school record, their class and academic year. New schools inherit the same books as soon as their board and state are set. A verified book published by the school takes precedence for its subject.
- Shared state chapters have a stable topic ID, a state code, a source version, a textbook and a chapter number. The state resolver excludes generic state rows and chapters from other boards or years. An uncovered class opens with a message in My Curriculum.
- CBSE and other national boards use their board-wide defaults and school-published books. My Curriculum can supplement subjects that have no verified book with their existing NEP defaults.

## State-board coverage on UAT

Since 6 December 2026 (`2c0bfae4`), the shared catalogue holds 888 approved textbooks and 10,363 chapter headings across 17 state boards. It is built by `supabase/seed/state_regular.py` from the states' public DIKSHA catalogues, plus hand-transcribed board books for Tamil Nadu, Telangana, Kerala, Gujarat and Maharashtra. All earlier books and topic IDs are kept.

Edition evidence, in order of preference:
1. A school-year label in the title (`2026-27` or `2025-26`).
2. A checked edition crosswalk.
3. DIKSHA's own edition-year field (`2026` → 2026-27, `2025` → 2025-26). About 500 of the added books rely on this.

For each state, class, subject, medium and part, only the newest school year is kept. Books whose whole table of contents is one placeholder unit are skipped. `sort_order` is `(part × 10 + volume) × 100 + chapter`, so `sort_order / 1000` is the part (semester or term). Google Books is no longer used.

| Board | Books | Chapters | School years | Mediums |
| --- | ---: | ---: | --- | --- |
| Andhra Pradesh | 283 | 1,928 | 2026-27, 2025-26 | English, Hindi, Kannada, Oriya, Sanskrit, Tamil, Telugu, Urdu |
| Karnataka | 109 | 2,120 | 2026-27, 2025-26 | English, Hindi, Kannada, Marathi, Tamil, Telugu, Urdu |
| Tamil Nadu | 104 | 926 | 2026-27 | English, Tamil |
| Madhya Pradesh | 67 | 943 | 2026-27, 2025-26 | English, Hindi, Marathi, Urdu |
| Assam | 65 | 740 | 2026-27, 2025-26 | Assamese, Bengali, Bodo, English, Hindi |
| Punjab | 37 | 509 | 2026-27, 2025-26 | English, Hindi, Punjabi |
| Telangana | 36 | 557 | 2026-27, 2025-26 | English, Telugu, Urdu |
| Chhattisgarh | 30 | 783 | 2025-26 | Hindi |
| Haryana | 28 | 345 | 2025-26 | English, Hindi, Sanskrit, Urdu |
| Delhi | 23 | 303 | 2026-27, 2025-26 | English, Hindi |
| Maharashtra | 20 | 242 | 2026-27 | English |
| Tripura | 19 | 216 | 2026-27 | Bengali |
| Kerala | 17 | 147 | 2026-27 | English |
| Gujarat | 14 | 179 | 2026-27 | English |
| Jammu & Kashmir | 12 | 171 | 2026-27 | Dogri, English, Hindi, Kashmiri, Sanskrit, Urdu |
| Rajasthan | 8 | 170 | 2025-26 | Hindi |
| Himachal Pradesh | 5 | 84 | 2025-26 | English, Hindi |

Not covered:
- UP, West Bengal, Odisha, Bihar, Jharkhand, Uttarakhand, Goa, Manipur and Sikkim have no 2025+ DIKSHA editions. They are not mapped, and their schools keep the previous behaviour.
- DIKSHA has only old editions of Maharashtra Marathi, Gujarat Gujarati and Kerala Malayalam books.

**How the reader chooses** (`regular_curriculum_topics`, migration `20261206090000_curriculum_medium_year_fallback.sql`):
- **Medium.** The preferred medium comes from the student's `teaching_medium`, else their section's `classes.teaching_medium`, else the single medium shared by all current sections of that class (staff screens). Edge functions pass `p_student` for session-token students. Each subject uses that medium when a book exists, otherwise English, then the state language. An explicit `p_medium` (Curriculum Setup) is a hard filter. `regular_medium_key()` treats Odia/Oriya, Bangla/Bengali and "X medium" as the same.
- **Year.** Per subject, medium and part, the newest edition up to the current school year wins, so a new school year without books falls back instead of going blank.
- **Publishing.** `publish_regular_state_books` takes a per-book `academic_year` and any set of states. 2026-27 topic IDs are unchanged.

Coverage is specific to a class, subject and medium. Principals set each section's medium in School Admin → School setup → Classes, and can give selected students their own medium in the Students dialog. A principal can add a missing authorised edition through School Operations → Curriculum Setup. The platform administrator can inspect each source in Curriculum Governance → Regular Curriculum. [UAT Curriculum Governance](https://pilvidya.uat.pluginlive.com/admin#curriculum-governance)

## CBSE Classes 3-12, 2026-27 (official)

- Source file `supabase/seed/cbse_2026_27_sources.json` holds 86 books and 763 chapters, each with its official link:
  - NCERT textbooks (`https://ncert.nic.in/textbook.php?<code>`, contents pages marked "Reprint 2026-27"): Maths, Science, Social Science and English for Classes 6-10, and for Classes 11-12 English (Hornbill, Snapshots, Flamingo, Vistas), Maths, Physics, Chemistry, Biology, Accountancy, Business Studies, Economics, Geography, History, Political Science, Sociology, Psychology, Computer Science and Informatics Practices. This includes the new Class 6-8 books (Ganita Prakash, Curiosity, Exploring Society, Poorvi) and the new Class 9 books (Ganita Manjari, Exploration, Kaveri, Understanding Society).
  - CBSE Computational Thinking & AI student handbooks for Classes 3-8 (`cbseacademic.nic.in/web_material/CurriculumMain27/CTAI_Pri<n>SH_2026-27.pdf`).
- Generator `supabase/seed/cbse_2026_27_topics.py` (with `--check`) produces the migrations `20261203010000_cbse_2026_27_official_topics.sql` (Classes 3-10) and `20261203020000_cbse_2026_27_official_topics_11_12.sql` (the full regenerated set, with Classes 11-12 added). The migration is data only and idempotent:
  - each book is upserted into `curriculum_sources` as `source_key = cbse-2026-27-<code>`;
  - rows whose topic equals a chapter are kept, with textbook, chapter, `academic_year 2026-27`, `nep_stage` and `textbook_verified` set;
  - all other global CBSE rows of a covered class and subject are retired (`board = 'cbse-retired'`, `is_global = false`). They are never deleted, because 18 tables point at topics (progress, Robo sessions and assignments, portions, sims);
  - missing chapters are inserted.
- UAT runs: first run (Classes 3-10) kept 10, retired 265 and inserted 376. Second run (Classes 11-12) retired 118 more. Total: 763 official rows, 383 retired. Backups are in `~/pilvidya-checks/curriculum-source/backups/` (`cbse_topics_pre_*.csv`, `cbse_topics_pre1112_*.csv`).
- Rollback: `UPDATE curriculum_topics SET board='cbse', is_global=true WHERE board='cbse-retired'`, then delete the inserted 2026-27 rows.
- Before this fix, Class 11 Maths held the Class 9 list and Class 12 Physics, Chemistry and Biology repeated Class 11 chapters. Global CBSE (and ICSE/State) Classes 6-10 Maths, Science and Social held the old NCERT **Class 9** syllabus copied into every class. English was 6 placeholders, and CT & AI had no topics while the card said "Computer Science".

## Added 2026-11-17 (round 3): 132 books, 1235 chapters

- **Hindi, Classes 1-12** (NCERT): Sarangi 1-2, Veena 3-5, Malhar 6-8, Ganga 9, Kshitij 2 and Kritika 2 (Hindi Course A) for 10, Aroh and Vitan (Hindi Core) for 11-12.
- **Sanskrit, Classes 6-12** (NCERT): Deepakam 6-8, Sharada 9, Shemushi 10, Bhaswati (Core) 11-12.
- Devanagari topics are stored in Unicode with `medium` Hindi or Sanskrit.
  - pdftotext garbles these books, so they are read with PyMuPDF (`curriculum-source/fetch_contents_u.py`).
  - The older books (Kshitij, Aroh, Vitan, Shemushi, Bhaswati) use the legacy Kruti Dev font, so their titles were decoded by hand.
  - The Malhar 7 title list was checked against a rendered image of its contents page.
- **CBSE 11-12 AI**: subject `ai`, from the CBSE skill curriculum 843 Part B (`skilleducation.cbseit.in/web_material/curriculums/2026-2027/srsec/843-AI-XI.pdf` and `-XII.pdf`). NCERT has no AI book.
- **CBSE PE**: Class 11 from the NCERT book Health and Physical Education (`kehp1`). Class 12 from the CBSE Physical Education curriculum units (NCERT has no Class 12 book).
- **CBSE Fine Art 11-12**: subject `art_education`, NCERT An Introduction to Indian Art, Parts I and II.
- **CBSE Philosophy** is retired and dropped from the CBSE subject list: CBSE and NCERT have no Philosophy course.
- **ICSE 9-10**: from CISCE "Regulations and Syllabuses ICSE 2027" (`cisce.org/wp-content/uploads/2025/03/*.pdf`), the latest published; there is no 2028 page yet, so its Class IX section is used for Class 9.
  - Subjects: Maths, Physics, Chemistry, Biology, History & Civics (subject `history`, topics prefixed Civics: or History:), Geography, Economics, Computer Applications (subject `computer`), and English (Appendix I prescribed texts: Julius Caesar, Treasure Chest).
  - The ICSE 9-10 subject list now shows the separate sciences and humanities, not combined Science and Social.
  - cisce.org is behind Cloudflare: use a real browser (`curriculum-source/probe/cisce*.cjs`); its PDFs download with curl.
- The November release retired copied CBSE Class 9 rows from ICSE 6–8 and State 6–10. The state catalogue above supersedes the November coverage.
- **Tamil Nadu State board books**: official source TN SCERT `https://scert.tnschools.gov.in/textbook` (EMIS e-learn list API, captured in `curriculum-source/tn/std*.json` for English-medium Classes 6-10).
  - The download sits behind a human arithmetic check, so it is not automated.
  - For additional Tamil Nadu titles, the school can upload an authorised book through Curriculum Setup.
  - The site also has Tamil books for CBSE schools (for example `1st_Std_Tamil_CBSE.pdf`). That is the right source for the Tamil language subject, whose school rows are still generic placeholders.
- UAT: retired rows: cbse 408, icse 271, state 275. Backup: `curriculum-source/backups/global_topics_pre_lang_icse_*.csv`. Checks with `robo-ui-senior.cjs` all pass: CBSE 6 Hindi, Sanskrit and Maths; CBSE 12 AI, Hindi and PE; ICSE 10 Physics, Maths, History and English.

## Subjects

- `ctai` "Computational Thinking & AI" replaces `computer` and `ai` for **CBSE Classes 3-8** (`subjectMatrix.ts`). ICSE, State and IB are unchanged.
- `LANGUAGE_SUBJECT_IDS` (`constants.ts`) lists the language subjects. Robo Teacher's subject picker has a **Subjects** group and a **Languages** group (English, Tamil, Hindi…), and English is labelled "English" there.

## Fetching sources

- `ncert.nic.in` serves an incomplete TLS chain, so use `curl -k` and check the content. `cbseacademic.nic.in` works normally.
- Kit: `~/pilvidya-checks/curriculum-source/` (`fetch_contents.sh <codes>` keeps only the contents text, `contents/*.txt`). The NCERT book codes come from the JS on `textbook.php`.
- Hindi and Sanskrit: use `fetch_contents_u.py` (PyMuPDF); decode Kruti Dev books by hand and check them against a rendered page image.

## Checks

- Vitest: `cbseOfficialTopics.test.ts` (official links only, coverage, Class 6 is not the Class 9 list, no duplicates) and `subjectMatrix.boards.test.ts` (CBSE 3-8 has `ctai`).
- UAT: `~/pilvidya-checks/curriculum-source/robo-ui.cjs` (student 9820065335, CBSE Class 6). It checks groups, topics per subject and My Curriculum counts: 16/16 on `8e5f4172`. `robo-ui-senior.cjs <mobile> "Subject=first chapter"…` checks Classes 11-12: 9820000011 (Class 11) and 9820000012 (Class 12) both 4/4.

## Open

- Some state-board classes, subjects and media still need verified editions. The table above records current coverage. ICSE 6–8 continues to use books supplied by schools.
- About 15 open Robo assignments and 15 portion entries point at retired topics, so teachers need to reassign them.

Related: [School curriculum agent](pilvidya-school-curriculum-agent.md), [Robo Teacher](pilvidya-robo-teacher.md).

## ICSE labels and Tamil Nadu download list (`ddb480ec`)

- ICSE topics carry `textbook_name` "ICSE 2027 Syllabus: <subject>, Class IX|X (CISCE)". The product decision is to use the ICSE 2027 syllabus for Class 9 too, until CISCE publishes 2028.
- ICSE shows the `computer` subject as **Computer Applications**: `boardSubjectName()` in `constants.ts` changes the label only. Ids, targets and queries are unchanged.
- Tamil Nadu: the official book lists (TN SCERT / EMIS, `scert.tnschools.gov.in/textbook`) are saved in `~/pilvidya-checks/curriculum-source/tn/std*.json` (English medium) and `std*_tm.json` (Tamil medium). Each download needs a human arithmetic check, so we don't automate it.
  - **State board Classes 6-10, English medium:** 6th and 7th Std Mathematics Term 1-3 and Science & Social Science Term 1-3; 8th Std English, Mathematics, Science and Social Science; 9th and 10th Std English, Mathematics, Science and Social Science.
  - **Tamil subject:** Tamil books for CBSE schools for Classes 1-7 (`<n>_Std_Tamil_CBSE.pdf`); for Classes 8-10 the Tamil books `8th Std Tamil.pdf`, `9th_Std_Tamil`, `10th_Tamil`.
  - The December shared catalogue scopes Tamil Nadu chapters to Tamil Nadu state-board schools. Earlier generic senior-class rows retain their IDs for historical records and are excluded from curriculum selection in the seven participating states.

## Topic dropdowns show each topic once (`50621000`)

- School rows store one row per sub-lesson under the same topic name: the state language rows (Tamil, Kannada) and school-textbook builds. Topic pickers therefore repeated names ("Literature - Prose" ×3).
- `uniqueTopics(rows, keepId?)` in `frontend/src/lib/curriculum.ts` keeps one row per subject + topic. It is used by Ask AI (`AICoach.tsx`), student Robo Teacher and teacher Robo Classes. Teacher pages that use `loadClassTopics` already group by topic.
- AI Topic Lessons (`/topic-lessons`, `TopicLessons.tsx`) now lists `curriculum_topics` for the student's board, class and school. It used a built-in pre-2024 NCERT list ("Knowing Our Numbers"); that list is now only a fallback for subjects with no rows.
- UAT check: `~/pilvidya-checks/curriculum-source/dropdown-dups.cjs <mobile>` checks every Ask AI subject for repeats and AI Topic Lessons Maths. 9/9 on `50621000`.

## Full UAT journey run and fixes (2026-11-18, `03426a37`)

- **Runner:** `~/pilvidya-checks/run-all-journeys.sh` runs 24 kits in sequence (student, parent, teacher, principal, admin, curriculum agent and journey, Robo, dropdowns, Robo visuals, DPDP guards, nav), one log per kit in `runlogs/all-<date>/`, and cleans up parent and teacher test writes. Nav needs `BASE=https://pilvidya.uat.pluginlive.com` and is run per role (`ROLES=…`), since one run takes about 5 minutes per role.
- **Fixed:**
  - Robo coach shows revisions and assignments only for live topics. Before, retired topics showed a disabled Revise or Start button.
  - Placeholder topic names use the subject's display name. Before, students saw names like "art_education Assessment Readiness".
  - Art Education (NCERT Bansuri for Classes 3-5, Kriti for 6-8) and Physical Education (Khel Yatra units for 6-8, Khel Praveen for 9, Health & PE for 10) now come from the official books: 1405 official topics in total. Migration `20261204020000`.
  - Parent/teacher chat reloads after sending. Before, the sender saw nothing when the realtime update did not arrive.
  - Robo topic images: the session is marked pending while an image is made, and the page asks again every 15 s for up to 2 minutes. Before, a ~3-minute Gemini response meant the student never saw the image.
