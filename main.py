from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import mimetypes
import os
from pathlib import Path
import secrets
from tempfile import NamedTemporaryFile
from threading import Lock
from urllib.parse import urlsplit
import webbrowser

from settings import APP_VERSION, WEB_DIR
from shaders import load_page_shaders
from world_generator import generate_city_grid

PAGE = load_page_shaders((WEB_DIR / "index.html").read_text(encoding="utf-8"))
CITY_GRID_JSON = json.dumps(generate_city_grid(), separators=(",", ":"))

def integer(value, low, high, default):
    if type(value) is not int:
        return default
    return max(low, min(high, value))


def normalize_state(data):
    if not isinstance(data, dict):
        raise ValueError("Invalid save")
    revision = data.get("revision")
    if type(revision) is not int or not 0 < revision < 9_000_000_000_000_000:
        raise ValueError("Invalid save revision")

    def inventory(name, defaults, maximums):
        value = data.get(name)
        if not isinstance(value, list) or len(value) not in (4, len(defaults)):
            return defaults
        value = value + defaults[len(value):]
        return [integer(item, 0, limit, default)
                for item, limit, default in zip(value, maximums, defaults)]

    raw_collection = data.get("collection")
    raw_flags = data.get("cityFlags")
    raw_bosses = data.get("bossDefeated")
    collection = {"sedan": 188}
    if isinstance(raw_collection, dict):
        for kind, cap in (("sedan", 188), ("sport", 166), ("supra",169), ("octavia",205), ("astra",175), ("insignia",212), ("motorcycle",138)):
            if kind in raw_collection and type(raw_collection[kind]) is int:
                collection[kind] = integer(raw_collection[kind], 0, cap, cap)
    flag_names = ("repaired", "sideCompleted", "train", "bus", "fiveRed", "tank",
                  "weapon2", "weapon3", "weapon4", "weapon5", "ferry", "mallCinema", "mallBook", "homeSofa", "homeTV", "homeBed", "forestSignal", "bankBusiness", "streetHelp", "nightRaceWon", "portDelivery", "convoyEscort", "secretPassage", "storyCinematicSeen", "appleDeviceOwned",
                  "shop", "rug", "lamp", "fish", "ramadanMissionStarted", "ramadanMissionComplete",
                  "ramadanTable0", "ramadanTable1", "ramadanTable2")
    flags = {key: True for key in flag_names
             if isinstance(raw_flags, dict) and raw_flags.get(key) is True}
    # Dynamic city flags must survive saving too: grid repairs, market shares,
    # and the fishing collection/cooldown were previously dropped here.
    if isinstance(raw_flags, dict):
        for key in ("gridKuzey", "gridGüney", "gridBatı"):
            if raw_flags.get(key) is True:
                flags[key] = True
        for index in range(3):
            key = f"share{index}"
            shares = integer(raw_flags.get(key), 0, 999_999, 0)
            if shares:
                flags[key] = shares
        flags["fishCaught"] = integer(raw_flags.get("fishCaught"), 0, 999_999, 0)
        fishing_time = raw_flags.get("lastFishingAt")
        if type(fishing_time) in (int, float) and math.isfinite(fishing_time):
            flags["lastFishingAt"] = max(0.0, min(31_536_000.0, float(fishing_time)))
        for hood in ("Kuzey", "Güney", "Batı", "Merkez"):
            rep_value = integer(raw_flags.get(f"rep{hood}"), 0, 999_999, 0)
            if rep_value:
                flags[f"rep{hood}"] = rep_value
        neon = integer(raw_flags.get("neon"), 0, 2, 0)
        if neon:
            flags["neon"] = neon
        phone_key = raw_flags.get("phoneKey")
        if isinstance(phone_key, str) and 0 < len(phone_key) <= 16 and not any(ord(ch) < 32 for ch in phone_key):
            flags["phoneKey"] = phone_key
        life_data = raw_flags.get("neonLife")
        if isinstance(life_data, str) and len(life_data) <= 1800 and not any(ord(ch) < 32 for ch in life_data):
            flags["neonLife"] = life_data
        world_data = raw_flags.get("neonWorld")
        if isinstance(world_data, str) and len(world_data) <= 5000 and not any(ord(ch) < 32 for ch in world_data):
            flags["neonWorld"] = world_data
        civic_data = raw_flags.get("neonCivic")
        if isinstance(civic_data, str) and len(civic_data) <= 3500 and not any(ord(ch) < 32 for ch in civic_data):
            flags["neonCivic"] = civic_data
        key_data = raw_flags.get("neonKeyBindings")
        if isinstance(key_data, str) and len(key_data) <= 600 and not any(ord(ch) < 32 for ch in key_data):
            flags["neonKeyBindings"] = key_data
    bosses = sorted({n for n in raw_bosses if type(n) is int and 0 <= n < 4}) if isinstance(raw_bosses, list) else []
    fitness = integer(data.get("fitness"), 0, 5, 0)
    def saved_color(name, default):
        value = data.get(name)
        if not isinstance(value, list) or len(value) != 3:
            return default
        result = []
        for component in value:
            if type(component) not in (int, float) or not 0 <= component <= 1.25:
                return default
            result.append(float(component))
        return result
    hair_color = saved_color("hairColor", [66/255, 49/255, 42/255])
    gender_value = data.get("gender") if data.get("gender") in ("male", "female") else None
    pink_default = [231/255, 91/255, 158/255] if gender_value == "female" else [48/255, 103/255, 140/255]
    outfit_color = saved_color("outfitColor", pink_default)
    hair_style = integer(data.get("hairStyle"), 0, 3, 0)
    outfit_style = integer(data.get("outfitStyle"), 0, 6, 0)
    raw_owned = data.get("ownedOutfits")
    owned_outfits = sorted({n for n in raw_owned if type(n) is int and 0 <= n <= 6}) if isinstance(raw_owned, list) else [0]
    if 0 not in owned_outfits: owned_outfits.insert(0, 0)
    raw_sport = data.get("sportProgress") if isinstance(data.get("sportProgress"), dict) else {}
    sport_progress = {key: integer(raw_sport.get(key), 0, 99, 0) for key in ("football", "volleyball", "basketball")}
    career_track = data.get("careerTrack") if data.get("careerTrack") in ("football", "volleyball", "basketball", "explorer") else "explorer"
    career_chosen = data.get("careerChosen") is True and data.get("careerTrack") in ("football", "volleyball", "basketball", "explorer")
    bahadir_mode = data.get("bahadirMode") if data.get("bahadirMode") in ("follow", "wait", "ride", "support") else "follow"
    omer_mode = data.get("omerMode") if data.get("omerMode") in ("follow", "wait", "ride", "support") else "follow"
    yaman_mode = data.get("yamanMode") if data.get("yamanMode") in ("follow", "wait", "ride", "support") else "follow"
    raw_yaman_wait = data.get("yamanWaitPoint")
    yaman_wait = None
    if isinstance(raw_yaman_wait, dict):
        yx, yz = raw_yaman_wait.get("x"), raw_yaman_wait.get("z")
        if type(yx) in (int, float) and type(yz) in (int, float) and math.isfinite(yx) and math.isfinite(yz):
            yaman_wait = {"x": max(-400.0, min(400.0, float(yx))), "z": max(-400.0, min(400.0, float(yz)))}
    ramazan_mode = data.get("ramazanMode") if data.get("ramazanMode") in ("follow", "wait") else "follow"
    raw_ramazan_wait = data.get("ramazanWaitPoint")
    ramazan_wait = None
    if isinstance(raw_ramazan_wait, dict):
        rx, rz = raw_ramazan_wait.get("x"), raw_ramazan_wait.get("z")
        if type(rx) in (int, float) and type(rz) in (int, float):
            ramazan_wait = {"x": max(-400.0, min(400.0, float(rx))), "z": max(-400.0, min(400.0, float(rz)))}
    raw_omer_wait = data.get("omerWaitPoint")
    omer_wait = None
    if isinstance(raw_omer_wait, dict):
        ox, oz = raw_omer_wait.get("x"), raw_omer_wait.get("z")
        if type(ox) in (int, float) and type(oz) in (int, float):
            omer_wait = {"x": max(-400.0, min(400.0, float(ox))), "z": max(-400.0, min(400.0, float(oz)))}
    raw_wait = data.get("bahadirWaitPoint")
    bahadir_wait = None
    if isinstance(raw_wait, dict):
        wx, wz = raw_wait.get("x"), raw_wait.get("z")
        if type(wx) in (int, float) and type(wz) in (int, float):
            bahadir_wait = {"x": max(-400.0, min(400.0, float(wx))), "z": max(-400.0, min(400.0, float(wz)))}
    raw_homes = data.get("ownedHomes")
    owned_homes = sorted({home for home in raw_homes if home in ("central", "waterfront", "garden")}) if isinstance(raw_homes, list) else []
    return {
        "fitness": fitness,
        "hairColor": hair_color, "outfitColor": outfit_color,
        "hairStyle": hair_style, "outfitStyle": outfit_style,
        "ownedOutfits": owned_outfits, "equippedOutfitId": integer(data.get("equippedOutfitId"), 0, 6, 0), "sportProgress": sport_progress,
        "careerTrack": career_track, "careerChosen": career_chosen,
        "bahadirMode": bahadir_mode,
        "bahadirWaitPoint": bahadir_wait,
        "omerMode": omer_mode,
        "omerWaitPoint": omer_wait,
        "yamanMode": yaman_mode,
        "yamanWaitPoint": yaman_wait,
        "ramazanMode": ramazan_mode,
        "ramazanWaitPoint": ramazan_wait,
        "gender": gender_value,
        "jobsCompleted": integer(data.get("jobsCompleted"), 0, 9999, 0),
        "ownedHomes": owned_homes,
        "collection": collection, "customCars": {
            key: integer(data["customCars"].get(key),0,31,0)
            for key in collection if isinstance(data.get("customCars"),dict)
        },
        "customPaints": {
            key: integer(data["customPaints"].get(key),0,4,0)
            for key in collection if isinstance(data.get("customPaints"),dict) and key in data["customPaints"]
        }, "cityFlags": flags, "bossDefeated": bosses,
        "mayor": data.get("mayor") is True and len(bosses) == 4,
        "selectedFinalCompanion": data.get("selectedFinalCompanion") if data.get("selectedFinalCompanion") in ("Bahadır", "Ömer", "Ramazan", "Yaman") else "",
        "fallenCompanion": data.get("fallenCompanion") if data.get("fallenCompanion") in ("Bahadır", "Ömer", "Ramazan", "Yaman") else "",
        "funeralDone": data.get("funeralDone") is True and data.get("fallenCompanion") in ("Bahadır", "Ömer", "Ramazan", "Yaman"),
        "revision": revision,
        "stage": integer(data.get("stage"), 0, 20, 0),
        "cash": integer(data.get("cash"), 0, 9_999_999, 500),
        "hp": integer(data.get("hp"), 1, 100 + fitness * 12, 100 + fitness * 12),
        "weapon": integer(data.get("weapon"), 0, 5, 1),
        "ammo": inventory("ammo", [0, 10, 24, 4, 6, 14], [0, 10, 24, 4, 6, 14]),
        "stash": inventory("stash", [0, 70, 140, 28, 36, 84], [0, 999, 999, 999, 999, 999]),
        "simTime": integer(data.get("simTime"), 0, 31_536_000, 0),
        "x": max(-450.0, min(450.0, float(data.get("x")))) if type(data.get("x")) in (int, float) and math.isfinite(data.get("x")) else 0.0,
        "z": max(-450.0, min(450.0, float(data.get("z")))) if type(data.get("z")) in (int, float) and math.isfinite(data.get("z")) else 0.0,
        "yaw": max(-1000.0, min(1000.0, float(data.get("yaw")))) if type(data.get("yaw")) in (int, float) and math.isfinite(data.get("yaw")) else 0.0,
        "finalCheckpoint": 2 if data.get("stage")==19 and data.get("finalCheckpoint")==2 else 0,
    }


