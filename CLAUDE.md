# PluginLive Knowledge Base

This directory contains domain documentation for the PluginLive platform.

When working on a feature, check the relevant file here **before asking the user for context**:

- `pluginlive.md` — company overview (SaaS hiring platform, Assessment + ATS products)
- `ATS/auth-react-login-app.md` — the shared sign-in app and the platform **session model**: 2-day access token + 30-day rotating refresh cookie, and the per-env `LOGIN_TOKEN_EXPIRES_IN=2d` requirement
- `ATS/Corporate/trainings-v2.md` — corporate v2 **Trainings**: assigned LMS courses, learner progress (LMS rules), direct invites, reminders, permissions, APIs (DEV + UAT 2026-12-02)
- `ATS/Corporate/application-intake-queue.md` — **Roles v2 application intake: Google Sheet vs queue** (`job_roles.intake_mode`), intake jobs, FDN `/internal/intake`, CV key rule, timings, deploy gotchas (DEV + UAT 2026-12-25)
- `ATS/Corporate/Users/company-management-v2.md` — corporate v2 Manage Users: Admin + per-corporate roles, per-user action permissions, check-in = full access, BFF `requireAction`, `PASSWORD_MASK_SECRET`
- `Assessment/README.md` — assessment system overview
- `Assessment/attempt-integrity.md` — **UAT live QA approved 2026-10-30; PROD HOLD.** Resets, student/TPO UI, notifications and both migrations are on UAT. Never promote commits tagged `[attempt-integrity]` or DB-Scripts `Attempt Integrity/` to PROD/release without separate approval. Read the release/cutover details before promotion.
- `Assessment/candidate-frontend-v2.md` — **the candidate app is `assessment-react-v2`; `Assessment-React` is legacy/maintenance-only** — read this before editing either frontend
- `Assessment/progression-guardrails.md` — **HARD RULE: any change whose blast radius touches progression (Communication CEFR / Aptitude level / NPS — algorithm, inputs, gates, readers, data) must prove the algorithm is undisturbed (invariants, pinned tests, replay dry-run diff) before pushing.** Read before editing anything progression-adjacent
- `Assessment/aptitude.md` — aptitude test scoring, flow, proctoring
- `Assessment/communication.md` — video/audio assessment scoring
- `Assessment/custom.md` — custom question assessments
- `Assessment/rolebased.md` — role-based assessment scoring and calculations
- `Assessment/ai-interview-v2.md` — Complete AI Interview (AI_Interview_v2): Interview Flow planning, per-step task answers, spoken step instructions, per-parameter task scores, combined scoring, report, Feature Access
- `Assessment/submission-pipeline.md` — **final submit contract for every assessment type**: paper freeze + proctoring stop on submit, recordings registered not awaited (server barrier + late re-score), parallel uploads, answer-save retry, submit writes only changed answers
- `Assessment/new-assessment-type-checklist.md` — **read before adding an assessment type or a scoring path**: the result-final rule (`scores_calculated` + proctoring hold), the single readiness predicate, ATS ping ownership, report/score plumbing
- `Assessment/schedule.md` — assessment scheduling and cron jobs
- `Assessment/assessment-opening-notice.md` — future-start corporate OTP invites: "Opens <day> at <time>" deadline copy + the one-time "now open" email/WhatsApp cron (`assessment_opening_reminder`)
- `Assessment/admin.md` — admin panel, assessment management, TPO/corporate flows
- `Assessment/admin-frontend.md` — admin-react Assessment module (UnifiedAssessmentTable, StudentReport, subscription filtering, heading display)
- `Assessment/institute.md` — institute TPO view, two-API architecture, score format differences, PDF browser pool
- `Obsidian.md` — Obsidian knowledge base tool: setup, pricing, plugins, team collaboration, vault structure

