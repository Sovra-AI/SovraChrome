"""Exercise the actual toolbar action, side panel, native host and stdio MCP connection in Chrome for Testing."""
import asyncio
from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {"page_snapshot", "page_click", "page_fill", "page_scroll", "page_open", "page_stop"}
FIXTURE = """
<!doctype html><title>Library search</title>
<label>Search titles <input type="search" value="private-draft"></label>
<label>Notes <textarea>private-note</textarea></label>
<a href="/next">Open reading list</a><a href="http://[">Malformed address</a>
<input aria-label="Password" type="password" value="secret-value">
<input autocomplete="cc-number" aria-label="Card number" value="4242-secret">
<button onclick="this.dataset.done='yes'">Apply filter</button>
<p>Reading room</p><p hidden>hidden-sentinel</p><div style="height:160vh"></div><p>Lower shelf</p>
"""
NEXT_PAGE = "<!doctype html><title>Reading list</title><p>Botany shelf</p>"


@asynccontextmanager
async def mcp_tools(settings, env):
    process = settings["mcpServers"]["Sovra Chrome"]
    server = StdioServerParameters(**process, env=env)
    async with stdio_client(server) as streams, ClientSession(*streams) as session:
        await session.initialize()
        assert {tool.name for tool in (await session.list_tools()).tools} == TOOLS

        async def call(tool, **args):
            result = await session.call_tool(tool, args)
            return {"error": result.content[0].text} if result.isError else json.loads(result.content[0].text)

        yield call


class Panel:
    """Drive the side panel target that Chrome owns outside Playwright's tab list."""

    def __init__(self, cdp, session):
        self.cdp = cdp
        self.session = session
        self.calls = {}
        self.sequence = 0
        cdp.on("Target.receivedMessageFromTarget", self.received)

    def received(self, event):
        if event["sessionId"] == self.session:
            reply = json.loads(event["message"])
            if reply.get("id") in self.calls:
                self.calls.pop(reply["id"]).set_result(reply)

    async def evaluate(self, expression):
        self.sequence += 1
        seq = self.sequence
        future = asyncio.get_running_loop().create_future()
        self.calls[seq] = future
        await self.cdp.send("Target.sendMessageToTarget", {"sessionId": self.session, "message": json.dumps({
            "id": seq, "method": "Runtime.evaluate", "params": {"expression": expression, "returnByValue": True}
        })})
        reply = await asyncio.wait_for(future, 5)
        assert "error" not in reply and "exceptionDetails" not in reply["result"], reply
        return reply["result"]["result"].get("value")

    async def click(self, element):
        await self.evaluate(f"document.getElementById('{element}').click()")

    async def wait(self, expression):
        async with asyncio.timeout(8):
            while not await self.evaluate(expression):
                await asyncio.sleep(0.05)


async def open_panel(ctx, page):
    worker_path = "/worker.js"
    worker = next((w for w in ctx.service_workers if w.url.endswith(worker_path)), None)
    if not worker:
        worker = await ctx.wait_for_event("serviceworker", predicate=lambda w: w.url.endswith(worker_path))
    async with asyncio.timeout(15):
        while not await worker.evaluate("chrome.action.onClicked.hasListeners()"):
            await asyncio.sleep(0.05)
    await page.bring_to_front()
    cdp = await ctx.browser.new_browser_cdp_session()
    tabs = await cdp.send("Target.getTargets", {"filter": [{"type": "tab"}]})
    tab = next(item for item in tabs["targetInfos"] if item["url"] == page.url)
    extension_id = worker.url.split("/")[2]
    await cdp.send("Extensions.triggerAction", {"id": extension_id, "targetId": tab["targetId"]})
    panel_url = f"chrome-extension://{extension_id}/panel.html"
    try:
        async with asyncio.timeout(20):
            while True:
                targets = (await cdp.send("Target.getTargets"))["targetInfos"]
                panel = next((item for item in targets if item["url"] == panel_url), None)
                if panel:
                    break
                await asyncio.sleep(0.05)
    except TimeoutError:
        contexts = await worker.evaluate("chrome.runtime.getContexts({}).then(a => a.map(c => [c.contextType,c.documentUrl]))")
        raise AssertionError(f"Panel failed to open. Targets: {[(t['type'], t['url']) for t in targets]}; contexts: {contexts}") from None
    session = await cdp.send("Target.attachToTarget", {"targetId": panel["targetId"]})
    driver = Panel(cdp, session["sessionId"])
    await driver.wait("document.readyState === 'complete'")
    return driver


