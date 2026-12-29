# Infrastructure: instructions for AI assistants

Kiro manages this folder. Claude Code works on `../shell` and `../apps`, and leaves requests here under "Open tasks". Kiro: delete a task when it is done.

## Rules
- The site is static files only: S3 and CloudFront, no servers.
- Privacy by design: we do not collect or store any visitor data, so there is none to protect, hand out or delete. Keep it that way: no access logs, analytics, WAF logging, cookies or accounts. Ask the owner before adding anything that would collect visitor data.
- Show the owner `cdk diff` and get a yes before deploying.
- Never deploy `shell/demo`, `shell/local` or `tools`. Only the `public` folders are deployed.
- The repo is public. Never commit AWS account IDs or `cdk.context.json`, which is in `.gitignore`. CDK recreates it when needed.

## Open tasks
### Give the tally counter "Aziz, ljus!" its own site
The app is ready in `../apps/aziz/public`. Set it up like the timer, at `aziz.trivselmyndigheten.se`.

- Its own certificate in us-east-1, and its own bucket and CloudFront distribution.
- Deploy `apps/aziz/public`. `lib/site-stack.ts` has the path to `apps/interval-timer/public` hardcoded, so it needs to become a setting.
- Allow CORS from `https://trivselmyndigheten.se`, because the shell loads the manifest and script from there.
- Do not change the timer's hostname or stacks.

Done when `https://aziz.trivselmyndigheten.se/` shows the app, and `manifest.json` and `aziz.js` answer with the CORS header for the shell's origin.

Then tell the owner. Claude Code will point `shell/public/apps.json` to the new address and remove the temporary copy in `shell/public/apps/aziz`. After that, `ShellSite` needs one more deploy.

## Planned by Kiro (not started)
- Rename `IntervalTimerDns` to a name that fits a zone shared by the shell and the timer. A CloudFormation stack cannot be renamed, and a new stack would get a new hosted zone with new nameservers. Keep the zone by marking it `RETAIN`, deleting the old stack and using `cdk import` in the new one. Needs its own `cdk diff` and a yes.
- Decide at the same time whether `IntervalTimerCert` and `IntervalTimerSite` should be renamed. The hostname `intervall-timer.trivselmyndigheten.se` must not change, because saved workouts are tied to it.

- Centralize project-specific values (domain names, regions, stack names) in one place. Today they are in `cdk.json`, `bin/app.ts` and `.env`. Account-specific values (certificate ARN) stay in the ignored `infra/.env`.
## Where things are
| Stack | Region | What it is |
|---|---|---|
| `IntervalTimerDns` | eu-north-1 | The hosted zone for `trivselmyndigheten.se` |
| `IntervalTimerCert` | us-east-1 | Certificate for `intervall-timer.trivselmyndigheten.se` |
| `IntervalTimerSite` | eu-north-1 | The timer, deploys `apps/interval-timer/public`. CORS for `https://trivselmyndigheten.se` |
| `ShellCert` | us-east-1 | Certificate for `trivselmyndigheten.se` |
| `ShellSite` | eu-north-1 | The shell, deploys `shell/public`. Paths without a file extension return `index.html` |
