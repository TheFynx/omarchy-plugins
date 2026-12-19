const test = require("node:test")
const assert = require("node:assert/strict")
const { readFileSync } = require("node:fs")
const { join } = require("node:path")
const vm = require("node:vm")

// Model.js is a QML JS library: the .pragma directive is QML syntax, not
// JavaScript, so strip it before evaluating in Node.
const source = readFileSync(join(__dirname, "..", "Model.js"), "utf8")
  .replace(/^\.pragma library\s*\n/, "")
const sandbox = { module: { exports: {} }, exports: {} }
vm.runInNewContext(source, sandbox)
const Model = sandbox.module.exports

test("parses ufw.conf and defaults", () => {
  assert.equal(Model.parseEnabled("ENABLED=yes\nLOGLEVEL=low\n"), true)
  assert.equal(Model.parseEnabled("ENABLED=no\n"), false)
  assert.equal(Model.parseEnabled(""), null)
  assert.equal(Model.parseLogLevel("LOGLEVEL=medium\n"), "medium")
  const defaults = Model.parseDefaults(
    'DEFAULT_INPUT_POLICY="DROP"\nDEFAULT_OUTPUT_POLICY="ACCEPT"\nDEFAULT_FORWARD_POLICY="REJECT"\nIPV6=no\n'
  )
  assert.equal(defaults.input, "deny")
  assert.equal(defaults.output, "allow")
  assert.equal(defaults.forward, "reject")
  assert.equal(defaults.ipv6, false)
})

test("parses ufw tuples and labels rules", () => {
  const rule = Model.parseTuple(
    "### tuple ### allow tcp 22 0.0.0.0/0 any 10.0.0.0/8 in comment=737368",
    false
  )
  assert.equal(rule.action, "allow")
  assert.equal(rule.protocol, "tcp")
  assert.equal(rule.dport, "22")
  assert.equal(rule.src, "10.0.0.0/8")
  assert.equal(rule.comment, "ssh")

  const rows = Model.buildRuleRows(
    "### tuple ### allow tcp 22 0.0.0.0/0 any 10.0.0.0/8 in\n",
    "### tuple ### deny udp 53 ::/0 any ::/0 in\n"
  )
  assert.equal(rows.length, 2)
  assert.equal(rows[0].label, "22/tcp")
  assert.equal(rows[0].verb, "ALLOW IN")
  assert.equal(rows[0].detail, "from 10.0.0.0/8")
  assert.equal(rows[1].v6, true)
})

test("scores ufw states", () => {
  const score = (installed, enabled, rules, input) =>
    Model.scoreForUfw(installed, enabled, rules, { input: input || "deny" })

  assert.equal(score(false, null, 0).label, "Not installed")
  assert.equal(score(true, null, 0).label, "Unknown")
  assert.equal(score(true, false, 0).label, "Inactive")
  assert.equal(score(true, true, 1, "deny").score, 25)
  assert.equal(score(true, true, 0, "allow").score, 10)
  assert.equal(score(true, true, 1, "deny").label, "Hardened")
  assert.equal(Model.barSummary(true, true, 1), "active — 1 rule")
  assert.equal(Model.barSummary(true, true, 2), "active — 2 rules")
})
