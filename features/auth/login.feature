@SEED-1
Feature: Register and sign in to protected account settings
  As a visitor, I want to register and sign in so I can reach my protected account settings.

  Background:
    Given the immutable baseline user is seeded and verified
    And I start with a fresh browser context with empty cookies, localStorage, and sessionStorage

  @AC-1
  Scenario: Register a new unique identity
    When I register a new unique synthetic identity
    Then registration returns that identity and an authentication token
    And the browser is authenticated
    And account settings display the registered email

  @AC-2
  Scenario: Sign in with valid baseline credentials
    When I sign in as the immutable baseline user with valid credentials
    Then login returns the baseline identity and an authentication token
    And the browser is authenticated
    And account settings display the baseline email

  @AC-3
  Scenario: Reject an invalid baseline password
    When I submit an invalid password for the immutable baseline user
    Then the login request is rejected with the specified response
    And the exact invalid-login error is displayed
    And the browser remains unauthenticated
    When I navigate directly to account settings
    Then I am redirected to the login page
    And the sign-in heading is visible
    And the account identity is absent
