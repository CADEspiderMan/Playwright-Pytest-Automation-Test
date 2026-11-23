import pytest
import requests
from playwright.sync_api import expect

# =======================================================
# 📦 模块一：UI 自动化 (严格遵守 PO 设计模式)
# 目标网站：https://www.saucedemo.com/
# =======================================================

class LoginPage:
    """页面层：登录页"""

    def __init__(self, page):
        self.page = page
        self.url = "https://www.saucedemo.com/"
        # 【TODO 1：请补全登录页的三个核心元素的定位 (ID定位)】
        self.username = self.page.locator("#user-name")
        self.password = self.page.locator("#password")
        self.login_btn = self.page.locator("#login-button")

    def login(self, user, pwd):
        """业务动作：执行登录"""
        self.page.goto(self.url)
        self.username.fill(user)
        self.password.fill(pwd)
        self.login_btn.click()


class CartPage:
    """页面层：购物车与结算页"""

    def __init__(self, page):
        self.page = page
        # 我们假设直接在列表页点击某个商品的加购按钮
        self.add_to_cart_btn = self.page.locator("#add-to-cart-sauce-labs-backpack")
        self.cart_icon = self.page.locator(".shopping_cart_link")
        self.checkout_btn = self.page.locator("#checkout")

    def buy_item(self):
        """业务动作：加购并进入结算"""
        self.add_to_cart_btn.click()
        self.cart_icon.click()
        # 【TODO 3：请写代码点击 Checkout 按钮】
        # 请在这里写代码...
        self.checkout_btn.click()


def test_ui_ecommerce_flow(page):
    """
    测试层：UI 核心链路测试
    """
    print("\n▶️ 开始执行 UI 全链路测试...")

    # 1. 实例化页面对象
    login_page = LoginPage(page)
    cart_page = CartPage(page)

    # 2. 执行业务流程
    login_page.login("standard_user", "secret_sauce")
    cart_page.buy_item()

    # 3. 智能断言
    print("⏳ 正在进行智能断言...")
    # 【TODO 4：请使用 expect 断言，验证页面中是否出现了 "Checkout: Your Information" 这个标题文本】
    title_element = page.locator(".title")
    # 请在这里写 expect 断言代码...
    expect(title_element).to_have_text("Checkout: Your Information")


# =======================================================
# 🔌 模块二：API 自动化与 Mock 技术
# 目标：测试一个带有 Token 鉴权，且依赖第三方支付的后台接口
# =======================================================

@pytest.fixture
def auth_token():
    """Fixture：模拟获取前置登录 Token"""
    print("\n[Fixture] 获取到了系统 Token")
    yield "Bearer super_secure_token_2026"


def test_api_payment_process(requests_mock, auth_token):
    """
    测试层：API 支付链路与 Mock 拦截
    """
    print("\n▶️ 开始执行 API 支付链路测试...")

    # 1. 布置假基站 (Mock 第三方微信支付接口)
    wechat_pay_url = "https://api.weixin.qq.com/pay"

    # 【TODO 5：请使用 requests_mock 拦截上面的 POST 请求】
    # 要求它强制返回 status_code=200, 并且 json 返回 {"status": "SUCCESS"}
    # 请在这里写代码...
    res = requests_mock.post(wechat_pay_url, status_code=200, json={"status": "SUCCESS"})

    # 2. 发起真实的业务请求，并带上 Fixture 传过来的 Token
    headers = {
        "Authorization": auth_token
    }
    # 触发请求（假装我们的系统底层调用了微信支付）
    res = requests.post(wechat_pay_url, headers=headers)

    # 3. 解析与断言
    # 【TODO 6：将响应转为 json 字典，并断言其 "status" 字段是否等于 "SUCCESS"】
    # 请在这里写代码...
    res_dict = res.json()
    assert res_dict["status"] == "SUCCESS", "接口状态未返回 SUCCESS"

    print("✅ API 与 Mock 测试完美通过！")