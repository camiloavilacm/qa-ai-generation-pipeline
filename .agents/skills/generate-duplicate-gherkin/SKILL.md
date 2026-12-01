---
name: generate-duplicate-gherkin
description: Draft the SEED-2 duplicate signup scenario from its requirement and local contracts for human review.
---

Read `requirements/SEED-2.md` and the local `contracts/*.json`. Use these
inputs for behavior and leave the prior generated SEED-1 artifacts out of
the session.

Write only `drafts/SEED-2/duplicate-registration.feature`. Use a `@SEED-2`
Feature with a shared Background and one `@AC-1` Scenario. Cover the
rejected duplicate signup with different credentials, the unauthenticated
browser state, and the original user's successful sign-in and settings
identity. Use synthetic fixture names in place of actual credentials.

Run `python tools/pipeline.py validate-draft SEED-2`. Report the draft path,
hash and any unresolved semantics. Stop for the human Gate 1 review.
