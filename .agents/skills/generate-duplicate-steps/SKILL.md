---
name: generate-duplicate-steps
description: Implement the human-approved SEED-2 duplicate signup scenario with pytest-bdd and Chromium.
---

Run `python tools/pipeline.py preflight-steps SEED-2` and stop on failure.
Read the approved duplicate registration feature, local contracts and
`docs/seed-2.md`.

Write only Python files under `tests/seed2/steps/` and `tests/seed2/pages/`.
Use the supplied identities and semantic controls. Capture submissions
with `page.expect_response` by contract URL. Run the named trusted checks
in the matching Then steps before any supplementary assertions. Keep
credentials, response tokens and raw storage out of output.

Run `python tools/pipeline.py verify SEED-2`. Before changing generated
files after a failed verification, use `repair-start SEED-2 --reason ...`.
Stop at a passing result, two repair attempts, or a sandbox block on
starting the browser or loopback app. Report the evidence and leave
committing and publication to the operator.
