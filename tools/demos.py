"""Trusted paths and acceptance criteria for the supported demonstrations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Demo:
    id: str
    title: str
    slug: str
    ac_ids: tuple[str, ...]
    steps: str
    pages: str
    reports: str
    contracts: tuple[str, ...]
    skills: tuple[str, str]
    checklist: tuple[str, ...]

    @property
    def requirement(self):
        return f"requirements/{self.id}.md"

    @property
    def draft(self):
        return f"drafts/{self.id}/{self.slug}.feature"

    @property
    def feature(self):
        return f"features/auth/{self.slug}.feature"

    @property
    def receipt(self):
        return f"approvals/{self.slug}.feature.sha256"

    @property
    def approval_paths(self):
        return self.feature, self.receipt

    @property
    def session(self):
        return f"{self.reports}/session.json"

    @property
    def inputs(self):
        return (self.requirement, *self.contracts, *self.skills)


AUTH_CONTRACTS = ("contracts/api-expectations.json", "contracts/envelopes.json", "contracts/selectors.json")

SEED1 = Demo(
    "SEED-1", "Generated login checks", "login", ("AC-1", "AC-2", "AC-3"),
    "tests/steps", "tests/pages", "reports", AUTH_CONTRACTS,
    (".agents/skills/generate-gherkin/SKILL.md", ".agents/skills/generate-steps/SKILL.md"),
    (
        "Background verifies the immutable baseline and starts with fresh cookies and both storage areas.",
        "AC-1 registers a unique identity and verifies the API identity/token, browser session, and settings email.",
        "AC-2 signs in with the seeded credentials and verifies the API identity/token, browser session, and settings email.",
        "AC-3 verifies the exact API and UI errors, no authentication, direct settings denial, login heading, and absent identity.",
    ),
)

SEED2 = Demo(
    "SEED-2", "Generated duplicate signup checks", "duplicate-registration", ("AC-1",),
    "tests/seed2/steps", "tests/seed2/pages", "reports/seed-2",
    (*AUTH_CONTRACTS, "contracts/duplicate-registration.json"),
    (
        ".agents/skills/generate-duplicate-gherkin/SKILL.md",
        ".agents/skills/generate-duplicate-steps/SKILL.md",
    ),
    (
        "Background verifies the seeded account and starts in an unauthenticated browser.",
        "AC-1 submits the same email with a different username and password and verifies the duplicate response.",
        "AC-1 checks the signup alert and confirms the rejected attempt leaves the browser unauthenticated.",
        "AC-1 signs in with the original credentials and verifies the original identity in the response and settings.",
    ),
)

DEMOS = {demo.id: demo for demo in (SEED1, SEED2)}
