from playwright.sync_api import sync_playwright

SCREEN_WIDTH = 1440
SCREEN_HEIGHT = 900


class PlaywrightComputer:
    def __init__(self, initial_url=None):
        self.p = sync_playwright().start()
        self.browser = self.p.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        self.page.set_viewport_size({"width": SCREEN_WIDTH, "height": SCREEN_HEIGHT})

        if initial_url:
            self.page.goto(initial_url, wait_until="domcontentloaded", timeout=30000)
            self.page.wait_for_timeout(1500)

    def screenshot(self):
        return self.page.screenshot(type="png")

    def click_at(self, x, y):
        self.page.mouse.click(x, y)

    def hover_at(self, x, y):
        self.page.mouse.move(x, y)

    def type_text_at(self, x, y, text, press_enter=True, clear_before_typing=True):
        self.page.mouse.click(x, y)
        if clear_before_typing:
            self.page.keyboard.press("Meta+a")
            self.page.keyboard.press("Backspace")
        self.page.keyboard.type(text, delay=50)
        if press_enter:
            self.page.keyboard.press("Enter")

    def scroll_document(self, direction):
        dx, dy = 0, 0
        if direction == "down":
            dy = 400
        elif direction == "up":
            dy = -400
        elif direction == "right":
            dx = 400
        elif direction == "left":
            dx = -400
        self.page.mouse.wheel(dx, dy)

    def scroll_at(self, x, y, direction, magnitude=800):
        self.page.mouse.move(x, y)
        dx, dy = 0, 0
        delta = int(magnitude * 0.4)
        if direction == "down":
            dy = delta
        elif direction == "up":
            dy = -delta
        elif direction == "right":
            dx = delta
        elif direction == "left":
            dx = -delta
        self.page.mouse.wheel(dx, dy)

    def navigate(self, url):
        self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
        self.page.wait_for_timeout(1000)

    def go_back(self):
        self.page.go_back(wait_until="domcontentloaded")
        self.page.wait_for_timeout(500)

    def go_forward(self):
        self.page.go_forward(wait_until="domcontentloaded")
        self.page.wait_for_timeout(500)

    def key_combination(self, keys):
        self.page.keyboard.press(keys)

    def wait_5_seconds(self):
        self.page.wait_for_timeout(5000)

    def close(self):
        self.browser.close()
        self.p.stop()
