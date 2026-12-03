"""Semantic Playwright interactions for SEED-1."""


class LoginPage:
    def __init__(self, page):
        self.page = page

    def register(self, identity, base_url):
        self.page.goto(base_url + "/register")
        self.page.get_by_label("Username", exact=True).fill(identity.username)
        self.page.get_by_label("Email", exact=True).fill(identity.email)
        self.page.get_by_label("Password", exact=True).fill(identity.password)
        with self.page.expect_response(
            lambda response: response.url == base_url + "/api/users"
        ):
            self.page.get_by_role("button", name="Sign up", exact=True).click()

    def sign_in(self, identity, base_url):
        self.page.goto(base_url + "/login")
        self.page.get_by_label("Email", exact=True).fill(identity.email)
        self.page.get_by_label("Password", exact=True).fill(identity.password)
        with self.page.expect_response(
            lambda response: response.url == base_url + "/api/users/login"
        ):
            self.page.get_by_role("button", name="Sign in", exact=True).click()

