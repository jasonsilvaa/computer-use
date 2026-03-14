import re
import time
from google import genai
from google.genai import types

from browser import SCREEN_HEIGHT, SCREEN_WIDTH

MODEL = "gemini-2.5-computer-use-preview-10-2025"
MAX_RETRIES_429 = 3
DEFAULT_RETRY_DELAY = 20


def _denorm_x(x, width=SCREEN_WIDTH):
    return int(float(x) / 1000 * width)


def _denorm_y(y, height=SCREEN_HEIGHT):
    return int(float(y) / 1000 * height)


def _get_function_calls_from_response(response):
    calls = []
    if not response.candidates:
        return calls
    content = response.candidates[0].content
    parts = getattr(content, "parts", None) or []
    for part in parts:
        fc = getattr(part, "function_call", None)
        if fc:
            calls.append(fc)
    return calls


def _get_name_and_args(call):
    name = getattr(call, "name", None) or (call.get("name") if isinstance(call, dict) else None)
    args = getattr(call, "args", None) or (call.get("args") if isinstance(call, dict) else {}) or {}
    return name, dict(args)


def _execute_one_action(computer, name, args):
    args = dict(args)
    args.pop("safety_decision", None)
    try:
        if name == "open_web_browser":
            pass
        elif name == "click_at":
            x = _denorm_x(args.get("x", 0))
            y = _denorm_y(args.get("y", 0))
            computer.click_at(x, y)
        elif name == "hover_at":
            x = _denorm_x(args.get("x", 0))
            y = _denorm_y(args.get("y", 0))
            computer.hover_at(x, y)
        elif name == "type_text_at":
            x = _denorm_x(args.get("x", 0))
            y = _denorm_y(args.get("y", 0))
            text = args.get("text", "")
            press_enter = args.get("press_enter", True)
            clear_before = args.get("clear_before_typing", True)
            computer.type_text_at(x, y, text, press_enter=press_enter, clear_before_typing=clear_before)
        elif name == "scroll_document":
            computer.scroll_document(args.get("direction", "down"))
        elif name == "scroll_at":
            x = _denorm_x(args.get("x", 500))
            y = _denorm_y(args.get("y", 500))
            computer.scroll_at(x, y, args.get("direction", "down"), args.get("magnitude", 800))
        elif name == "navigate":
            url = args.get("url", "")
            if url and not url.startswith(("http://", "https://")):
                url = "https://" + url
            if url:
                computer.navigate(url)
        elif name == "go_back":
            computer.go_back()
        elif name == "go_forward":
            computer.go_forward()
        elif name == "key_combination":
            computer.key_combination(args.get("keys", "Enter"))
        elif name == "wait_5_seconds":
            computer.wait_5_seconds()
        elif name == "search":
            computer.navigate("https://www.google.com")
        return {}
    except Exception as e:
        return {"error": str(e)}


class ComputerUseAgent:
    def __init__(self, computer):
        self.client = genai.Client()
        self.computer = computer
        self.config = types.GenerateContentConfig(
            tools=[
                types.Tool(
                    computer_use=types.ComputerUse(
                        environment=types.Environment.ENVIRONMENT_BROWSER
                    )
                )
            ]
        )

    def run(self, goal, max_steps=20):
        initial_screenshot = self.computer.screenshot()
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part(text=goal),
                    types.Part.from_bytes(data=initial_screenshot, mime_type="image/png"),
                ],
            )
        ]

        for step in range(max_steps):
            last_error = None
            for attempt in range(MAX_RETRIES_429):
                try:
                    response = self.client.models.generate_content(
                        model=MODEL,
                        contents=contents,
                        config=self.config,
                    )
                    break
                except Exception as e:
                    last_error = e
                    if getattr(e, "code", None) != 429 and "429" not in str(e) and "RESOURCE_EXHAUSTED" not in str(e):
                        raise
                    if attempt == MAX_RETRIES_429 - 1:
                        raise
                    match = re.search(r"retry in (\d+(?:\.\d+)?)\s*s", str(e), re.I)
                    delay = float(match.group(1)) if match else DEFAULT_RETRY_DELAY
                    time.sleep(delay)
            else:
                if last_error:
                    raise last_error

            candidate = response.candidates[0]
            contents.append(candidate.content)

            parts = getattr(candidate.content, "parts", None) or []
            has_function_calls = any(getattr(p, "function_call", None) for p in parts)
            if not has_function_calls:
                break

            calls = _get_function_calls_from_response(response)
            results = []
            for call in calls:
                name, args = _get_name_and_args(call)
                if not name:
                    continue
                result = _execute_one_action(self.computer, name, args)
                results.append((name, result))
                time.sleep(0.5)

            if not results:
                break

            time.sleep(1)
            new_screenshot = self.computer.screenshot()
            current_url = self.computer.page.url

            function_responses = [
                types.FunctionResponse(
                    name=name,
                    response={"url": current_url, **result},
                    parts=[
                        types.FunctionResponsePart.from_bytes(
                            data=new_screenshot, mime_type="image/png"
                        )
                    ],
                )
                for name, result in results
            ]

            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part(function_response=fr) for fr in function_responses
                    ],
                )
            )
            time.sleep(1)
