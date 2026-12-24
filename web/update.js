(function () {
  "use strict";
  function parseVersion(value) {
    const match = typeof value === "string" && /^v?(\d{1,6})\.(\d{1,6})\.(\d{1,6})$/.exec(value);
    return match ? match.slice(1).map(Number) : null;
  }
  function compareVersions(a, b) {
    const left = parseVersion(a), right = parseVersion(b);
    if (!left || !right) return null;
    for (let i = 0; i < 3; i++) {
      if (left[i] !== right[i]) return left[i] > right[i] ? 1 : -1;
    }
    return 0;
  }
  function updateLink(release) {
    const tag = release && release.tag_name;
    if (!parseVersion(tag)) return null;
    const base = "https://github.com/AtariGaming61/NeonCity/releases";
    const encoded = encodeURIComponent(tag);
    const hasZip = Array.isArray(release.assets) && release.assets.some(asset => asset.name === "NeonCity-Windows.zip");
    return hasZip
      ? { url: base + "/download/" + encoded + "/NeonCity-Windows.zip", label: "GÜNCELLE" }
      : { url: base + "/tag/" + encoded, label: "Sürüm sayfasını aç" };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { parseVersion, compareVersions, updateLink };
  }
  if (typeof document === "undefined") return;
  const status = document.getElementById("updateStatus");
  const check = document.getElementById("checkUpdates");
  const download = document.getElementById("downloadUpdate");
  if (!status || !check || !download) return;
  const current = window.NEON_APP_VERSION;
  async function checkRelease() {
    check.disabled = true;
    download.hidden = true;
    status.textContent = "Sürüm kontrol ediliyor…";
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10000);
    try {
      const response = await fetch("https://api.github.com/repos/AtariGaming61/NeonCity/releases/latest", {
        signal: controller.signal, cache: "no-store"
      });
      if (response.status === 404) {
        status.textContent = "Sürüm " + current + " · Henüz yayımlanmış sürüm yok.";
        return;
      }
      if (!response.ok) throw new Error("Release lookup failed");
      const release = await response.json();
      const comparison = compareVersions(release.tag_name, current);
      if (comparison === null) throw new Error("Unknown version");
      if (comparison > 0) {
        const link = updateLink(release);
        status.textContent = "Yeni sürüm mevcut · " + release.tag_name;
        download.href = link.url;
        download.textContent = link.label;
        download.hidden = false;
      } else {
        status.textContent = "Sürüm " + current + " · Güncel.";
      }
    } catch (_) {
      status.textContent = "Sürüm kontrol edilemedi. İnternet bağlantını kontrol edip tekrar dene.";
    } finally {
      clearTimeout(timer);
      check.disabled = false;
    }
  }
  check.addEventListener("click", checkRelease);
  checkRelease();
})();
