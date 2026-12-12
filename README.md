<div align="center">

<a href="https://github.com/Sovra-AI/SovraHarness"><img src="https://raw.githubusercontent.com/Sovra-AI/SovraHarness/main/crates/sovra-ui/assets/branding/sovra-logo.svg" alt="Sovra logo" width="72"></a>

<h1>Sovra for Chrome</h1>

<p><strong>Let Sovra read and work on the web page you choose.<br>Every click and every word it types waits for your approval in Chrome's side panel.</strong></p>

<p>
  <a href="https://github.com/Sovra-AI/SovraChrome/actions/workflows/test.yml"><img alt="Tests" src="https://github.com/Sovra-AI/SovraChrome/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Chrome 116 or newer" src="https://img.shields.io/badge/Chrome-116%2B-4285F4?logo=googlechrome&logoColor=white">
  <img alt="Linux and macOS" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS-555">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p>
  <a href="#install-from-source">Install</a> ·
  <a href="#what-sovra-can-do-on-a-page">What it can do</a> ·
  <a href="#sharing-and-privacy">Privacy</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="docs/research.md">Design notes</a>
</p>

<img src="docs/images/review-action.png" alt="Chrome with a library page open and the Sovra side panel asking to replace the text in Search titles with botany, with Allow once and Decline buttons" width="860">

<p><sub>Sovra asked to type “botany” into the page's search box. Nothing changes until you press <b>Allow once</b>.</sub></p>

</div>

## How it works

<table>
  <tr>
    <td width="33%" valign="top"><b>1. Share one page</b><br>Open the side panel on a tab and press <b>Share this page</b>. Only that page is shared, and only until you stop.</td>
    <td width="33%" valign="top"><b>2. Ask Sovra</b><br>In <a href="https://github.com/Sovra-AI/SovraHarness">Sovra Harness</a>, ask <i>“What can I do on this page?”</i> or <i>“Enter botany in the search field.”</i></td>
    <td width="33%" valign="top"><b>3. Review each action</b><br>Reading and scrolling happen straight away. A click or a text entry shows in the panel first: <b>Allow once</b> or <b>Decline</b>.</td>
  </tr>
</table>

## Install from source

You need desktop Chrome 116 or newer on Linux or macOS, Sovra Harness with
**Connections → MCP servers**, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).
Windows packaging is a future milestone.

1. Clone the project into a folder you intend to keep, install it, and register the
   companion for your Chrome:

   ```sh
   git clone https://github.com/Sovra-AI/SovraChrome.git
   cd SovraChrome
   uv sync --frozen --no-dev
   .venv/bin/python bridge/install.py
   ```

   For Chromium, add `--browser chromium`. The installer prints a JSON settings object
   with the exact local paths.

2. In Sovra, open **Connections → Add MCP server → Paste settings** and paste that JSON.
   Choose **Run it** after reviewing the program. The connection should list four tools.

3. Visit `chrome://extensions`, turn on **Developer mode**, choose **Load unpacked**, and
   select the cloned **extension** folder.

4. Open an ordinary web page, click **Sovra for Chrome** in the extensions menu or
   toolbar, then choose **Share this page**. The panel shows the shared address when
   connected.

## What Sovra can do on a page

<table>
  <tr><th align="left">Tool</th><th align="left">What it does</th><th align="left">Asks first?</th></tr>
  <tr><td><code>page_snapshot()</code></td><td>Returns the title, address, an excerpt of the text on screen, and up to 36 visible, labeled controls.</td><td>No</td></tr>
  <tr><td><code>page_scroll(direction)</code></td><td>Scrolls up or down by 85% of the window.</td><td>No</td></tr>
  <tr><td><code>page_click(ref)</code></td><td>Clicks one link or button. The panel shows where a link goes.</td><td><b>Yes</b></td></tr>
  <tr><td><code>page_fill(ref, text)</code></td><td>Replaces the text in a text box, search box or text area, up to 2,000 characters.</td><td><b>Yes</b></td></tr>
</table>

<details>
<summary><b>Current coverage and limits</b></summary>

References belong to the latest snapshot. After a scroll or accepted edit, take another
snapshot. The starter supports the top document's ordinary HTML controls. Embedded
frames, shadow-root controls, file inputs and password inputs are outside its current
coverage. Sites that require trusted keyboard or pointer events may ignore DOM events.

</details>

## Sharing and privacy

- **One page at a time.** **Stop sharing**, closing the panel, changing tabs within its
  window, or navigating ends the session. After an approved link opens a new page, share
  the destination to continue.
- **Local first.** Snapshots go to the Sovra Harness process on your computer. Your Harness
  settings decide which model receives them and how chat history is stored. A visible page
  can contain sensitive information.
- **Nothing kept.** The bridge keeps its live connection and control references in memory.
  It has no telemetry and no browsing-history store. It talks to Chrome over a local Unix
  socket.

If the connection drops during an action, look at the page before retrying.

## Troubleshooting

<table>
  <tr><th align="left">Symptom</th><th align="left">What to check</th></tr>
  <tr><td>The panel asks you to click the toolbar icon</td><td>Open the extension from the toolbar on the HTTP(S) tab you want. Chrome restricts its own pages and the Chrome Web Store.</td></tr>
  <tr><td>Chrome cannot reach the host</td><td>Rerun the installer with the Python interpreter in the project environment and the browser you actually use. Reload the unpacked extension after editing its manifest.</td></tr>
  <tr><td>Chrome asks you to start the connection</td><td>Check for <b>Connected</b> and four tools in Sovra. After moving the checkout, rerun the installer and import the new program paths.</td></tr>
  <tr><td>Another page or server is connected</td><td>Stop sharing in the other panel or pause the duplicate MCP connection. Start one connection for the OS account.</td></tr>
</table>

<details>
<summary><b>Remove it</b></summary>

Remove its connection in Sovra and its extension in Chrome. Delete `ai.sovra.chrome.json`
and `ai.sovra.chrome-host` from the browser's per-user `NativeMessagingHosts` directory
([Chrome host locations](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging#native-messaging-host-location)).

</details>

## Development

Edit the files in `extension/` and reload the extension at `chrome://extensions`. Restart
its connection in Sovra after changing `bridge/`. [Design and research](docs/research.md)
explains the transport choice, permission model, session lifetime and distribution
tradeoffs.

The browser test uses a temporary Chrome for Testing profile and per-test native host
registration. On macOS, run the last command without `xvfb-run -a`.

```sh
uv sync --frozen
.venv/bin/python -m unittest discover -s tests
.venv/bin/playwright install chromium
xvfb-run -a .venv/bin/python tests/browser.py
```

## License

[MIT](LICENSE).
