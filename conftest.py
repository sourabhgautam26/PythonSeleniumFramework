import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions


# -------------------------------
# Add CLI options (browser/env/headless)
# -------------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser name: chrome or firefox"
    )
    parser.addoption(
        "--env",
        action="store",
        default="qa",
        help="Environment: dev/qa/stage/prod"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        help="Run tests in headless mode"
    )


# -------------------------------
# Environment configuration (simple for now)
# Later we will move this to YAML
# -------------------------------
def load_env(env):
    env_data = {
        "dev":  {"base_url": "https://www.saucedemo.com"},
        "qa":   {"base_url": "https://www.saucedemo.com"},
        "stage":{"base_url": "https://www.saucedemo.com"},
        "prod": {"base_url": "https://www.saucedemo.com"}
    }
    return env_data.get(env, env_data["qa"])


# -------------------------------
# Driver Fixture (Enterprise-Ready)
# -------------------------------
@pytest.fixture
def driver(request):
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")

    driver = None

    if browser.lower() == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(options=options)

    elif browser.lower() == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        driver = webdriver.Firefox(options=options)

    else:
        raise ValueError("❌ Supported browsers: chrome, firefox")

    driver.implicitly_wait(5)
    driver.maximize_window()

    yield driver
    driver.quit()


# -------------------------------
# Config Fixture (returns base_url etc.)
# -------------------------------
@pytest.fixture(scope="session")
def config(pytestconfig):
    env = pytestconfig.getoption("--env")
    return load_env(env)


# -------------------------------
# Screenshot on failure
# -------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):
    outcome = yield
    result = outcome.get_result()

    if result.when == "call" and result.failed:
        driver = item.funcargs.get("driver")
        if driver:
            driver.save_screenshot(f"{item.name}.png")