class Progress:
    def __init__(self, directory):
        self.file = Path(directory) / "progress.json"
        self.backup = Path(directory) / "progress.bak.json"
        self.lock = Lock()
        self.state = None
        self.recovered_from_backup = False
        for index, candidate in enumerate((self.file, self.backup)):
            try:
                self.state = normalize_state(json.loads(candidate.read_text(encoding="utf-8")))
                self.recovered_from_backup = index == 1
                break
            except (OSError, ValueError):
                continue

    def save(self, data):
        state = normalize_state(data)
        with self.lock:
            if self.state and self.state["revision"] >= state["revision"]:
                return
            self.file.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", prefix="save-", suffix=".json",
                dir=self.file.parent, delete=False,
            ) as output:
                temporary = Path(output.name)
                json.dump(state, output, ensure_ascii=False)
            try:
                if self.file.exists() and self.state is not None and not self.recovered_from_backup:
                    # Write backup atomically before replacing the primary save.
                    with NamedTemporaryFile(
                        mode="wb", prefix="backup-", suffix=".json",
                        dir=self.file.parent, delete=False,
                    ) as backup_output:
                        backup_temp = Path(backup_output.name)
                        backup_output.write(self.file.read_bytes())
                    try:
                        backup_temp.replace(self.backup)
                    finally:
                        backup_temp.unlink(missing_ok=True)
                temporary.replace(self.file)
            finally:
                temporary.unlink(missing_ok=True)
            self.state = state
            self.recovered_from_backup = False


