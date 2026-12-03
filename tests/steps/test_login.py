"""Generated pytest-bdd bindings for the approved SEED-1 feature."""

from pytest_bdd import given, scenarios, then, when

from tests.pages.login_page import LoginPage

scenarios("login.feature")


@given("the immutable baseline user is seeded and verified")
def baseline_is_ready(page, baseline_user):
    # The trusted page fixture checks /health, whose response confirms seeding.
    return baseline_user


@given("I start with a fresh browser context with empty cookies, localStorage, and sessionStorage")
def fresh_browser_context(page):
    assert page.context.cookies() == []
    assert page.evaluate("() => localStorage.length") == 0
    assert page.evaluate("() => sessionStorage.length") == 0


@when("I register a new unique synthetic identity")
def register_identity(page, registration_user, base_url):
    LoginPage(page).register(registration_user, base_url)


@then("registration returns that identity and an authentication token")
def registration_response(check):
    check("success_response")


@then("the browser is authenticated")
def browser_is_authenticated(check):
    check("authenticated")


@then("account settings display the registered email")
def registered_settings_identity(check):
    check("settings_identity")


@when("I sign in as the immutable baseline user with valid credentials")
def sign_in_baseline(page, baseline_user, base_url):
    LoginPage(page).sign_in(baseline_user, base_url)


@then("login returns the baseline identity and an authentication token")
def login_response(check):
    check("success_response")


@then("account settings display the baseline email")
def baseline_settings_identity(check):
    check("settings_identity")


@when("I submit an invalid password for the immutable baseline user")
def submit_invalid_password(page, baseline_user, invalid_password, base_url):
    from dataclasses import replace

    LoginPage(page).sign_in(replace(baseline_user, password=invalid_password), base_url)


@then("the login request is rejected with the specified response")
def invalid_login_response(check):
    check("invalid_response")


@then("the exact invalid-login error is displayed")
def invalid_login_message(check):
    check("invalid_message")


@then("the browser remains unauthenticated")
def browser_remains_unauthenticated(check):
    check("no_auth")


@when("I navigate directly to account settings")
def navigate_directly_to_settings(page, base_url):
    page.goto(base_url + "/settings")


@then("I am redirected to the login page")
def settings_is_denied(check):
    check("protected_redirect")


@then("the sign-in heading is visible")
def sign_in_heading_is_visible(page):
    heading = page.get_by_role("heading", name="Sign in", exact=True)
    heading.wait_for(state="visible")


@then("the account identity is absent")
def account_identity_is_absent(check):
    check("identity_absent")