def visible_launch():
    spec = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e",
         "import {userLaunch} from './extension/launch.js'; process.stdout.write(JSON.stringify(userLaunch()))"],
        cwd=ROOT, text=True))
    assert spec == {
        "browser": "Google Chrome",
        "visible": True,
        "headless": False,
        "openSourceFallback": False,
    }, spec
    return spec


async def exercise(ctx, call):
    page = ctx.pages[0]

    async def fulfill(route):
        url = route.request.url
        body = NEXT_PAGE if url.rstrip("/").endswith("/next") else FIXTURE
        await route.fulfill(content_type="text/html", body=body)

    await page.route("https://library.test/**", fulfill)
    await page.goto("https://library.test/")
    assert "Start" in (await call("page_snapshot"))["error"]
    panel = await open_panel(ctx, page)
    await panel.click("share")
    try:
        await panel.wait("document.getElementById('status').textContent === 'Working in Chrome'")
    except TimeoutError:
        raise AssertionError(await panel.evaluate("document.getElementById('status').textContent")) from None
    state = await call("page_snapshot")
    assert state["title"] == "Library search" and "Reading room" in state["text"], state
    dumped = json.dumps(state)
    for private in ["secret-value", "private-draft", "private-note", "hidden-sentinel", "Password", "4242-secret"]:
        assert private not in dumped, private
    assert all(control.get("label") != "Malformed address" for control in state["controls"])
    labels = {control.get("label"): control for control in state["controls"] if control.get("label")}
    blocked = [control for control in state["controls"] if control["kind"] == "blocked"]
    assert {item["reason"] for item in blocked} == {"password", "payment"}, blocked

    async def refused(reason):
        ref = next(item["ref"] for item in blocked if item["reason"] == reason)
        result = await call("page_fill", ref=ref, text="should-not-land")
        assert "error" in result and "will not" in result["error"], result

    await refused("password")
    await refused("payment")
    assert await page.get_by_label("Password").input_value() == "secret-value"
    assert await page.get_by_label("Card number").input_value() == "4242-secret"

    field = page.get_by_role("searchbox")
    assert (await call("page_fill", ref=labels["Search titles"]["ref"], text="Botany"))["applied"]
    assert await field.input_value() == "Botany"
    state = await call("page_snapshot")
    button_ref = next(item["ref"] for item in state["controls"] if item["kind"] == "button")
    assert (await call("page_click", ref=button_ref))["applied"]
    assert await page.get_by_role("button", name="Apply filter").get_attribute("data-done") == "yes"
    assert (await call("page_scroll", direction="down"))["moved"]
    assert await page.evaluate("scrollY") > 0
    await call("page_scroll", direction="up")
    state = await call("page_snapshot")
    link = next(item for item in state["controls"] if item["kind"] == "link")
    await page.get_by_role("link", name="Open reading list").evaluate("(link) => link.href = '/changed'")
    assert "error" in await call("page_click", ref=link["ref"])
    assert page.url == "https://library.test/"
    state = await call("page_snapshot")
    link = next(item for item in state["controls"] if item["kind"] == "link")
    await page.get_by_role("link", name="Open reading list").evaluate("(link) => { link.href = '/next'; }")
    # The snapshot still names the old destination, so the click is refused until a fresh snapshot.
    assert "error" in await call("page_click", ref=link["ref"])
    state = await call("page_snapshot")
    link = next(item for item in state["controls"] if item["kind"] == "link")
    clicked = await call("page_click", ref=link["ref"])
    assert clicked.get("applied") is True or clicked.get("navigated") is True, clicked
    await page.wait_for_url("https://library.test/next")
    await panel.wait("document.getElementById('status').textContent === 'Working in Chrome'")
    state = await call("page_snapshot")
    assert "Botany shelf" in state["text"], state
    assert (await call("page_stop"))["stopped"] is True
    await panel.wait("!document.getElementById('share').hidden")
    assert "error" in await call("page_snapshot")


async def run(directory, client=mcp_tools):
    config = directory / "config"
    profile = directory / "profile"
    env = {**os.environ, "XDG_CONFIG_HOME": str(config), "SOVRA_CHROME_RUNTIME_DIR": str(directory / "run")}
    settings = json.loads(subprocess.check_output(
        [sys.executable, ROOT / "bridge/install.py", "--browser-config-dir", profile], env=env))
    async with client(settings, env) as call, async_playwright() as playwright:
        extension = ROOT / "extension"
        spec = visible_launch()
        ctx = await playwright.chromium.launch_persistent_context(
            profile, channel="chromium", headless=spec["headless"], env=env,
            args=["--enable-unsafe-extension-debugging", f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
        try:
            await exercise(ctx, call)
        finally:
            await ctx.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        asyncio.run(run(Path(temp)))
    print("Passed: visible window, open, type, follow, read, password and payment refused, stop.")
