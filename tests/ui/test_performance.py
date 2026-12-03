import allure
import pytest
from playwright.sync_api import expect

from config.settings import settings
from data import users
from pages import InventoryPage
from utils.timing import measure

pytestmark = [pytest.mark.ui, pytest.mark.perf, allure.feature("Performance budgets")]

GLITCHY = pytest.param(
    users.PERFORMANCE_GLITCH,
    id=users.PERFORMANCE_GLITCH.username,
    marks=pytest.mark.xfail(
        strict=True, reason="Known defect: performance_glitch_user adds a ~5 s delay"
    ),
)
USERS = [pytest.param(users.STANDARD, id=users.STANDARD.username), GLITCHY]

# Waits must outlast any slowdown so the budget, not a timeout, decides the result.
WAIT_MS = settings.navigation_timeout_ms


@pytest.mark.regression
@pytest.mark.parametrize("user", USERS)
def test_login_renders_catalog_within_budget(login_page, user):
    inventory = InventoryPage(login_page.page)

    with measure("Login until the catalog is visible") as timing:
        login_page.login_as(user)
        expect(inventory.items.first).to_be_visible(timeout=WAIT_MS)

    timing.assert_within(settings.action_budget_ms)


@pytest.mark.regression
@pytest.mark.parametrize("user", USERS)
def test_sorting_responds_within_budget(login_page, user):
    login_page.login_as(user)
    inventory = InventoryPage(login_page.page)
    expect(inventory.items).to_have_count(6, timeout=WAIT_MS)

    with measure("Sort by price (low to high)") as timing:
        inventory.sort_by("Price (low to high)")
        expect(inventory.item_prices.first).to_have_text("$7.99", timeout=WAIT_MS)

    timing.assert_within(settings.action_budget_ms)
