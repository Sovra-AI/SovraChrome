<div align="center">

<a href="https://github.com/Sovra-AI/SovraHarness"><img src="https://raw.githubusercontent.com/Sovra-AI/SovraHarness/main/crates/sovra-ui/assets/branding/sovra-logo.svg" alt="Sovra logo" width="72"></a>

<h1>Sovra for Chrome</h1>

<p><strong>Let Sovra open sites, follow links and read the pages in a Chrome window you can see.<br>One setup in Sovra. Press Stop when you want it to end.</strong></p>

<p>
  <a href="https://github.com/Sovra-AI/SovraChrome/actions/workflows/test.yml"><img alt="Tests" src="https://github.com/Sovra-AI/SovraChrome/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Chrome 116 or newer" src="https://img.shields.io/badge/Chrome-116%2B-4285F4?logo=googlechrome&logoColor=white">
  <img alt="Linux and macOS" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS-555">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p>
  <a href="#install">Install</a> ·
  <a href="#what-sovra-can-do-on-a-page">What it can do</a> ·
  <a href="#sharing-and-privacy">Privacy</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="docs/research.md">Design notes</a>
</p>

<img src="docs/images/review-action.png" alt="Chrome with a library page open and the Sovra side panel showing the task running, with a Stop button" width="860">

<p><sub>Sovra types in the search box and follows the result in the Chrome window you are watching. Press <b>Stop</b> to end it.</sub></p>

</div>

## How it works

<table>
  <tr>
    <td width="33%" valign="top"><b>1. Set up once</b><br>In Sovra, open <b>Skills</b> and press <b>Set up Chrome</b>. Sovra connects what it can and opens the one Chrome page that still needs you.</td>
    <td width="33%" valign="top"><b>2. Ask in plain words</b><br>Try <i>“Open the library website, search for botany, and tell me what the first result says.”</i> Sovra uses Chrome for that kind of task.</td>
    <td width="33%" valign="top"><b>3. Watch, then stop</b><br>The same Chrome window opens the page, types in ordinary boxes and follows links. Press <b>Stop</b> to end it. Passwords and card numbers stay yours.</td>
  </tr>
</table>

## Install

You need [Sovra Harness](https://github.com/Sovra-AI/SovraHarness) and Google Chrome on this computer.
A short fact, such as the weather, can still use Sovra's built-in search. A task that opens a site,
follows links or reads several pages uses this helper.

1. Open Sovra.
2. Open **Skills** and press **Set up Chrome**, or type `/browse-the-web`.
3. Sovra prepares the helper and opens the exact page still needed:
   - If Chrome is missing, it opens the Chrome download page. Install Chrome, then press **Set up Chrome** again.
   - If Chrome still has to confirm the helper, it opens that Chrome page and the helper folder. Finish the one confirmation Chrome shows, then press **Set up Chrome** again.
   - If only the connection on this computer is missing, Sovra writes it when you press the button.
4. Ask Sovra to open a site. The Chrome window stays visible. Press **Stop** in that window when you are done.

If a step fails, press **Set up Chrome** again. Sovra repeats the one step that is still missing.

## What Sovra can do on a page

<table>
  <tr><th align="left">Tool</th><th align="left">What it does</th><th align="left">Asks again?</th></tr>
  <tr><td><code>page_open(url)</code></td><td>Opens a web page in the same visible Chrome window. The task continues there.</td><td>No</td></tr>
  <tr><td><code>page_snapshot()</code></td><td>Returns the title, address, an excerpt of the text on screen, and up to 36 visible controls.</td><td>No</td></tr>
  <tr><td><code>page_scroll(direction)</code></td><td>Scrolls up or down by 85% of the window.</td><td>No</td></tr>
  <tr><td><code>page_click(ref)</code></td><td>Clicks one link or button from the latest snapshot.</td><td>No</td></tr>
  <tr><td><code>page_fill(ref, text)</code></td><td>Types into an ordinary text box or search box. Refuses a password or payment field and says why.</td><td>No</td></tr>
  <tr><td><code>page_stop()</code></td><td>Ends the task. The window stays open.</td><td>No</td></tr>
</table>

<details>
<summary><b>Current coverage and limits</b></summary>

References belong to the latest snapshot. After a scroll or a click that opens a new page,
take another snapshot. The helper uses the top document's ordinary HTML controls. Embedded
frames, shadow-root controls and file inputs are outside its current coverage. Password
and payment fields are refused on purpose. Sites that require trusted keyboard or pointer
events may ignore DOM events.

</details>

## Privacy

- **One task at a time.** Press **Stop**, close the panel, or switch tabs in that window to end it. Opening another page in the same tab does not end the task.
- **Local first.** What the page says goes to Sovra on your computer. Your Sovra settings decide which model receives it. A visible page can contain sensitive information.
- **Nothing kept.** The connection keeps the live page and control references in memory only. It has no telemetry and no browsing-history store.

If the connection drops during an action, look at the page before retrying.

## Troubleshooting

<table>
  <tr><th align="left">Symptom</th><th align="left">What to do</th></tr>
  <tr><td>Sovra says Chrome is missing</td><td>Press <b>Set up Chrome</b>. Install Chrome from the page that opens, then press it again.</td></tr>
  <tr><td>Chrome asks you to confirm the helper</td><td>Finish the confirmation on the page Sovra opened, using the folder it opened, then press <b>Set up Chrome</b> again.</td></tr>
  <tr><td>The panel says it cannot reach Sovra</td><td>Open Sovra and press <b>Set up Chrome</b>, then press <b>Start</b> on the page you want.</td></tr>
  <tr><td>Another task is already running</td><td>Press <b>Stop</b> in the other Chrome window, then start again.</td></tr>
</table>

<details>
<summary><b>Remove it</b></summary>

Remove its connection in Sovra and its extension in Chrome. Delete `ai.sovra.chrome.json`
and `ai.sovra.chrome-host` from the browser's per-user `NativeMessagingHosts` directory
([Chrome host locations](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging#native-messaging-host-location)).

</details>

## Development

People changing this repository edit `extension/` and `bridge/`, then reload the helper in Chrome.
[Design and research](docs/research.md) explains the transport. The checks are in
`.github/workflows/test.yml`. They are not the way to install the helper.

## License

[MIT](LICENSE).
