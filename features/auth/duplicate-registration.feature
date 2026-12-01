@SEED-2
Feature: Reject duplicate registration
  As an existing account holder
  I want a second registration with my email to be rejected
  So that I can still sign in with my original account

  Background:
    Given the seeded synthetic account exists
    And I am using a fresh unauthenticated browser context

  @AC-1
  Scenario: Duplicate registration preserves the original account
    When I submit registration using the seeded email and different synthetic credentials
    Then the registration API rejects the duplicate email with the contracted status and error body
    And the registration page displays the contracted rejection message
    And the browser remains unauthenticated
    When I sign in with the seeded account credentials
    Then the sign-in response identifies the seeded username and email
    And the browser is authenticated
    And the settings page displays the seeded account email
