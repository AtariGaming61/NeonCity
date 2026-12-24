const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const { parseVersion, compareVersions, updateLink } = require("../web/update.js");

test("sürümleri sayısal olarak karşılaştırır", () => {
  assert.deepEqual(parseVersion("v1.2.3"), [1, 2, 3]);
  assert.equal(compareVersions("v1.10.0", "1.9.9"), 1);
  assert.equal(compareVersions("1.0.0", "1.0.0"), 0);
  assert.equal(compareVersions("0.1.0", "0.1.1"), -1);
  assert.equal(compareVersions("v1.0.0-beta", "1.0.0"), null);
});

test("ZIP varsa indirme bağlantısı oluşturur", () => {
  const link = updateLink({ tag_name: "v0.2.0", assets: [{ name: "NeonCity-Windows.zip" }] });
  assert.equal(link.label, "GÜNCELLE");
  assert.equal(link.url, "https://github.com/AtariGaming61/NeonCity/releases/download/v0.2.0/NeonCity-Windows.zip");
  assert.equal(updateLink({ tag_name: "v0.2.0", assets: [] }).label, "Sürüm sayfasını aç");
  assert.equal(updateLink({ tag_name: "../invalid" }), null);
});

async function runUpdatePanel(fetch) {
  const elements = {
    updateStatus: { textContent: "" },
    checkUpdates: { disabled: false, addEventListener() {} },
    downloadUpdate: { hidden: true }
  };
  const source = fs.readFileSync(path.join(__dirname, "../web/update.js"), "utf8");
  vm.runInNewContext(source, {
    window: { NEON_APP_VERSION: "0.1.0" },
    document: { getElementById: id => elements[id] },
    fetch, AbortController, setTimeout, clearTimeout
  });
  await new Promise(resolve => setImmediate(resolve));
  return elements;
}

test("yeni sürümde indirme düğmesini gösterir", async () => {
  const elements = await runUpdatePanel(async () => ({
    ok: true, status: 200,
    json: async () => ({ tag_name: "v0.1.1", assets: [{ name: "NeonCity-Windows.zip" }] })
  }));
  assert.equal(elements.downloadUpdate.hidden, false);
  assert.match(elements.downloadUpdate.href, /v0\.1\.1\/NeonCity-Windows\.zip$/);
});

test("bağlantı yokken oyun açılışını engellemez", async () => {
  const elements = await runUpdatePanel(async () => { throw new Error("offline"); });
  assert.match(elements.updateStatus.textContent, /kontrol edilemedi/);
  assert.equal(elements.checkUpdates.disabled, false);
  assert.equal(elements.downloadUpdate.hidden, true);
});
