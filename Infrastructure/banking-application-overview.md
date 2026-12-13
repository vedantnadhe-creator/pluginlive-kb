---
type: reference
tags: [service, frontend, supabase, lovable, banking, overview]
---

# Banking Job Readiness — Application Overview

> **Start here.** This page explains what the app is and how it is built. It describes the code
> at Banking `main` **`91b5da46`** (2026-10-27; UAT runs `uat/banking-otp-fallback` `1118f2c5`), which UAT runs with the documented
> self-hosted compatibility overlays.
> The deploy log, every incident and the local-patch inventory are in
> `Infrastructure/banking-job-readiness.md`. The self-hosted Supabase stack on UAT is in
> `Infrastructure/banking-postgres-migration.md`.

## What it is

**Candidate Job Readiness Journey** (branded *BankReady*). It is a learning and assessment platform that
gets freshers ready for banking jobs: BFSI knowledge, aptitude, interviews and soft skills. A separate
"Tech" journey covers AI, LLMs and coding. Trainers and institutes deliver content and admins run the
platform. Most of the content is AI-generated and then approved by a person.

It is **separate from the main PluginLive stack**. It has no Node/Prisma services or
shared DB. It is a Lovable-generated SPA that talks straight to Supabase
(PostgREST + Auth + Storage + Edge Functions).

