# SEED-2 · Reject duplicate registration

As an existing account holder, I want a second registration with my email to
be rejected so that I can still sign in with my original account.

## AC-1 · Reject the duplicate and preserve the original account

Start with the seeded synthetic account and a fresh, unauthenticated browser
context. Submit a signup with the seeded email and a different username and
password.

- The registration API returns the duplicate-email status and error body
  defined in the local duplicate-registration contract.
- The signup page displays the rejection. The browser stays unauthenticated.
- After the rejected signup, sign in with the original credentials. The sign-in
  response identifies the original username and email, and protected settings
  displays the original email.

Use only the synthetic identities supplied by the trusted fixtures.
