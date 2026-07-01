# Weekly docs & supervisor logbook automation

Scheduled **Cursor Automation** that refreshes project documentation from the week's git progress, updates the supervisor logbook, then **commits and pushes**.

## Schedule

| Setting | Value |
|---------|--------|
| Trigger | Cron — every **Sunday** |
| Time | **23:59** (11:59 PM) **MYT** (Malaysia Time, UTC+8) |
| Cron expression | `59 15 * * 0` (Sunday **15:59 UTC** = Sunday **23:59 MYT**) |
| UTC note | Cursor scheduled triggers run in **UTC** by default |

Verify the displayed time in the Automations UI after import. Adjust the cron hour if the first run is off by 8 hours.

## Setup (Cursor Automations)

1. Open **Cursor → Automations** (Agents Window required for draft import).
2. Create a new automation from the prefill file:
   - [`.cursor/automations/weekly-docs-logbook-update.json`](../../.cursor/automations/weekly-docs-logbook-update.json)
3. Confirm **Git repo**: `jiale2004/AR-DermX` and **branch** (default `main` in prefill — change if docs should land on another branch).
4. Enable **Cloud Agent** compute if prompted.
5. Ensure the cloud environment can **push** (GitHub token / Cursor git integration connected).
6. Save and enable the automation.

Agent instructions live in the prefill JSON `workflow.prompts[0]` and mirror the checklist below.

## What the agent updates

Primary (always):

- [`docs/supervisor-progress-report.md`](../supervisor-progress-report.md) — weekly logbook narrative, challenges, cumulative status, `Last updated` date
- [`docs/TODO-list.md`](../TODO-list.md) — rolling **Recent implementation progress** and checklist items

Secondary (keep in sync when relevant):

- [`docs/README.md`](../README.md)
- [`README.md`](../../README.md)
- [`backend/README.md`](../../backend/README.md)
- [`docs/mobile-ios-unity-integration.md`](../mobile-ios-unity-integration.md)
- [`docs/anatomical-prior-filtering.md`](../anatomical-prior-filtering.md)
- [`docs/image-verification-instruction.md`](../image-verification-instruction.md)
- [`mobile-ios/NativeApp/README.md`](../../mobile-ios/NativeApp/README.md)
- [`mobile-ios/UnityProject/Assets/AR-DermX/README.md`](../../mobile-ios/UnityProject/Assets/AR-DermX/README.md)
- [`mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](../../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md)

## Agent workflow (each run)

1. `git fetch origin` and inspect `git log` / `git diff` for the past 7 days (and any uncommitted work on the checked-out branch).
2. Summarise completed work, challenges, and next steps for the logbook week section (extend current week or start a new week if the calendar week rolled over).
3. Update TODO progress bullets and check off completed backlog items.
4. Align READMEs and integration guides with any API, mobile, or ML changes found in commits.
5. If nothing changed, append a short logbook note ("No code changes this week; docs refreshed for date only") and skip noisy edits.
6. Stage only documentation paths (no `.env`, credentials, or model weights).
7. Commit with message format:
   ```
   docs: weekly logbook and progress sync (YYYY-MM-DD)
   ```
8. `git push origin <branch>`.

## Manual test

Before relying on the schedule, run the automation once manually from the Automations UI and confirm:

- Logbook `Last updated` reflects the run date
- Commit appears on GitHub
- No secrets or binary weights were included

## Related

- Cursor Automations: use the **automate** skill in the **Agents Window** to re-import or edit this draft.
- One-off doc updates: ask the agent in chat ("update all related docs based on progress, include logbook").
