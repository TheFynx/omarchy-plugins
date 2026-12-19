const test = require("node:test")
const assert = require("node:assert/strict")
const MenuModel = require("../MenuModel.js")

test("parses JSONC menu entries and merges user overrides", () => {
  const defaults = MenuModel.parseMenuJsonc(`{
    // comment
    "items": {
      "root": { "label": "Go" },
      "system": { "label": "System", "description": "System tools" },
      "system.power": { "label": "Power", "action": "power-menu" }
    }
  }`)
  assert.equal(defaults.length, 3)

  const user = MenuModel.parseMenuJsonc(`{
    "items": {
      "system": { "label": "System tools" }
    }
  }`)
  const merged = MenuModel.mergeMenuSources(defaults, user)
  assert.equal(merged.items.system.label, "System tools")
  assert.equal(merged.items["system.power"].kind, "action")
})

test("resolves routes by id or alias and ignores app aliases", () => {
  const items = {
    root: { id: "root", parent: "", kind: "menu", aliases: [] },
    settings: { id: "settings", parent: "root", kind: "menu", label: "Settings", aliases: ["configure"], order: 0 },
    "apps.htop": { id: "apps.htop", parent: "apps", kind: "app", label: "htop", aliases: ["system"], order: 1 }
  }
  const order = ["root", "settings", "apps.htop"]
  assert.equal(MenuModel.resolveRoute(items, order, "configure"), "settings")
  assert.equal(MenuModel.resolveRoute(items, order, "go"), "root")
  assert.equal(MenuModel.resolveRoute(items, order, "system"), "system")
})

test("builds display rows and swaps provider rows without mutating input", () => {
  const items = {
    root: { id: "root", parent: "", kind: "menu", label: "Go", aliases: [], order: 0 },
    fonts: { id: "fonts", parent: "root", kind: "menu", label: "Fonts", provider: "fonts", aliases: [], order: 1 }
  }
  const order = ["root", "fonts"]
  const rows = [{ id: "fonts.0", parent: "fonts", kind: "action", label: "JetBrainsMono" }]
  const swapped = MenuModel.swapProviderRows(items, order, "fonts", rows)
  assert.equal(swapped.items["fonts.0"].providerMenu, "fonts")
  assert.equal(items["fonts.0"], undefined)
  assert.equal(MenuModel.childCount(swapped.items, swapped.itemOrder, "fonts"), 1)

  const row = MenuModel.displayRow(items, order, {}, {}, items.fonts, "", 0, "")
  assert.equal(row.kind, "menu")
  assert.equal(row.label, "Fonts")
  assert.equal(MenuModel.slugify("Fira Code 12"), "fira-code-12")
})
