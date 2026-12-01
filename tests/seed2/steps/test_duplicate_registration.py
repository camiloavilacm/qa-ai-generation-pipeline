"""Generated pytest-bdd bindings for the approved SEED-2 feature."""

from pytest_bdd import given, scenarios, then, when

from tests.seed2.pages.duplicate_registration import DuplicateRegistrationPage


scenarios("duplicate-registration.feature")


@given("the seeded synthetic account exists")
def seeded_account_exists(baseline_user):
    """The trusted fixture supplies the immutable seeded account."""


@given("I am using a fresh unauthenticated browser context")
def fresh_unauthenticated_context(page):
    """The trusted page fixture verifies empty browser authentication state."""


@when(
    "I submit registration using the seeded email and different synthetic credentials",
    target_fixture="generated_duplicate_submission",
)
def submit_duplicate_registration(page, base_url, api_contract, duplicate_user):
    endpoint = (
        f"{base_url.rstrip('/')}"
        f"{api_contract['api_prefix']}{api_contract['checks']['register']['path']}"
    )
    return DuplicateRegistrationPage(page).register(
        endpoint,
        duplicate_user.username,
        duplicate_user.email,
        duplicate_user.password,
    )


@then("the registration API rejects the duplicate email with the contracted status and error body")
def duplicate_registration_is_rejected(check):
    check("duplicate_response")


@then("the registration page displays the contracted rejection message")
def duplicate_submission_displays_rejection(check):
    check("duplicate_no_auth")


@then("the browser remains unauthenticated")
def rejected_registration_has_no_browser_session(page):
    state_is_empty = page.evaluate(
        "() => localStorage.length === 0 && sessionStorage.length === 0"
    )
    assert state_is_empty and not page.context.cookies(), (
        "The rejected registration created browser authentication state"
    )


@when(
    "I sign in with the seeded account credentials",
    target_fixture="generated_original_login_submission",
)
def sign_in_with_original_account(page, base_url, api_contract, baseline_user):
    endpoint = (
        f"{base_url.rstrip('/')}"
        f"{api_contract['api_prefix']}{api_contract['checks']['login']['path']}"
    )
    return DuplicateRegistrationPage(page).sign_in(
        endpoint,
        baseline_user.email,
        baseline_user.password,
    )


@then("the sign-in response identifies the seeded username and email")
def original_account_matches_response(check):
    check("original_account")


@then("the browser is authenticated")
def original_account_has_browser_session(page, api_contract, base_url):
    authenticated = page.evaluate(
        "key => Boolean(localStorage.getItem(key))",
        api_contract["authentication"]["storage_key"],
    )
    settings_url = f"{base_url.rstrip('/')}{api_contract['ui']['protected_route']}"
    assert authenticated and page.url == settings_url, (
        "The original account did not reach settings with a browser session"
    )


@then("the settings page displays the seeded account email")
def settings_displays_original_email(page, baseline_user):
    displayed_email = page.get_by_test_id("account-email").inner_text()
    assert displayed_email == baseline_user.email, (
        "Settings did not display the original account email"
    )
