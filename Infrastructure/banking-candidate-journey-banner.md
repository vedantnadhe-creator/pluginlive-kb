# Banking LMS (LMS v1) — Candidate journey banner (Combined / Domain / Tech)

The banner with the Combined / Domain / Tech switch appears only on the menus it affects. Live on UAT `9a253ebbb` (9 December 2026).
**PROD: not deployed.** Trainer and admin journeys still show their own banner on every menu.

| Menu in the candidate journey | What shows above it |
|---|---|
| Journey Workspace (journey home, `tab=overview`) | Full banner: title, explanation, switch, module progress |
| Module Group, Trainer Curriculum | Slim row: switch and module progress |
| Modules, My Simulations, My Robo Play, Question Bank, Assessments, Assessment Reports, AI Coach | Switch only (Modules has its own progress card) |
| Every other menu, and an open module | Nothing |
| College students | Nothing on any menu; their lists are never filtered by a track |

- Rules: `src/lib/journeyTrack.ts` (`journeyBannerFor`); display: `src/components/dashboard/JourneyTrackBanner.tsx`.
  A new menu shows nothing until it is added there; add it only if the switch filters its list.
- **The saved choice changes only when the candidate uses the switch, or opens a track link to a menu that has the switch.** Tech Practice
  links carry `track=tech` for the sidebar highlight only. Before this, opening one saved "Tech" and hid Domain modules.
- "Module progress" counts assigned modules and curriculum topics. It is hidden when nothing is assigned.
- The sidebar's **Dashboard** is a separate page (`/dashboard`) without this banner. Journey pages with no menu of their own highlight Journey Workspace.
- The shared `Progress` bar's unfilled part is yellow (`bg-secondary`), so 0% looks full. Pass `bg-muted` in `className`.
