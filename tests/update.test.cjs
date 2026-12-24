const test = require("node:test");
const assert = require("node:assert/strict");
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