**Infrastructure & DevOps:**
- `Infrastructure/gcp-prod-migration.md` — **GCP PROD copy on `*.v2.pluginlive.com`** (app VM + DB VM in `pl-prod-511404`): infra, DB restore, compose generator, Phone Interview and messaging test restrictions, Question Manager, performance fixes and cutover steps
- `Infrastructure/oci-prod-v2-migration.md` — **current PROD v2 on OCI (`*.v2.pluginlive.com`)**: status + Monday 2026-11-30 go-live checklist, uploads copy, cost, topology, branch policy (supersedes the GCP doc above)
- `Infrastructure/job-readiness-journey.md` — **Job Readiness Journey in the college ATS (DEV)**: journey app at institute.<env>/journey, admin-node adapter, ATS badge/rule, LMS V1 bridge; **test-account rule: students Shanmugaprabha + Sailesh, TPO Prakash; never Prabhakar, Likkesh or @icanio.com**
- `Infrastructure/banking-job-readiness-journey-poc.md` — **Job Readiness Journey POC (LMS V1)**: isolated `/jr-poc/` copy on DEV + UAT only (branch `poc/job-readiness-journey`, not merged), n8n tick orchestration, `pl/jr-*` AI tasks, dry-run notifications, how to remove it
- `Infrastructure/lmsv2-db-merge.md` — **LMS v2 tables inside the PluginLive DB** (DEV + UAT 2026-12-24): links, PL students for LMS learners, name sync, lift kit + gotchas (ACLs, idle timeouts), rollback
- `Infrastructure/lmsv2-course-builder.md` — **Course Builder** (admin /v2/course-builder → admin-node → lmsv2-node): env/keys/routes per env, AI tasks, ATS type `course`, old-course copy/switch
- `Infrastructure/lmsv2.md` — **lmsv2 = separate app at `/v2`** on the banking hosts (DEV/UAT/`lms.pluginlive.com/v2`): own repo, stack `lmsv2-sb` (ports 5444/8220/8230), own DB copy + keys + `lmsv2/` file prefix; deploy commands per env
- `Infrastructure/github-access.md` — GitHub credentials for every checkout (fine-grained PAT, ≤90-day expiry, rotation steps) — **read this on any `git` 403**
- `Infrastructure/README.md` — server access overview (Dev, UAT, Prod)
- `Infrastructure/servers.md` — all servers, ports, services, systemd units
- `Infrastructure/mcp-servers.md` — all MCP integrations (browser-agent, GitHub, Slack, Linear, Notion, WhatsApp, S3, Postgres, etc.)
- `Infrastructure/skills.md` — all Claude Code skills catalog (~30 skills)
- `Infrastructure/deployment.md` — deployment guide (Dev → UAT → Prod, Docker, OCI, K8s)
- `Infrastructure/test-data-and-review-flags.md` — **`is_test` (demo/QA/internal data, visible only to `admin.test_viewers`) and `is_review` (unproven masters, hidden from filters until reviewed)**: rule tables, triggers, backfill/undo kit (DEV + UAT + PROD 2026-12-22)
- `Infrastructure/form-data-normalization.md` — Form Data Normalization service (Python/FastAPI, Google Drive ingestion, LLM normalization, entity matching, port 5013)
- `Infrastructure/document-parsers.md` — CV & JD parsers, now inside fastapi-ai-engine (`/cv-parser/*`, `/jd-parser/*`); per-route PDF extractors are pinned, retired `CV_BE_BASE_URL`/`JD_BE_BASE_URL`, retirement checklist for the old standalone services
- `Infrastructure/pg-vector-search.md` — PG Vector Search / Entity Normalizer service (Python/FastAPI, multi-signal RRF ranking, pgvector, port 8002)
- `Infrastructure/prod-k8s-rollouts.md` — PROD k8s deploy path (`~/autodeploy.sh` → `kubectl set image`), cherry-pick onto the running branch, **readiness-probe rule for single-replica deployments** (institute-node probe added 2026-11-03), rollback records
- `Infrastructure/pilvidya-event-driven-background-work.md` — aividya (EduSpeak) **background work without cron**: app_events + NOTIFY → `eduspeak-sb-app-event-worker` → app-event-dispatcher; merge keys, retries, delayed events, which types are paused (UAT 2026-12-04)
- `Infrastructure/pilvidya-five-state-e2e-20261205.md` — aividya **school-scale E2E** (5 state schools, 500 students): kit ~/pilvidya-checks/e2e5, results, 7 fixes incl. 502 on long in.(…) filters (proxy buffers + batching)
- `Infrastructure/pilvidya-teacher-first-week.md` — aividya **teacher first week** (UAT 12-05): My Day "Wrap up" (taught + homework + quiz + parent note), six-job menu + All tools (Ctrl+K), draft timetable, class teachers kept on year copy
- `Infrastructure/pilvidya-teacher-journey-4-9.md` — aividya teacher journey 4–9 (UAT 12-06): parent WhatsApp copy, leave & cover, plan reviews + observation, HPC prefill, 6 Indian-language shell, teacher workload; outbox.dispatch ON (stub)
- `Infrastructure/pilvidya-teacher-journey-gaps-20261209.md` — aividya teacher gaps 1–8 (UAT 12-09): school AI settings leaders-only, period attendance fills the register + parent alerts, My Day follow-ups, Insights My classes, teaching-context defaults, trimmed menu, phone bottom bar, roll numbers
- `Infrastructure/pilvidya-schools-staff-and-operations.md` — aividya (EduSpeak) admin Institutes / Teachers / Institute Users (staff roles) and **School Operations working-school access rules** (staff vs admin school picker, sensitive-module gates, ops function caller checks)
- `Infrastructure/uat-docker-build.md` — UAT image builds failing on apt (`exit code: 100`), the deb.debian.org HTTP stall, why the package layer rebuilds every deploy, rollback tagging

## Rules for new apps

- **New UI app built with Vite: the Vite version must be above 7.3.8** (Kushal, 2026-12-29). Set the lower limit in
  `package.json` (for example `"vite": ">7.3.8"` or a caret range on a newer release), commit the lock file, and check the
  installed version with `npm ls vite`. This also applies when an app is started from a template or copied from an older one.

Read only what's relevant to the current task. Do not read all files upfront.
