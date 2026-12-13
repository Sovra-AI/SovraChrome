import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import {navigationEffect, userLaunch} from "../extension/launch.js";

const launch = userLaunch();
assert.deepEqual(launch, {
  browser: "Google Chrome",
  visible: true,
  headless: false,
  openSourceFallback: false,
});
assert.equal(navigationEffect({tabId: 7}, 7, {status: "loading"}), "wait");
assert.equal(navigationEffect({tabId: 7}, 7, {url: "https://library.test/next"}), "wait");
assert.equal(navigationEffect({tabId: 7}, 7, {status: "complete"}), "rebind");
assert.equal(navigationEffect({tabId: 7}, 8, {status: "complete"}), "ignore");
assert.equal(navigationEffect(null, 7, {status: "complete"}), "ignore");

let cryptoSeq = 0;
const html = fs.readFileSync(new URL("../extension/page.js", import.meta.url), "utf8");
const sandbox = {
  HTMLInputElement: class HTMLInputElement {},
  HTMLAnchorElement: class HTMLAnchorElement {},
  HTMLButtonElement: class HTMLButtonElement {},
  HTMLTextAreaElement: class HTMLTextAreaElement {},
  NodeFilter: {SHOW_TEXT: 4},
  crypto: {randomUUID: () => `ref-${cryptoSeq += 1}`},
  Map,
  Symbol,
  JSON,
  String,
  Array,
  Event: class Event { constructor(type) { this.type = type; } },
  getComputedStyle: () => ({visibility: "visible"}),
  innerWidth: 800,
  innerHeight: 600,
  scrollY: 0,
};
sandbox.globalThis = sandbox;
sandbox.window = sandbox;
const elements = [];
function element(Ctor, fields) {
  const el = Object.assign(new Ctor(), {
    isConnected: true,
    autocomplete: "",
    name: "",
    id: "",
    type: "",
    value: "",
    readOnly: false,
    title: "",
    placeholder: "",
    labels: [],
    ...fields,
  });
  el.getAttribute = (name) => (name === "aria-label" ? el.ariaLabel : el[name]) ?? null;
  el.hasAttribute = (name) => name === "href" ? Boolean(el.href) : el.getAttribute(name) != null;
  el.matches = () => false;
  el.closest = () => null;
  el.checkVisibility = () => true;
  el.getBoundingClientRect = () => ({left: 10, top: 10, right: 80, bottom: 30, width: 70, height: 20});
  el.getClientRects = () => [el.getBoundingClientRect()];
  el.contains = (node) => node === el;
  el.dispatchEvent = () => {};
  el.click = () => { el.clicked = true; };
  elements.push(el);
  return el;
}
const search = element(sandbox.HTMLInputElement, {type: "search", ariaLabel: "Search titles", value: "private-draft"});
const password = element(sandbox.HTMLInputElement, {type: "password", ariaLabel: "Password", value: "secret-value"});
const card = element(sandbox.HTMLInputElement, {type: "text", autocomplete: "cc-number", ariaLabel: "Card number", value: "4242-secret"});
const link = element(sandbox.HTMLAnchorElement, {href: "https://library.test/next", protocol: "https:", ariaLabel: "Open reading list"});
sandbox.document = {
  title: "Library search",
  body: {},
  documentElement: {},
  querySelectorAll: () => elements,
  createTreeWalker: () => ({nextNode: () => null}),
  createRange: () => ({selectNodeContents() {}, getBoundingClientRect: () => ({width: 0, height: 0, top: 0, left: 0, right: 0, bottom: 0})}),
  elementFromPoint: () => search,
};
sandbox.location = {protocol: "https:", href: "https://library.test/", origin: "https://library.test"};
vm.createContext(sandbox);
vm.runInContext(html, sandbox);

assert.match(sandbox.sovraBlockReason(password), /password/i);
assert.match(sandbox.sovraBlockReason(card), /payment/i);
assert.equal(sandbox.sovraBlockReason(search), null);

const token = "task";
assert.equal(sandbox.sovraPageCommand(token, {action: "share"}).origin, "https://library.test");
const snap = sandbox.sovraPageCommand(token, {action: "snapshot"});
assert.equal(snap.title, "Library search");
const dumped = JSON.stringify(snap);
assert.equal(dumped.includes("secret-value"), false);
assert.equal(dumped.includes("4242-secret"), false);
assert.equal(dumped.includes("Password"), false);
const reasons = Object.fromEntries(snap.controls.filter(item => item.kind === "blocked").map(item => [item.reason, item.ref]));
const passwordResult = sandbox.sovraPageCommand(token, {action: "fill", ref: reasons.password, text: "nope"});
const paymentResult = sandbox.sovraPageCommand(token, {action: "fill", ref: reasons.payment, text: "nope"});
assert.match(passwordResult.error, /password/i);
assert.match(paymentResult.error, /payment/i);
assert.equal(password.value, "secret-value");
assert.equal(card.value, "4242-secret");
const field = snap.controls.find(item => item.label === "Search titles");
assert.equal(sandbox.sovraPageCommand(token, {action: "fill", ref: field.ref, text: "Botany"}).applied, true);
assert.equal(search.value, "Botany");
console.log("page rules passed");
