# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
import pytest
import uuid


def unique_email(base="user"):
    return f"{base}.{uuid.uuid4().hex[:8]}@example.com"


def unique_username(base="user"):
    return f"{base}_{uuid.uuid4().hex[:8]}"


def test_register_positive(browser_context, fastapi_server):
    page = browser_context.new_page()
    page.goto(fastapi_server + "register")
    page.fill('input#first_name', 'E2E')
    page.fill('input#last_name', 'Tester')
    email = unique_email('e2e.tester')
    username = unique_username('e2etester')
    page.fill('input#email', email)
    page.fill('input#username', username)
    page.fill('input#password', 'SecurePass123!')
    page.fill('input#confirm_password', 'SecurePass123!')

    page.click('button[type=submit]')
    page.wait_for_selector('#successMessage')
    success = page.inner_text('#successMessage')
    assert 'Registration successful' in success

    page.close()


def test_register_short_password_shows_client_error(browser_context, fastapi_server):
    page = browser_context.new_page()
    page.goto(fastapi_server + "register")
    page.fill('input#first_name', 'E2E')
    page.fill('input#last_name', 'Tester')
    email = unique_email('shortpass')
    username = unique_username('shortpass')
    page.fill('input#email', email)
    page.fill('input#username', username)
    page.fill('input#password', 'short')
    page.fill('input#confirm_password', 'short')

    page.click('button[type=submit]')

    page.wait_for_selector('#errorMessage')
    err = page.inner_text('#errorMessage')
    assert 'at least 8 characters' in err
    page.close()


def test_login_positive_and_token_stored(browser_context, fastapi_server):
    import requests
    user = {
        "first_name": "Play",
        "last_name": "Wright",
        "email": unique_email('playwright'),
        "username": unique_username('playwright_user'),
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }
    reg = requests.post(fastapi_server + 'auth/register', json=user)
    assert reg.status_code == 201

    page = browser_context.new_page()
    page.goto(fastapi_server + "login")

    page.fill('input#username', user['username'])
    page.fill('input#password', user['password'])
    page.click('button[type=submit]')
    page.wait_for_selector('#successMessage')
    token = page.evaluate("localStorage.getItem('access_token')")
    assert token is not None and len(token) > 0
    page.close()


def test_login_wrong_password_shows_server_error(browser_context, fastapi_server):
    import requests
    user = {
        "first_name": "Fail",
        "last_name": "Login",
        "email": unique_email('fail.login'),
        "username": unique_username('fail_login_user'),
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }
    reg = requests.post(fastapi_server + 'auth/register', json=user)
    assert reg.status_code == 201

    page = browser_context.new_page()
    page.goto(fastapi_server + "login")

    page.fill('input#username', user['username'])
    page.fill('input#password', 'WrongPassword!')
    page.click('button[type=submit]')

    page.wait_for_selector('#errorMessage')
    err = page.inner_text('#errorMessage')
    assert 'Invalid' in err or 'invalid' in err or 'Unauthorized' in err
    page.close()