def create_server(page, directory, token=None):
    progress = Progress(directory)
    slot_progress = {number: Progress(Path(directory) / f"slot{number}") for number in range(1, 4)}
    prefix = "/" + (token or secrets.token_urlsafe(18)) + "/"

    class GameHandler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def respond(self, status, payload=b"", content_type="text/plain; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if payload:
                self.wfile.write(payload)

        def do_GET(self):
            request_path = urlsplit(self.path).path
            static_files = {
                prefix + "styles.css": ("styles.css", "text/css; charset=utf-8"),
                prefix + "game.js": ("game.js", "text/javascript; charset=utf-8"),
                prefix + "update.js": ("update.js", "text/javascript; charset=utf-8"),
            }
            if request_path in static_files:
                filename, content_type = static_files[request_path]
                try:
                    payload = (Path(__file__).resolve().parent / "web" / filename).read_bytes()
                except OSError:
                    self.respond(404)
                    return
                self.respond(200, payload, content_type)
                return
            music_prefix = prefix + "music/"
            if request_path.startswith(music_prefix):
                name = request_path[len(music_prefix):]
                safe_name = Path(name).name
                if safe_name != name or Path(safe_name).suffix.lower() not in (".mp3", ".ogg"):
                    self.respond(404)
                    return
                music_file = Path(directory) / "music" / safe_name
                try:
                    payload = music_file.read_bytes()
                except OSError:
                    self.respond(404)
                    return
                content_type = mimetypes.guess_type(safe_name)[0] or ("audio/ogg" if safe_name.lower().endswith(".ogg") else "audio/mpeg")
                range_header = self.headers.get("Range", "")
                if range_header.startswith("bytes=") and "," not in range_header:
                    try:
                        first, last = range_header[6:].split("-", 1)
                        start = int(first) if first else max(0, len(payload) - int(last))
                        end = int(last) if first and last else (len(payload)-1 if not last else len(payload)-1)
                        if start < 0 or end < start or start >= len(payload):
                            self.send_response(416)
                            self.send_header("Content-Range", f"bytes */{len(payload)}")
                            self.send_header("Content-Length", "0")
                            self.end_headers()
                            return
                        end = min(end, len(payload)-1)
                        partial = payload[start:end+1]
                        self.send_response(206)
                        self.send_header("Content-Type", content_type)
                        self.send_header("Content-Length", str(len(partial)))
                        self.send_header("Content-Range", f"bytes {start}-{end}/{len(payload)}")
                        self.send_header("Accept-Ranges", "bytes")
                        self.send_header("Cache-Control", "no-store")
                        self.send_header("X-Content-Type-Options", "nosniff")
                        self.end_headers()
                        if partial:
                            self.wfile.write(partial)
                        return
                    except (ValueError, TypeError):
                        pass
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                if payload:
                    self.wfile.write(payload)
                return
            if request_path != prefix:
                self.respond(404)
                return
            saved = json.dumps(progress.state, ensure_ascii=True).replace("<", r"\u003c")
            slots = json.dumps({number: store.state for number, store in slot_progress.items()}, ensure_ascii=True).replace("<", r"\u003c")
            version = json.dumps(APP_VERSION)
            boot = f"<script>window.NEON_BOOT_SAVE={saved};window.NEON_SLOT_SAVES={slots};window.NEON_APP_VERSION={version};window.NEON_CITY_GRID={CITY_GRID_JSON};</script>\n"
            html = page.replace("<body>", "<body>\n" + boot, 1)
            self.respond(200, html.encode("utf-8"), "text/html; charset=utf-8")

        def do_POST(self):
            request_path = urlsplit(self.path).path
            target = progress if request_path == prefix + "save" else None
            if target is None:
                for number, store in slot_progress.items():
                    if request_path == prefix + f"slot{number}/save":
                        target = store
                        break
            if target is None:
                self.respond(404)
                return
            if self.headers.get_content_type() != "application/json":
                self.respond(415)
                return
            try:
                count = int(self.headers.get("Content-Length", "0"))
                if not 0 < count <= 65536:
                    self.respond(413)
                    return
                self.connection.settimeout(3)
                target.save(json.loads(self.rfile.read(count)))
            except (ValueError, UnicodeError):
                self.respond(400)
            except OSError:
                self.respond(503)
            else:
                self.respond(204)

    server = ThreadingHTTPServer(("127.0.0.1", 0), GameHandler)
    return server, f"http://127.0.0.1:{server.server_port}{prefix}"


def main():
    directory = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "NeonCitySkyline"
    music_directory = directory / "music"
    music_directory.mkdir(parents=True, exist_ok=True)
    music_readme = music_directory / "README.txt"
    if not music_readme.exists():
        music_readme.write_text(
            "Neon City radyo dosyalari\n"
            "Kendi kullanimina uygun MP3/OGG dosyalarini buraya koyabilirsin:\n"
            "Her istasyon icin .ogg veya .mp3 kullanabilirsin: radio1, radio2, radio3.\n"
            "Bu paket telifli muzik dosyasi icermez. Dosya yoksa eski oyun ici radyo tonu kullanilir.\n",
            encoding="utf-8",
        )
    server, url = create_server(PAGE, directory)
    print("Neon City – yerel şehir ağı ve çevrim dışı yoldaş sistemiyle açılıyor.")
    print("Tarayıcı açılmazsa bu adresi aç:", url)
    print("Kayıtların çalışması için oyun sırasında bu program açık kalsın.")
    webbrowser.open(url)
    try:
        with server:
            server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
