---
id: "no-pwa-install-prompt"
title: "No PWA install prompt"
area: "ATS v2 · Sign-in"
stage: "Idea"
design_required: true
bypass_reason: ""
owners: {"pm":"d7f9490f-1c46-48f0-a0df-25ca5de6cf25","design":null,"dev":null,"qa":null}
created_by: "d7f9490f-1c46-48f0-a0df-25ca5de6cf25"
source: "ATS/auth-react-login-app.md#no-pwa-install-prompt-2026-09-02"
version: 2
updated_at: "2026-12-18T22:00:17.725Z"
feature: "sign-in"
subfeature: null
---

# No PWA install prompt

## Why



## Outcome



## What

As built today — from the KB (`ATS/auth-react-login-app.md`, “No PWA install prompt (2026-09-02)”):

The repo still ships the **stock CRA `public/manifest.json`** — that is why the
Chrome install dialog said *"Create React App Sample"* with the React logo.

Chrome treated the sign-in page as an installable PWA purely because that
manifest had `"display": "standalone"`; there is no service worker and no
`beforeinstallprompt` handler anywhere in the app. Users on `auth.pluginlive.com`
got an "Install app" dialog (and the omnibox Install button) over the login card.

Fix: `public/manifest.json` → `"display": "browser"`. That drops the page out of
Chrome's installability criteria, so the dialog and the omnibox button are gone,
while the manifest is still there for icons/theme colour. Applied on **DEV, UAT and PROD on
2026-09-02.** PROD ships from `release-v1.35` (auth-react's PROD line; the repo
has no newer release branch) via `~/autodeploy.sh auth-react release-v1.35` on
the prod box → image `pl-auth-react:2026-09-02-11-02-13-release-v1.35`.

Verify after a deploy:

```bash
curl -s https://auth.uat.pluginlive.com/manifest.json | grep -o '"display": *"[a-z]*"'
curl -s https://auth.pluginlive.com/manifest.json     | grep -o '"display": *"[a-z]*"'
# must print "display": "browser"
```

Anyone who already installed the PWA keeps their installed copy — the manifest
change only stops new install prompts.

Note the manifest `name`/`short_name` are still the CRA defaults ("Create React
App Sample" / "React App"). They are no longer user-visible now that the install
dialog cannot open, but they are worth renaming if the app is ever made
installable on purpose.

## Acceptance criteria



## Out of scope



## Design



## Build notes



## Rollout



## Open questions


