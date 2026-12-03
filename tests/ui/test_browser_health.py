import allure
import pytest
from playwright.sync_api import expect

from data import users
from pages import CartPage, CheckoutPage, InventoryPage

pytestmark = [pytest.mark.ui, allure.feature("Browser health")]

BACKPACK = "Sauce Labs Backpack"
BOLT_SHIRT = "Sauce Labs Bolt T-Shirt"


def shop_and_check_out(login_page, user):
    """Full purchase journey: log in, change the cart, check out and finish."""
    page = login_page.page
    login_page.login_as(user)
    inventory = InventoryPage(page)
    expect(inventory.items).to_have_count(6)
    inventory.add_to_cart(BACKPACK, BOLT_SHIRT)
    inventory.sort_by("Name (Z to A)")
    inventory.go_to_cart()
    CartPage(page).checkout()
    checkout = CheckoutPage(page)
    checkout.fill_info("Ada", "Lovelace", "10001")
    checkout.finish()
    return checkout


@pytest.mark.smoke
@pytest.mark.parametrize("user", [users.STANDARD, users.VISUAL], ids=lambda u: u.username)
def test_purchase_journey_raises_no_browser_errors(login_page, browser_health, user):
    shop_and_check_out(login_page, user)

    browser_health.assert_healthy()


@pytest.mark.regression
@pytest.mark.xfail(
    strict=True,
    reason="Known defect: error_user throws JS exceptions on add to cart and checkout",
)
def test_error_user_journey_raises_no_browser_errors(login_page, browser_health):
    checkout = shop_and_check_out(login_page, users.ERROR)

    browser_health.assert_healthy()
    expect(checkout.complete_header).to_be_visible()


@pytest.mark.regression
@pytest.mark.xfail(
    strict=True,
    reason="Known defect: error_user silently fails to add some products to the cart",
)
def test_error_user_cart_badge_counts_every_product(login_page):
    login_page.login_as(users.ERROR)
    inventory = InventoryPage(login_page.page)

    inventory.add_to_cart(BACKPACK, BOLT_SHIRT)

    expect(inventory.cart_badge).to_have_text("2", timeout=2_000)