| | |
|---|---|
| Repo | `PluginLive-Technologies/bankingjobreadiness`, branch `main` (Lovable bot `gpt-engineer-app[bot]` commits most of it; ~2,200 commits since 2025-01; force-pushed once on 2026-09-28) |
| Frontend | Vite + React 18 + TypeScript + shadcn/ui + Tailwind, TanStack Query, react-router |
| Backend | Supabase: 310 SQL migrations, **99 application edge-function entry points** + `_shared/`, RLS, pgvector for RAG |
| UAT | `https://banking.uat.pluginlive.com/`, with a self-hosted Supabase stack at `/sb` (containers `banking-sb-{db,rest,auth,storage,functions,realtime,gateway}`, DB `banking_uat`, 226 public tables; files in OCI bucket `pl-uat-assessment` under `banking/` since 2026-11-11 — see banking-job-readiness.md "File storage") |
| PROD | Our VM `Pl-Prod-Banking` (`130.210.28.66`, https://lms.pluginlive.com, DB `banking_prod`, stack `/opt/banking-sb`). Released by cherry-pick from `release/prod-v1.1` (tags `v1.1.x`). LMS v2 PROD runs on the same VM |
| Old hosted copy (not PROD) | Lovable-hosted Supabase project `kbwjokmmzkgjwiqelrdc`. We have **no** service-role or DB access, and fixes made on UAT are not applied there |
| Deploy | On UAT: `~/auto_deploy.sh banking main` dispatches to `~/banking-sb/deploy.sh` for full releases; `~/auto_deploy.sh banking-functions` for reviewed functions-only releases. See the deploy doc |

## Roles and login

The roles live in `user_roles` (enum `app_role`): `candidate`, `student`, `trainer`, `admin`,
`taxonomy_editor`, `super_admin`, and also `institute`, `teacher` and `moderator`. UAT counts on 2026-10-08:
85 candidate, 73 student, 16 trainer, 13 admin, 10 taxonomy_editor, 1 super_admin.

| Route | Who | How |
|---|---|---|
| `/login/candidate` | candidates and students | mobile + OTP screen |
| `/lms/login` → `/lms/dashboard` | candidates and students (DEV + UAT from 2026-11-12) | same OTP, or **Continue with Google** for an account whose email matches (no new accounts); students land on the new LMS — see *Student LMS v2* and *Google sign-in for students* in `banking-job-readiness.md` |
| `/login/trainer` | trainers | mobile + OTP screen |
| `/login/admin` | admins | email/User ID (including ten-digit mobile) + password. The console is **only** at `/admin/dashboard` |

**How OTP login works on UAT (2026-10-16).** `candidate-otp-login` verifies the mobile/OTP server-side and returns a magic-link token for `auth.verifyOtp`; browser login no longer depends on a mobile-derived password. Mobile-backed GoTrue accounts commonly use `<10-digit-mobile>@bankready.app`, though linked accounts can use real emails. Temporary OTP is configured in SMS Gateway settings and remains enabled on UAT.

Internal OTP-account passwords are random and rotate on successful OTP sign-in, including older derived credentials. The UAT fix `03bfb448` keeps generated passwords below GoTrue's 72-byte limit and fails the login if rotation fails. It does not bulk-rotate users who have not signed in.

**Admin password recovery on UAT and PROD (2026-11-23):** registered email and legacy mobile/short-ID sign-in share the existing Auth account. Forgot Password selects the admin among duplicate trainer profiles and sends the recovery token to the registered mailbox even when Auth uses a mobile alias. Emails use the public `/sb/auth/v1/verify` gateway; password recovery is accessible before platform consent. Saving an admin password records `app_metadata.admin_password_set=true`, preserving it through later OTP sign-in, then returns to Admin Login. Both managed reset endpoints support Admin/Super Admin; ordinary mobile candidates/trainers retain OTP-only recovery. See [admin recovery behavior and release verification](banking-admin-password-recovery.md).

Route guards: `ProtectedRoute` (any signed-in user), `TrainerRoute`, `InstituteRoute` and `AdminRoute`
(`allowTaxonomyEditor` lets taxonomy editors into `/admin`). New sign-ups that need approval land on
`/waiting-for-approval`. Menus are also gated per plan by `menu_access_controls` (Admin → Plan Menu Access).

## Content model

```
domains (19) → module_groups (22) → admin_modules (70) → admin_module_topics (591) → lessons / quizzes / videos
```
- `modules.module_group_id` is the only parent. Triggers copy the group's domain and subject down to
  its modules (realign script: `scripts/release/realign-domain-group-module-hierarchy.sql`).
- **Module groups have a status.** A `draft` group is invisible to candidates even when it is mapped.
  Fixed in `4480728` (new groups publish by default and the mapping UI flags drafts).
- Content reaches users through `module_group_assignments`, with scope candidate, cohort or institute.
  Assessments are scoped by `assessment_institute_mapping`: a mapped assessment is visible only to
  that institute, and unmapped ones stay open.
- **Trainer-uploaded curricula** (`trainer_curricula` + `curriculum_*`): trainers upload a source package once,
  inspect/confirm it, then review a source-grounded, versioned learner derivative. The original source remains
  unchanged. Candidates receive only the active reviewed derivative through `student_has_curriculum`; a draft,
  archived derivative, proposed video, or uncited replacement source cannot leak into their course. The detailed
  authoring, evidence, video and learner rules are in [source-grounded trainer curricula](banking-source-grounded-curricula.md).
  Module documents live in the private `module-resources` bucket, and `extract-resource` turns them into
  `module_resource_chunks`.
  Admins see every curriculum (trainer- and admin-built) in **Admin console → Curriculum Setup → Trainer Curricula**
  (`/admin?tab=admin-journey-curriculum-builder`, per-admin tab permission `admin-journey-curriculum-builder`; UAT
  `f8386922d`, PROD `v1.1.102` 2026-12-07). It reuses `TrainerCurriculumBuilder` with `ownerRole="admin"`; RLS already lets
  the `admin` role read all rows (`curriculum_audience_read`). Trainer-built cards show "By trainer <owner_name>". Before
  this, admins had no screen listing `trainer_curricula`. Check: `~/banking-checks/trainer-curriculum-admin/live.cjs`.
- Topic videos: `ai-video-suggest` / `youtube-search` link YouTube videos. The YouTube key is read from
  Admin → LLM Settings (`llm_provider_configs`, provider `youtube`) via `_shared/youtube-key.ts`, env
  `YOUTUBE_API_KEY` only as fallback. The project allows **99 `search.list` calls/day**; one fetch uses at most
  8 (stops at the first region tier with results) and reports "YouTube daily search limit reached" when spent.
  `suggested_videos` holds *search queries*, not URLs.
  **How a topic's video is chosen (maker-checker, since 2026-10-28):** (1) **maker** (LLM Settings feature
  `ai-video-suggest`, UAT row → OpenAI `gpt-5`) writes 3 search queries; (2) YouTube search across the locale
  tiers + deterministic gates (public, embeddable, lesson length, relevance ≥ 35, topic evidence); (3) only when
  the gates reject everything, the maker may pick a *near-miss* from a pool limited to primary-language results,
  score ≥ 15 and no "metadata does not match the topic" flag (`ai-video-suggest/video-pick-policy.ts`);
  (4) **checker** (feature `ai-video-checker`, UAT row → Gemini `gemini-2.5-pro`) judges every shortlisted video
  (best + bulk alternatives) for core-concept fit, the module's learner (gets the module description), the
  module's language, and educational content. **Language gates (since 2026-10-28 eve):** before any AI step a
  candidate whose YouTube `defaultAudioLanguage` differs from the first search tier's language (en on UAT) is
  rejected (`zxx`/`und`/`mul` = unknown, not a mismatch); then **Gemini watches the whole video** (`ai-video-suggest/video-listen.ts`,
  LLM Settings feature `ai-video-listen`, UAT row → provider `litellm`, model `pl/banking-video-check`) straight from
  its YouTube URL — nothing is downloaded, ~100 tokens per second of video, 7–75 s each, 3 at a time, stopping at the
  first batch with a pass — and scores it against the topic content. Published only when `video_type` = lesson,
  `topic_match_percent` ≥ 50 and speech is English (≥ 70%); a video it could not watch is never published, and if
  nothing was watched the function returns 503 so the bulk job requeues the topic. The call must use the gateway's
  Google-native route (`/v1beta/models/pl/<task>:generateContent`): the chat route 400s on YouTube URLs, and the task's
  fallback must stay Gemini (OpenAI cannot take a YouTube URL). **English only** (since 2026-11-04): non-English tiers
  are dropped in code whatever the Admin tier list holds, and learners are offered English only. **One video per topic
  within a module:** a video on a sibling topic (either table, joined by `source_topic_id`) is skipped; older duplicates
  and manual pastes are untouched. The same video may sit in different modules. `generate-trainer-curriculum` has its
  own search and none of these rules apply there. The checker then reads what was watched, including the country, currency and standards the video uses, and rejects only for something that evidence shows (another country's rules, an outdated standard, wrong level, not a lesson); a detail the report does not mention, or an example in another currency, is not a reason. Language is judged from the sentences, so Hindi full of English terms is Hindi. Each batch of 3 is watched then judged, and only a checker-approved video ends the loop, so an all-Hindi or rejected batch moves on to the rest of the shortlist; watch and checker share a 230 s budget. A candidate the checker skips is asked about once more. Deploys restart the edge runtime and kill an in-flight bulk item: check for running jobs first. Only approved videos are assigned; if the checker cannot run,
  only gate-approved videos survive (a maker-only pick is never published). Without a feature row a role uses
  the global chain (UAT: Lovable key invalid → GPT-5). `verification.maker_model` / `checker_model` and
  `ai_generation_runs.maker_model` / `checker_model` record what actually ran. Expect more topics to show the
  "Search YouTube" fallback than before — narrow topics (8–10 per module) match far better than 5 broad ones.
  Video quizzes (`generate-lesson-video-quiz`) use the
  video description as evidence (YouTube caption lists come back empty) and refuse with 422 without it.

## Feature map

**Candidate / student** (`/candidate/home`, `/dashboard`, `/my-learning`)
- Modules and topics with lessons, AI-generated quizzes (`/quiz/:moduleId`), video MCQs and a personalised
  learning path (`generate-candidate-path`, `ai-learning-path`, `recommend-next-topics`).
- **Quiz answer keys stay server-side.** `ai-quiz` creates a `coach_quiz_sessions` record and sends the browser only
  questions and choices; `coach_submit_quiz_v1` grades the saved session and returns answers/explanations only after submission.
  Candidates have no direct read/write access to `quiz_question_bank`; `module_quiz_bank_count_v1` returns only an accessible
  module's count. The Question Bank is consequently staff-only in the UI; learners use Quiz Practice and module quizzes.
- Practice: MCQ, descriptive (AI-graded), interview and coding (`/practice/*`, with history).
  Coding runs through **JDoodle** (`execute-code`, `grade-coding-challenge`); UAT has no JDoodle keys, so Run is AI-simulated and solves cannot be saved. 375 coding challenges on UAT.
- Assessments: `/assessments` → `/assessment/:id` → `/assessment-results/:attemptId`, with proctoring
  (`analyze-proctoring`, configurable defaults) and AI grading (`grade-assessment-attempt`).
- AI Coach (`/ai-coach`, voice via ElevenLabs with Gemini TTS fallback), Interview Coach (records and
  transcribes, then gives AI feedback), Resume Analyzer, Banking Knowledge, a RAG chat over uploaded docs.
- Scenario simulations: versioned packs (`sim_packs` → immutable approved `sim_pack_versions`). They run only
  through `sim-attempt`, which keeps the persona state and rubric on the server.
  The candidate list (My Simulations, Robo Play, module tabs) = assigned packs + open published packs for
  modules the learner can access (`user_can_access_module`, called as `service_role`, which needs USAGE on
  schema `private`), gated by the `module_simulation` menu control for the learner's `subscription_tier`.
- **My SWOT Analytics** (`/learning-swot`): deterministic readiness, competency gaps, four SWOT quadrants
  and action plans from assessment, quiz, coding-practice and completed simulation history. Content
  exposure does not create mastery. Reports are saved in `swot_reports`; AI narratives are not enabled.
  Evidence is versioned (coach skill graphs → `swot_coach_skill_maps` → `swot_competencies`).
- **BI Dashboard** (`?tab=metabase`, menu_key `metabase`): role-scoped Metabase embed (`metabase-embed-token`) in the
  student, trainer/teacher and admin journeys on every plan (plan-configurable in `menu_access_controls`). UAT runs
  Metabase v0.64 (`banking-sb-metabase`, `https://banking.uat.pluginlive.com/metabase/`) with dashboards Student #2
  (locked `student_id`), Trainer #3 (locked `trainer_id`), Admin #4; see banking-job-readiness.md 2026-10-24 (Metabase).
- Leaderboard, progress, reminders, daily practice plan, live-session RSVP, and credits / plan upgrade
  (`student_credits`, `payment_requests`; upgrades are requested and then approved by an admin).

**Trainer** (`/journey/trainer`): builds curricula from uploaded content, generates topics, lessons
and quizzes with AI, approves simulation packs, runs live sessions, bulk-imports, exports CSVs
(`trainer-export-*`), and sees their own cohorts. The RBAC Trainer filter limits them to assigned candidates.
SWOT Analytics permits reports for assigned learners and filters the trainer intervention queue to that scope.
Learner data RLS (2026-10-24): `student_module_progress`, `student_module_topic_progress`, `student_assessment_scores`,
`assessment_attempts` and `assessment_responses` are readable only by the learner, an admin, or a trainer/teacher/institute user
whose institute or `trainer_students` assignment covers the learner (`private.trainer_can_view_student_data`). Learners write their
own progress/attempts; clients cannot write the derived assessment score cache. Trainer and teacher reviews of completed
attempts use `save_assessment_review_v1`, which checks the learner scope and saves bounded response marks, totals,
grading status and cached-report invalidation in one transaction. Candidates and anonymous users cannot call it;
grading admins retain access through the `grading` tab permission. The existing direct-update policies are unchanged.
Trainer **Grading** opens **Assessment Reports** with a Review action for each completed submission. Its assessment
list includes mapped-module assessments and assessments created by the signed-in trainer (login or trainer-record ID),
including those with no module. Ungraded submissions show Pending review. AI regrading also accepts scoped trainers
and teachers, verified through the caller's RLS-scoped attempt read; candidate self-grading and admin grading remain supported.
Trainers can assign admin-owned module groups to their candidates but cannot change their own approval status or tier,
and a non-admin client cannot change `profiles.role` (trigger `trg_prevent_client_profile_role_escalation`).

**Institute** (`/journey/institute`): an institute-scoped workspace (programs, locations, mapped
modules and assessments). 3 institutes on UAT.

**Admin** (`/admin/dashboard`). There are four workspaces (Assignments, Analytics, Subscriptions, Security) and roughly 45 panels.
They cover: taxonomy hub (domains, groups, modules, topics, history, bulk), module content builder, assessment
builder, mapping and grading, candidate and group assignment, bulk upload, users and RBAC, the access-audit log,
duplicate mobiles, plan menu access and student tiers, practice settings, proctoring settings, review and reports,
engagement, funnel and practice analytics, error logs, LLM providers, testimonials, and bulk export jobs.

## AI layer

- All chat LLM calls go through `supabase/functions/_shared/llm.ts`. It reads an ordered provider chain from
  `llm_provider_configs` (Admin → LLM Config) and falls back to env keys. The built-in defaults are `lovable`
  (Lovable AI gateway), `gemini`, `openai`, `nvidia`, `deepseek-r1` and `litellm`. If every provider fails, it
  returns a **deterministic fallback** ("AI providers are unavailable…"), so a broken AI feature looks
  like canned text, not an error.
- **UAT** goes through the PluginLive LiteLLM gateway (virtual key `banking-app`, tagged per feature).
  Lovable / NVIDIA / DeepSeek keys are dead. PDF reading uses Gemini's native API (`dff50a1`).
- Media: ElevenLabs TTS, Gemini TTS, transcription (`transcribe-audio`), video generation via
  Gemini / Runway / ElevenLabs (`generate-video`, `compose-video`), images (`generate-image`).
- Background work: `bulk-export-enqueue` / `-worker`, `daily-practice-plan-cron`,
  `regenerate-all-paths`. pg_cron is **not** installed on UAT, so cron-style functions only run when
  someone calls them.

## External services and secrets (edge-function env)

`SUPABASE_URL` / `SERVICE_ROLE_KEY` / `ANON_KEY`, `LOVABLE_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`,
`YOUTUBE_API_KEY` (shared with PilVidya, so one bulk job starves the other), `ELEVENLABS_API_KEY` (+ voice ids),
`JDOODLE_CLIENT_ID/SECRET`, SMS (`MSG91_AUTH_KEY`, `TWILIO_AUTH_TOKEN`, `SMS_GENERIC_AUTH_KEY`), `RESEND_API_KEY`
(password-reset mail), `GITHUB_TOKEN` / `GITHUB_WEBHOOK_SECRET`, and the `BOOTSTRAP_ADMIN_*` values.
The frontend has feature flags in `.env` (persistence and module-catalog flags). If one is missing you get
messages like "Persistence Disabled" or "Module catalog migration required". See the deploy doc.

## Tests and release tooling

- `npm test` (vitest) runs the unit tests and the `src/tests/user-journeys/*` specs (student, trainer, admin RBAC, AI quiz, login).
- Playwright e2e: `test:e2e:*` (smoke, auth, perf, security, api-consistency, rbac).
- `release:supabase:verify` checks the schema and edge-function contract before DB-backed flags are turned on.
- PluginLive's own UAT checks live in `~/banking-checks` on the DEV box.

## Known risks (authentication updated 2026-10-16)

1. **Legacy credentials and temporary OTP.** Older accounts rotate away derived passwords at their next successful OTP sign-in; this release performs no bulk rotation. Temporary OTP remains enabled on UAT (see *Roles and login*).
2. **Hosted PROD drifts from UAT.** UAT schema/grant/compatibility overlays are not automatically applied to `kbwjokmmzkgjwiqelrdc`. Some application fixes are now merged into GitHub; hosted deployment state requires separate verification.
3. **Lovable regenerates code.** Upstream commits have deleted data, pointed queries at missing columns,
   and re-introduced security regressions. Review every pull; never deploy blind.
4. **Silent AI fallback.** Dead provider keys show up as canned content, not errors. Check the
   `[llm-fallback]` logs in `banking-sb-functions`.
5. **Older migrations replay badly.** New migrations often need an idempotent fixup in `~/banking-sb/fixups/`.
