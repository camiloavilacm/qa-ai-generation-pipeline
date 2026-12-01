# SEED-2 · Duplicate registration

SEED-2 uses the signup behavior already in the synthetic app. The [requirement](../requirements/SEED-2.md)
specifies the duplicate rejection and the original account's subsequent
sign-in. The [local contract](../contracts/duplicate-registration.json)
records the 422 payload and the existing generic signup alert.

## Draft and approve

After reviewing and committing the SEED-2 infrastructure to `main`,
start from that commit with the virtual environment activated.

```sh
git switch -c demo/seed-2
python tools/pipeline.py begin SEED-2
codex --sandbox workspace-write --ask-for-approval on-request
```

Invoke `$generate-duplicate-gherkin` in a fresh session. Review the draft
against the requirement and run the approval command in your own terminal.

```sh
python tools/pipeline.py validate-draft SEED-2
cat drafts/SEED-2/duplicate-registration.feature
python tools/pipeline.py approve-gherkin SEED-2
```

Type `APPROVE` followed by the exact SHA-256 at the prompt. Then commit the
two files together.

```sh
git add -- features/auth/duplicate-registration.feature approvals/duplicate-registration.feature.sha256
git commit -m "Approve SEED-2 Gherkin"
```

## Step generation and verification

Start a fresh Codex session and invoke `$generate-duplicate-steps`.
Use `scenarios("duplicate-registration.feature")` in
`tests/seed2/steps/test_*.py`. Page objects are in `tests/seed2/pages/`
and can be imported through `tests.seed2.pages`.

Reuse `page`, `base_url`, `api_contract` and `baseline_user` from the [fixture guide](fixtures.md).
The `duplicate_user` fixture supplies the seeded email and a different
synthetic username and password. Request both identities explicitly and
submit signup with `duplicate_user` before using `baseline_user` for login.

| Trusted Then check | Evidence |
| --- | --- |
| `check("duplicate_response")` | Before login, checks the observed signup submission and exact 422 error payload. |
| `check("duplicate_no_auth")` | Before login, checks the visible signup alert, signup URL, and empty browser authentication state. |
| `check("original_account")` | After login, checks the original response identity and session and the displayed settings email. |

The runner checks two isolated baselines and the independent API 401.
Two response-only mutants vary the duplicate status and duplicate error
body. Each run must observe the intended mutation once or more and a
matching failed assertion. The mutations retain the original account.

```sh
python tools/pipeline.py verify SEED-2
git add -- tests/seed2/steps tests/seed2/pages
git commit -m "Generate executable SEED-2 tests"
python tools/pipeline.py prepare-pr SEED-2
```

Verification evidence and the prepared PR body go under `reports/seed-2/`.
After authorization to publish, push `demo/seed-2` and use
`reports/seed-2/PR_BODY.md` for the PR. GitHub CI selects SEED-2 from the
changed feature, receipt, or generated paths. A human completes the PR
review checklist.
