# QA AI Generation Pipeline

This project demonstrates a human-gated way to turn written acceptance
criteria into reviewed Gherkin and executable browser tests. Codex drafts the
feature and implements pytest-bdd steps; a deterministic runner checks the
tests against a local synthetic application before a human reviews the pull
request.

## Aim

Can Codex generate tests from a behavioral requirement, and can we show that
those tests cover the requirement, detect deliberate faults, pass human
review, and produce a reviewable GitHub pull request?

The repository is a small, reproducible experiment for answering that
question. It uses synthetic users and a local app; it does not test a
production authentication system.

## Two engineering decisions

**Keep the expected behavior under human control.** Codex receives the
requirement and approved local contracts, not a finished reference feature.
A human reviews the generated Gherkin, approves its exact SHA-256, and commits
the feature and receipt before step generation begins.

**Measure behavior independently.** The generated suite runs twice against
fresh baseline app state, checks the unauthenticated API contract separately,
and runs targeted scenarios against instrumented faults. A fault counts as
killed only when its branch executes and a relevant behavioral assertion
fails.

## Demonstrations and evidence

| Demo | Behavior covered | Result | Review record |
| --- | --- | --- | --- |
| SEED-1 | Unique registration, valid login, and invalid-password rejection | Two baselines passed; independent API 401 passed; all 5 targeted faults were killed. | [Merged PR #1](https://github.com/camiloavilacm/qa-ai-generation-pipeline/pull/1) |
| SEED-2 | Reject duplicate registration and preserve the original account | Two baselines passed; independent API 401 passed; both targeted faults were killed. | [Merged PR #2](https://github.com/camiloavilacm/qa-ai-generation-pipeline/pull/2); [CI run](https://github.com/camiloavilacm/qa-ai-generation-pipeline/actions/runs/46737579490) |

The trusted SEED-2 infrastructure was reviewed separately in [merged PR #3](https://github.com/camiloavilacm/qa-ai-generation-pipeline/pull/3).
The generated-test [CI run](https://github.com/camiloavilacm/qa-ai-generation-pipeline/actions/runs/46737579490)
and [post-merge `main` workflow](https://github.com/camiloavilacm/qa-ai-generation-pipeline/actions/runs/46738058798)
passed. The evidence supports these synthetic scenarios only; it does not
establish production security, broad browser coverage, or general model
accuracy.

## Skills and evidence

| Stage | What it demonstrates | Where to inspect it |
| --- | --- | --- |
| Requirement and contracts | Human-authored acceptance criteria and local API, selector, and response contracts. | [`requirements/`](requirements/) and [`contracts/`](contracts/) |
| Gherkin generation | A Codex skill drafts scenarios from the requirement and contracts, then stops for Gate 1 review. | [SEED-1 skill](.agents/skills/generate-gherkin/SKILL.md), [SEED-2 skill](.agents/skills/generate-duplicate-gherkin/SKILL.md), [SEED-2 guide](docs/seed-2.md) |
| Step generation | A second skill binds the approved feature to pytest-bdd and Playwright fixtures. | [SEED-1 steps skill](.agents/skills/generate-steps/SKILL.md), [SEED-2 steps skill](.agents/skills/generate-duplicate-steps/SKILL.md) |
| Independent verification | Structural and binding validation, isolated baselines, API checks, targeted mutants, and machine-readable reports. | [`tools/pipeline.py`](tools/pipeline.py), [`tools/run_mutants.py`](tools/run_mutants.py), [`tests/test_contract_and_tools.py`](tests/test_contract_and_tools.py) |
| Human review and CI | Scope checks and pull-request verification, followed by human review and merge. | [CI workflow](.github/workflows/validate.yml), [CODEOWNERS](.github/CODEOWNERS) |

## Start Here

Use Python 3.12, Git, and Playwright Chromium. From the repository root:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m pytest -q --tb=no tests/test_contract_and_tools.py
```

On Linux, use `python -m playwright install --with-deps chromium` if the host
lacks browser dependencies. To inspect the synthetic login app, run
`python -m app.server --port 8000`, open
[the local login page](http://127.0.0.1:8000/login), then stop the server with
Ctrl+C.

## Architecture

```mermaid
flowchart LR
  A[Behavioral requirement] --> B[Approved local contracts]
  A --> C[Codex drafts Gherkin]
  B --> C
  C --> D[Human reviews and approves exact feature hash]
  D --> E[Codex generates pytest-bdd steps and Playwright page objects]
  E --> F[Two clean baselines and independent API check]
  F --> G[Targeted mutation runs]
  G --> H[Pull request and CI evidence]
  H --> I[Human review and merge]
```

## Human review and publication

```mermaid
flowchart TD
  A[Prepare trusted base and record input hashes] --> B[Codex drafts Gherkin]
  B --> C[Human checks behavior and commits Gate 1 approval]
  C --> D[Codex generates steps within the allowed paths]
  D --> E[Validate bindings, baselines, API contract, and mutants]
  E --> F[Prepare and open pull request]
  F --> G[CI reruns committed tests and produces artifacts]
  G --> H[Human reviews diff and evidence]
  H --> I[Human merges]
```

## Reproduce a generation run locally

Both demos are complete and their generated files are already on `main`. To
replay one locally, create a separate worktree from its recorded trusted base
so the generated answer is not present at the start:

| Demo | Trusted base commit |
| --- | --- |
| SEED-1 | `22682d1132ef15816bc166d4d33fea9cf5055a2f` |
| SEED-2 | `9be5bf17697197d656d628205a68386fde6ee333` |

Install dependencies in the worktree using **Start Here** above, then follow
the relevant sequence below. Use a fresh Codex session for each skill. Run
Codex with its normal sandbox and on-request approvals; do not use an
unrestricted or approval-bypass mode. These old-base worktrees are for local
replay: do not open a duplicate pull request against current `main`, which
already contains the approved features and generated tests.

### SEED-1 · Login and registration

Create the replay worktree at the trusted base:

```sh
git worktree add -b demo/seed-1-replay ../qa-seed-1-replay \
  22682d1132ef15816bc166d4d33fea9cf5055a2f
cd ../qa-seed-1-replay
python tools/pipeline.py begin SEED-1
codex --sandbox workspace-write --ask-for-approval on-request
```

In that Codex session, invoke `$generate-gherkin` with this prompt:

> Draft SEED-1 from the frozen requirement and local contracts. Stop after validating the draft for human review.

If native skill selection is unavailable, ask Codex to read
`.agents/skills/generate-gherkin/SKILL.md` and follow it. The draft must be
written only to `drafts/SEED-1/login.feature`.

If the model identifier is visible in the Codex session, record that observed
value before verification:

```sh
python tools/pipeline.py record-model SEED-1 --stage gherkin --model ACTUAL_ID
```

After reviewing the draft and semantic checklist yourself, approve it from
your own interactive terminal and commit the exact feature and receipt:

```sh
python tools/pipeline.py validate-draft SEED-1
cat drafts/SEED-1/login.feature
python tools/pipeline.py approve-gherkin SEED-1
git add features/auth/login.feature approvals/login.feature.sha256
git commit -m "Approve SEED-1 Gherkin"
```

In a fresh Codex session, invoke `$generate-steps` and submit:

> Implement the approved SEED-1 scenarios with pytest-bdd and Chromium using the trusted fixtures. Run local verification and follow the repair limit.

The explicit-path fallback is to read
`.agents/skills/generate-steps/SKILL.md` and follow it. Record the observed
model identifier if available, then verify and commit the generated
implementation:

```sh
python tools/pipeline.py preflight-steps SEED-1
codex --sandbox workspace-write --ask-for-approval on-request
# After the Codex session, optionally record the observed model identifier:
# python tools/pipeline.py record-model SEED-1 --stage steps --model ACTUAL_ID
python tools/pipeline.py verify SEED-1
git add tests/steps tests/pages
git commit -m "Generate executable SEED-1 tests"
python tools/pipeline.py prepare-pr SEED-1
```

`verify` runs the two clean baselines, a separate `GET /api/user` 401 check,
and all five targeted mutants. If a repair is needed, use
`python tools/pipeline.py repair-start SEED-1 --reason "Describe the failed check"`
before editing generated code. At most two repairs are allowed; rerun the
complete verification after each one.

### SEED-2 · Duplicate registration

SEED-2 is the completed second demo, not a prerequisite for SEED-1. To replay
it, create a worktree from the SEED-2 trusted base and follow the
[SEED-2 guide](docs/seed-2.md). It uses its own requirement, skill pair,
approval receipt, generated paths, and reports.

```sh
git worktree add -b demo/seed-2-replay ../qa-seed-2-replay \
  9be5bf17697197d656d628205a68386fde6ee333
cd ../qa-seed-2-replay
python tools/pipeline.py begin SEED-2
```

For a future demo, first prepare and review its trusted infrastructure on
`main`. Create the generation branch from that trusted commit, and keep the
approved feature, receipt, and generated code as the only demo changes. After
verification, inspect the generated diff and the prepared PR body. Only a
human may commit the approval artifacts, authorize publication, open the PR,
review CI artifacts, and merge. The completed examples are [PR #1](https://github.com/camiloavilacm/qa-ai-generation-pipeline/pull/1)
and [PR #2](https://github.com/camiloavilacm/qa-ai-generation-pipeline/pull/2);
the trusted SEED-2 base change is [PR #3](https://github.com/camiloavilacm/qa-ai-generation-pipeline/pull/3).

For a new demo branch whose trusted base is already on `main`, the publication
commands are:

```sh
DEMO_BRANCH=demo/new-seed
git push -u origin "$DEMO_BRANCH"
gh pr create --base main --head "$DEMO_BRANCH" \
  --title "Generate executable tests" --body-file reports/PR_BODY.md
gh pr checks --watch
```

## View and download results

After `verify` completes, render a standalone local dashboard from its
machine-readable report:

```sh
python tools/results_dashboard.py reports/validation.json \
  --output reports/published/SEED-1/dashboard.html \
  --output-json reports/published/SEED-1/verification.json \
  --csv-output reports/published/SEED-1/summary.csv
python tools/results_dashboard.py reports/seed-2/validation.json \
  --output reports/published/SEED-2/dashboard.html \
  --output-json reports/published/SEED-2/verification.json \
  --csv-output reports/published/SEED-2/summary.csv
```

Open either `dashboard.html` in a browser. Each page summarizes baseline and
mutant outcomes and provides **Download full results (JSON)** and **Download
summary (CSV)** buttons. The published snapshots are available under
[`reports/published/`](reports/published/):

| Demo | Offline dashboard | Full JSON | CSV summary |
| --- | --- | --- | --- |
| SEED-1 | [dashboard.html](reports/published/SEED-1/dashboard.html) | [verification.json](reports/published/SEED-1/verification.json) | [summary.csv](reports/published/SEED-1/summary.csv) |
| SEED-2 | [dashboard.html](reports/published/SEED-2/dashboard.html) | [verification.json](reports/published/SEED-2/verification.json) | [summary.csv](reports/published/SEED-2/summary.csv) |

Download the HTML dashboard and open it locally to use its buttons. The JSON
and CSV files are directly available from the repository. Published JSON and
CSV redact local filesystem paths and ephemeral localhost ports. The HTML
embeds the selected report, works offline, and sends no data to a service.

## Run infrastructure checks

The infrastructure tests do not require a generated feature. They cover the
synthetic app, its five SEED-1 faults and two SEED-2 faults, parser and scope
validators, approval gates, mutation classification, and evidence redaction.
Run them with:

```sh
python -m pytest -q --tb=no tests/test_contract_and_tools.py
```

For detailed evidence, look under `reports/run-*/` for SEED-1 and
`reports/seed-2/run-*/` for SEED-2. These reports are local or CI artifacts,
not committed test results. They omit raw passwords, JWTs, authorization
headers, and storage snapshots.

## Trust boundaries and limitations

- Generation may edit only the draft feature before Gate 1 and generated
  step/page files after Gate 1. Trusted app, fixtures, validators, skills,
  contracts, requirements, and CI belong on the reviewed base branch.
- A matching SHA-256 proves which bytes were approved; it does not identify
  the person who approved them. The human review and commit are separate
  required steps.
- Instructions and validators do not confine a process with broader OS
  access. Use Codex's workspace sandbox, inspect every diff, and keep the
  generation session away from held-out reference features.
- A normal `pull_request` workflow executes code from the proposed branch.
  CI uses read-only token permissions and no model secrets; branch protection
  must require CI and code-owner review.
- The app uses synthetic identities and JWT-shaped tokens. It is not a
  production authentication system and is not hosted.

The local API and selector contracts reproduce approved source data from
`qa-features` at commit `e7c566ff831139889195643a1b906b7edab76f48`. The
upstream feature remained a held-out reference and was not copied into the
generation workspace. Sources: [API expectations](https://github.com/camiloavilacm/qa-features/blob/e7c566ff831139889195643a1b906b7edab76f48/api-expectations.yaml) · [Selectors](https://github.com/camiloavilacm/qa-features/blob/e7c566ff831139889195643a1b906b7edab76f48/selectors.json).

## Non-goals

No production authentication, multiple test frameworks or browsers, runtime
model scoring, generic agent orchestration, auto-approval, auto-merge,
automatic publication, or changes to the upstream `qa-features` repository.
