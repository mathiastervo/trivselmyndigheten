# Infrastructure: instructions for AI assistants

Kiro manages this folder. Claude Code works on `../shell` and `../apps`, and leaves requests here under "Open tasks". Kiro: delete a task when it is done.

## Rules
- The site is static files only: S3 and CloudFront, no servers.
- Privacy by design: we do not collect or store any visitor data, so there is none to protect, hand out or delete. Keep it that way: no access logs, analytics, WAF logging, cookies or accounts. Ask the owner before adding anything that would collect visitor data.
- Show the owner `cdk diff` and get a yes before deploying.
- Never deploy `shell/demo`, `shell/local` or `tools`. Only the `public` folders are deployed.
- The repo is public. Never commit AWS account IDs or `cdk.context.json`, which is in `.gitignore`. CDK recreates it when needed.

## Open tasks
None from Claude Code.

Waiting on Claude Code: `https://aziz.trivselmyndigheten.se/` is live. When `shell/public/apps.json` points to it and the temporary copy in `shell/public/apps/aziz` is gone, `ShellSite` needs one more deploy (show the owner `cdk diff` first).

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
| `AzizCert` | us-east-1 | Certificate for `aziz.trivselmyndigheten.se` |
| `AzizSite` | eu-north-1 | "Aziz, ljus!", deploys `apps/aziz/public`. CORS for `https://trivselmyndigheten.se` |

## Certificate ARNs
`ShellSite` and `AzizSite` get their certificate ARN from `infra/.env` (`SHELL_CERTIFICATE_ARN`, `AZIZ_CERTIFICATE_ARN`), which is not committed. See `.env.example`. The value is the `CertificateArn` output of `ShellCert` or `AzizCert`. If a certificate is ever replaced, update `.env` and deploy the site stack, then check that the old certificate is gone. `IntervalTimerSite` still gets its certificate through a cross-region reference, which does not follow a replaced certificate.
