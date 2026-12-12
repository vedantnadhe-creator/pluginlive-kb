# Banking LMS (LMS v1) — Journey banner (Combined / Domain / Tech): candidate, trainer, admin

The banner with the Combined / Domain / Tech switch appears only on the menus it affects. Live on UAT `598c2ec39` (12 December 2026).
Trainer and admin consoles follow the same idea since UAT `b0ece10a7` (10 December 2026), see below.
**PROD: live for all three since 10 December 2026, `v1.1.115` `a208a8ff4`** (web only; snapshot `/data/backups/prod-journey-banner-20261210T060743Z`). API Labs is not on PROD, so the
PROD trainer text says "Technical menus".

| Menu in the candidate journey | What shows above it |
|---|---|
| Journey Workspace (journey home, `tab=overview`) | Full banner: title, explanation, switch, module progress |
| Module Group, Trainer Curriculum | Slim row: switch and module progress |
| Modules, My Simulations, My Robo Play, Assessments, Assessment Reports, AI Coach | Switch only (Modules has its own progress card) |
| Every other menu, and an open module | Nothing |
| College students | Nothing on any menu; their lists are never filtered by a track |

- Rules: `src/lib/journeyTrack.ts` (`journeyBannerFor`); display: `src/components/dashboard/JourneyTrackBanner.tsx`.
  A new menu shows nothing until it is added there; add it only if the switch filters its list.
- **The saved choice changes only when the candidate uses the switch, or opens a track link to a menu that has the switch.** Tech Practice
  links carry `track=tech` for the sidebar highlight only. Before this, opening one saved "Tech" and hid Domain modules.
- "Module progress" counts assigned modules and curriculum topics. It is hidden when nothing is assigned.
- The sidebar's **Dashboard** is a separate page (`/dashboard`) without this banner. Journey pages with no menu of their own highlight Journey Workspace.
- **Question Bank is intentionally not a candidate journey destination.** Since UAT `598c2ec39`, it is staff-only because
  bank rows contain quiz answer keys. A former `?tab=question_bank` candidate link resolves to the normal journey rather than
  loading the bank; use Quiz Practice or a module quiz for learner practice.
- The shared `Progress` bar's unfilled part is yellow (`bg-secondary`), so 0% looks full. Pass `bg-muted` in `className`.

## Trainer and admin consoles (UAT `b0ece10a7`, 10 December 2026)

| Menu | What shows above it |
|---|---|
| Trainer Dashboard, Admin Overview | Full banner: title, explanation, switch. The trainer's three totals (candidates, progress, score) are here only |
| Question Bank | Switch only |
| Every other menu | Nothing. Assessment screens keep their own Combined / Domain / Tech tabs |
| College staff and college screens | Nothing |

- Rule: `consoleBannerFor` in `src/lib/journeyTrack.ts`; wording per audience in `JourneyTrackBanner.tsx` (`audience="trainer" | "admin"`).
- The switch filters the Question Bank, the admin Overview totals and the starting tab of the assessment screens, and Domain hides the technical
  menus. It never changes candidates or content. The header badge shows the current choice on every menu.
- Menus without the banner carry a screen-reader heading with the menu name. The trainer header no longer overlaps on phones.
- Check: `~/banking-checks/api-lab/banner-console.cjs` (14 checks, 60 menus; passes on UAT). PROD: same script with `READONLY=1 NO_API_LABS=1` and `banner-prod-ro.cjs`; both block every write in the browser.
