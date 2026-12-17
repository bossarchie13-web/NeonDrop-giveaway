import os
from urllib.parse import quote
from flask import Flask, jsonify, request, send_from_directory
import requests

app = Flask(__name__, static_folder=".", static_url_path="")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RobloxAvatarChecker/1.0",
    "Accept": "application/json",
}


@app.route("/")
def serve_index():
    return send_from_directory(".", "index.html")


@app.route("/<path:filename>")
def serve_static(filename):
    safe_path = os.path.normpath(filename).lstrip("/\\")
    if safe_path.startswith(".."):
        return jsonify({"ok": False, "error": "Invalid path"}), 400
    full_path = os.path.join(".", safe_path)
    if os.path.isfile(full_path):
        return send_from_directory(".", safe_path)
    return jsonify({"ok": False, "error": "File not found"}), 404


@app.route("/api/roblox/avatar", methods=["GET", "POST"])
def roblox_avatar():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        usernames = payload.get("usernames") or []
        if not usernames and payload.get("username"):
            usernames = [payload.get("username")]
    else:
        single = request.args.get("username", "").strip()
        bulk = request.args.get("usernames", "").strip()
        if single:
            usernames = [single]
        elif bulk:
            usernames = [u.strip() for u in bulk.split(",") if u.strip()]
        else:
            usernames = []

    clean_names = []
    seen = set()
    for name in usernames:
        s = str(name or "").strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            clean_names.append(s)
        if len(clean_names) >= 76:
            break

    if not clean_names:
        return jsonify({"ok": False, "error": "No username provided", "results": []}), 400

    size = request.args.get("size", "150x150").strip()
    if size not in {"48x48", "100x100", "150x150", "420x420"}:
        size = "150x150"

    user_lookup = {}
    try:
        u_resp = requests.post(
            "https://users.roblox.com/v1/usernames/users",
            json={"usernames": clean_names, "excludeBannedUsers": False},
            headers=HEADERS,
            timeout=8,
        )
        if u_resp.ok:
            for item in u_resp.json().get("data", []):
                req_key = str(item.get("requestedUsername", "")).lower()
                real_key = str(item.get("name", "")).lower()
                entry = {
                    "id": item.get("id"),
                    "username": item.get("name"),
                    "displayName": item.get("displayName") or item.get("name"),
                }
                if req_key:
                    user_lookup[req_key] = entry
                if real_key:
                    user_lookup[real_key] = entry
    except Exception as exc:
        return jsonify({"ok": False, "error": f"Roblox user lookup failed: {exc}", "results": []}), 502

    ids = []
    id_set = set()
    for info in user_lookup.values():
        uid = info.get("id")
        if uid and uid not in id_set:
            id_set.add(uid)
            ids.append(uid)

    avatar_by_id = {}
    if ids:
        try:
            t_resp = requests.get(
                "https://thumbnails.roblox.com/v1/users/avatar-headshot",
                params={
                    "userIds": ",".join(str(x) for x in ids),
                    "size": size,
                    "format": "Png",
                    "isCircular": "true",
                },
                headers=HEADERS,
                timeout=8,
            )
            if t_resp.ok:
                for thumb in t_resp.json().get("data", []):
                    if thumb.get("state") == "Completed" and thumb.get("imageUrl"):
                        avatar_by_id[thumb.get("targetId")] = thumb.get("imageUrl")
        except Exception:
            pass

    results = []
    for raw_name in clean_names:
        found = user_lookup.get(raw_name.lower())
        if found and found.get("id"):
            uid = found["id"]
            uname = found["username"]
            avatar_url = avatar_by_id.get(uid)
            results.append({
                "query": raw_name,
                "found": True,
                "userId": uid,
                "username": uname,
                "displayName": found["displayName"],
                "profileUrl": f"https://www.roblox.com/users/{uid}/profile",
                "avatarUrl": avatar_url,
            })
        else:
            results.append({
                "query": raw_name,
                "found": False,
                "userId": None,
                "username": raw_name,
                "displayName": raw_name,
                "profileUrl": f"https://www.roblox.com/search/users?keyword={quote(raw_name)}",
                "avatarUrl": None,
            })

    return jsonify({"ok": True, "results": results})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
```[cite: 9]

---

### 2. `index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NEON DROP // Giveaway &amp; Admin Hub</title>
  <style>
    :root {
      --bg: #07090f;
      --panel: rgba(14, 19, 32, 0.84);
      --panel-solid: #0e1320;
      --panel-2: rgba(20, 27, 46, 0.9);
      --border: #23304d;
      --green: #00ff66;
      --purple: #bf00ff;
      --cyan: #00e5ff;
      --amber: #ffbe0b;
      --text: #eef4ff;
      --muted: #8fa1c4;
      --danger: #ff4d6d;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", system-ui, sans-serif; }

    body {
      background-color: var(--bg);
      background-image:
        linear-gradient(to right, rgba(35, 48, 77, 0.2) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(35, 48, 77, 0.2) 1px, transparent 1px),
        radial-gradient(circle at top right, rgba(191, 0, 255, 0.16), transparent 44%),
        radial-gradient(circle at bottom left, rgba(0, 255, 102, 0.12), transparent 44%);
      background-size: 28px 28px, 28px 28px, 100% 100%, 100% 100%;
      color: var(--text);
      min-height: 100vh;
      padding: 20px;
      overflow-x: hidden;
    }

    .top-neon-bar {
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 3px;
      background: linear-gradient(90deg, var(--green), var(--cyan), var(--purple), var(--amber));
      z-index: 60;
      box-shadow: 0 0 12px rgba(0, 229, 255, 0.45);
    }

    .container { max-width: 1260px; margin: 0 auto; width: 100%; }

    header {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px; padding: 16px 20px; background: var(--panel);
      backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--border); border-radius: 14px; margin-bottom: 14px;
      position: relative;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
    }
    header::after {
      content: "";
      position: absolute;
      left: 14px;
      right: 14px;
      bottom: -1px;
      height: 1px;
      background: linear-gradient(90deg, transparent, var(--cyan), var(--purple), transparent);
      opacity: 0.7;
    }

    .brand-wrap { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
    @keyframes neonTitleFlow {
      0% {
        background-position: 0% 50%;
        text-shadow: 0 0 12px rgba(0, 255, 102, 0.45), 0 0 24px rgba(0, 229, 255, 0.25);
      }
      50% {
        background-position: 100% 50%;
        text-shadow: 0 0 16px rgba(191, 0, 255, 0.55), 0 0 28px rgba(0, 229, 255, 0.35);
      }
      100% {
        background-position: 0% 50%;
        text-shadow: 0 0 12px rgba(0, 255, 102, 0.45), 0 0 24px rgba(0, 229, 255, 0.25);
      }
    }
    @keyframes brandFloat {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-1.5px); }
    }
    @keyframes slashPulse {
      0%, 100% { opacity: 0.65; transform: scaleX(1); }
      50% { opacity: 1; transform: scaleX(1.06); }
    }
    .brand {
      position: relative;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 1.38rem;
      font-weight: 900;
      letter-spacing: 1.5px;
      background: linear-gradient(90deg, var(--green), var(--cyan), var(--purple), var(--amber), var(--green));
      background-size: 260% 260%;
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      animation: neonTitleFlow 4.2s ease-in-out infinite, brandFloat 3s ease-in-out infinite;
      padding-bottom: 3px;
    }
    .brand::after {
      content: "";
      position: absolute;
      left: 0;
      right: 0;
      bottom: 0;
      height: 2px;
      border-radius: 999px;
      background: linear-gradient(90deg, var(--green), var(--cyan), var(--purple));
      box-shadow: 0 0 10px rgba(0, 229, 255, 0.55);
      animation: slashPulse 2.4s ease-in-out infinite;
    }
    .brand span {
      background: linear-gradient(90deg, var(--purple), var(--cyan), var(--green));
      background-size: 220% 220%;
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      animation: neonTitleFlow 3.5s ease-in-out infinite reverse;
    }
    .brand-slash {
      color: var(--cyan) !important;
      background: none !important;
      -webkit-text-fill-color: var(--cyan) !important;
      font-weight: 800;
      opacity: 0.9;
    }
    .live-badge {
      display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px;
      border-radius: 999px; font-size: 0.74rem; font-weight: 800; letter-spacing: 0.6px;
      color: var(--green); background: rgba(0, 255, 102, 0.1); border: 1px solid rgba(0, 255, 102, 0.4);
      font-variant-numeric: tabular-nums;
    }
    .live-dot {
      width: 8px; height: 8px; border-radius: 50%; background: var(--green);
      box-shadow: 0 0 8px var(--green); animation: pulseLive 1.6s infinite;
    }
    @keyframes pulseLive {
      0%, 100% { transform: scale(1); opacity: 1; }
      50% { transform: scale(1.3); opacity: 0.55; }
    }

    @keyframes pulseConfirm {
      0% { box-shadow: 0 0 0 0 rgba(0, 255, 102, 0.55); border-color: var(--green); }
      70% { box-shadow: 0 0 0 12px rgba(0, 255, 102, 0); border-color: var(--green); }
      100% { box-shadow: 0 0 0 0 rgba(0, 255, 102, 0); }
    }
    .pulse-confirm { animation: pulseConfirm 1.1s ease-out 2; }

    .meta-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 0.84rem; color: var(--muted); }
    .pill {
      padding: 6px 12px; border-radius: 999px; background: var(--panel-2);
      border: 1px solid var(--border); font-variant-numeric: tabular-nums;
    }
    .pill strong { color: var(--cyan); font-variant-numeric: tabular-nums; }

    button {
      cursor: pointer; border: none; border-radius: 10px; padding: 10px 15px;
      font-weight: 700; transition: transform 0.15s ease, filter 0.18s ease, border-color 0.18s ease, background 0.18s ease;
    }
    button:active:not(:disabled) { transform: scale(0.97); }

    .btn-claim {
      position: relative; overflow: hidden;
      background: linear-gradient(135deg, var(--green), var(--cyan));
      color: #05110a; width: 100%;
    }
    .btn-claim::after {
      content: "";
      position: absolute;
      top: 0; left: -120%;
      width: 65%; height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.48), transparent);
      transform: skewX(-22deg);
      transition: left 0.45s ease;
    }
    .btn-claim:hover:not(:disabled)::after { left: 150%; }
    .btn-claim:hover:not(:disabled) { filter: brightness(1.08); transform: translateY(-1px); }
    .btn-claim:disabled { opacity: 0.45; cursor: not-allowed; }

    .card.rarity-godly .btn-claim:not(:disabled) { background: linear-gradient(135deg, #00ff66, #4dffb8); }
    .card.rarity-ancient .btn-claim:not(:disabled) { background: linear-gradient(135deg, #bf00ff, #00e5ff); color: #07090f; }
    .card.rarity-mythic .btn-claim:not(:disabled) { background: linear-gradient(135deg, #00e5ff, #00ff66); }
    .card.rarity-limited .btn-claim:not(:disabled) { background: linear-gradient(135deg, #ffbe0b, #ff8800); color: #120b00; }

    .btn-admin { background: rgba(191, 0, 255, 0.16); color: #f3c4ff; border: 1px solid var(--purple); }
    .btn-admin:hover { background: rgba(191, 0, 255, 0.28); }
    .btn-danger { background: rgba(255, 77, 109, 0.18); color: #ff9eb0; border: 1px solid var(--danger); padding: 6px 10px; font-size: 0.8rem; }
    .btn-secondary { background: var(--panel-2); color: var(--text); border: 1px solid var(--border); }
    .btn-secondary:hover { border-color: var(--cyan); color: var(--cyan); }
    .btn-copy {
      background: rgba(0, 229, 255, 0.12); color: var(--cyan); border: 1px solid rgba(0, 229, 255, 0.4);
      padding: 4px 9px; font-size: 0.74rem; border-radius: 7px;
    }
    .btn-copy:hover { background: rgba(0, 229, 255, 0.22); }

    .ticker-strip {
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 9px 14px; border-radius: 10px; margin-bottom: 14px;
      background: var(--panel); backdrop-filter: blur(10px);
      border: 1px solid var(--border); font-size: 0.83rem; color: var(--muted);
      font-variant-numeric: tabular-nums;
    }
    .ticker-tag { color: var(--amber); font-weight: 800; }

    .notice {
      padding: 12px 14px; border-radius: 10px; margin-bottom: 16px;
      background: rgba(0, 229, 255, 0.09); border: 1px solid var(--cyan);
      font-size: 0.9rem; line-height: 1.45; backdrop-filter: blur(8px);
    }
    .notice.locked { background: rgba(255, 77, 109, 0.12); border-color: var(--danger); color: #ffb3c1; }

    .player-setup-card {
      background: var(--panel); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--border); border-radius: 14px; padding: 16px; margin-bottom: 18px;
    }
    .player-setup-title { font-size: 1rem; font-weight: 700; color: var(--green); margin-bottom: 10px; }
    .player-setup-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; align-items: end;
    }
    .field-label { display: block; font-size: 0.78rem; color: var(--muted); margin-bottom: 5px; font-weight: 600; }
    .tracked-box {
      background: var(--panel-2); border: 1px solid var(--border); border-radius: 10px;
      padding: 8px 12px; font-size: 0.85rem; color: var(--cyan); min-height: 38px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }
    .tracked-preview { display: flex; align-items: center; gap: 8px; min-width: 0; flex: 1; }
    .tracked-avatar {
      width: 26px; height: 26px; border-radius: 50%; object-fit: cover;
      border: 1px solid var(--green); background: #090c14; flex-shrink: 0; display: none;
    }
    .tracked-box a { color: var(--green); text-decoration: none; font-weight: 700; word-break: break-all; }
    .tracked-box a:hover { text-decoration: underline; }

    .controls {
      display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between;
      align-items: center; margin-bottom: 16px;
    }
    .categories { display: flex; flex-wrap: wrap; gap: 8px; }
    .cat-btn {
      background: var(--panel); color: var(--muted); border: 1px solid var(--border);
      padding: 8px 13px; font-size: 0.85rem; backdrop-filter: blur(8px);
    }
    .cat-btn.active { background: rgba(0, 229, 255, 0.15); color: var(--cyan); border-color: var(--cyan); }

    .filter-tools { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; width: 100%; margin-top: 4px; }
    .input-control, select {
      background: var(--panel-solid); border: 1px solid var(--border); color: var(--text);
      padding: 9px 12px; border-radius: 10px; width: 100%; font-size: 0.9rem;
    }
    .input-control:focus, select:focus { outline: none; border-color: var(--cyan); }
    .search-box { flex: 1; min-width: 200px; }
    .sort-box { width: auto; min-width: 170px; }
    .stock-toggle {
      display: inline-flex; align-items: center; gap: 7px; padding: 8px 12px;
      border-radius: 10px; background: var(--panel-solid); border: 1px solid var(--border);
      font-size: 0.84rem; color: var(--text); cursor: pointer; user-select: none;
    }
    .stock-toggle input { accent-color: var(--green); cursor: pointer; }

    .grid {
      display: grid; grid-template-columns: repeat(auto-fill, minmax(238px, 1fr));
      gap: 16px; margin-bottom: 24px;
    }
    @keyframes fadeCard {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes activeSweep {
      0% { box-shadow: 0 0 0 2px var(--cyan), 0 0 18px rgba(0, 229, 255, 0.25); }
      50% { box-shadow: 0 0 0 2px var(--green), 0 0 22px rgba(0, 255, 102, 0.28); }
      100% { box-shadow: 0 0 0 2px var(--cyan), 0 0 18px rgba(0, 229, 255, 0.25); }
    }
    .card {
      position: relative; background: var(--panel); backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px); border: 1px solid var(--border);
      border-radius: 14px; padding: 14px; display: flex; flex-direction: column; gap: 9px;
      transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
      animation: fadeCard 0.22s ease both;
    }
    .card:hover { transform: translateY(-3px); }
    .card:hover { border-color: var(--cyan); box-shadow: 0 8px 24px rgba(0, 229, 255, 0.14); }
    .card.selected {
      border-color: var(--cyan);
      animation: fadeCard 0.22s ease both, activeSweep 2.4s infinite ease-in-out;
    }
    .card.selected::before {
      content: "SELECTED";
      position: absolute; top: 8px; left: 8px; z-index: 4;
      font-size: 0.62rem; font-weight: 800; letter-spacing: 0.6px;
      padding: 2px 7px; border-radius: 6px;
      color: #05110a; background: var(--green);
    }

    .card.rarity-godly { border-color: rgba(0, 255, 102, 0.5); box-shadow: inset 0 0 18px rgba(0, 255, 102, 0.06); }
    .card.rarity-godly:hover { border-color: var(--green); box-shadow: 0 8px 24px rgba(0, 255, 102, 0.18), inset 0 0 20px rgba(0, 255, 102, 0.08); }

    .card.rarity-ancient { border-color: rgba(191, 0, 255, 0.5); box-shadow: inset 0 0 18px rgba(191, 0, 255, 0.07); }
    .card.rarity-ancient:hover { border-color: var(--purple); box-shadow: 0 8px 24px rgba(191, 0, 255, 0.2), inset 0 0 20px rgba(191, 0, 255, 0.09); }

    .card.rarity-mythic { border-color: rgba(0, 229, 255, 0.5); box-shadow: inset 0 0 18px rgba(0, 229, 255, 0.07); }
    .card.rarity-mythic:hover { border-color: var(--cyan); box-shadow: 0 8px 24px rgba(0, 229, 255, 0.2), inset 0 0 20px rgba(0, 229, 255, 0.09); }

    .card.rarity-limited { border-color: rgba(255, 190, 11, 0.55); box-shadow: inset 0 0 18px rgba(255, 190, 11, 0.07); }
    .card.rarity-limited:hover { border-color: var(--amber); box-shadow: 0 8px 24px rgba(255, 190, 11, 0.2), inset 0 0 20px rgba(255, 190, 11, 0.09); }

    .thumb-wrap {
      position: relative; width: 100%; aspect-ratio: 16 / 10; overflow: hidden;
      border-radius: 10px; background: var(--panel-2); border: 1px solid var(--border);
    }
    .thumb-wrap img {
      width: 100%; height: 100%; object-fit: cover; display: block;
      transition: transform 0.28s ease;
    }
    .card:hover .thumb-wrap img { transform: scale(1.05); }
    .thumb-overlay {
      position: absolute; inset: auto 0 0 0; padding: 18px 9px 7px;
      background: linear-gradient(to top, rgba(7, 9, 15, 0.9), transparent);
      display: flex; justify-content: space-between; align-items: flex-end; gap: 6px;
      pointer-events: none;
    }
    .ribbon-tag {
      font-size: 0.66rem; font-weight: 800; letter-spacing: 0.5px; padding: 2px 7px;
      border-radius: 6px; text-transform: uppercase;
    }
    .ribbon-hot { background: rgba(255, 190, 11, 0.2); color: var(--amber); border: 1px solid var(--amber); }
    .ribbon-low { background: rgba(255, 77, 109, 0.22); color: #ff9eb0; border: 1px solid var(--danger); }

    .badge-row { display: flex; justify-content: space-between; align-items: center; gap: 6px; flex-wrap: wrap; }
    .card-cat { font-size: 0.72rem; text-transform: uppercase; color: var(--purple); font-weight: 700; }
    .rarity-badge {
      font-size: 0.7rem; font-weight: 700; padding: 2px 8px; border-radius: 999px;
      border: 1px solid var(--border); background: var(--panel-2);
    }
    .rarity-godly .rarity-badge { color: var(--green); border-color: var(--green); }
    .rarity-ancient .rarity-badge { color: #e280ff; border-color: var(--purple); }
    .rarity-mythic .rarity-badge { color: var(--cyan); border-color: var(--cyan); }
    .rarity-limited .rarity-badge { color: var(--amber); border-color: var(--amber); }

    .card-title { font-size: 1.05rem; font-weight: 700; }
    .card-stock { font-size: 0.84rem; color: var(--muted); display: flex; justify-content: space-between; align-items: center; font-variant-numeric: tabular-nums; }
    .low-stock { color: var(--danger); font-weight: 700; }

    .empty-state {
      grid-column: 1 / -1; background: var(--panel); border: 1px dashed var(--border);
      border-radius: 14px; padding: 28px 18px; text-align: center;
      display: flex; flex-direction: column; align-items: center; gap: 12px;
    }

    .section-box {
      background: var(--panel); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--border); border-radius: 14px; padding: 18px; margin-bottom: 22px;
    }
    .section-title { font-size: 1.08rem; font-weight: 700; margin-bottom: 12px; color: var(--cyan); font-variant-numeric: tabular-nums; }

    .sponsors-grid {
      display: grid; grid-template-columns: repeat(auto-fill, minmax(255px, 1fr)); gap: 12px;
    }
    .sponsor-card {
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      background: var(--panel-2); border: 1px solid var(--border); border-radius: 12px;
      padding: 11px 13px; transition: border-color 0.16s ease, transform 0.16s ease;
    }
    .sponsor-card:hover { border-color: var(--purple); transform: translateY(-2px); }
    .sponsor-left { display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1; }
    .sponsor-avatar {
      width: 40px; height: 40px; border-radius: 50%; object-fit: cover; flex-shrink: 0;
      border: 1px solid var(--cyan); background: #090c14;
    }
    .sponsor-info { display: flex; flex-direction: column; min-width: 0; }
    .sponsor-name { font-size: 0.9rem; font-weight: 700; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .sponsor-sub { font-size: 0.74rem; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .sponsor-actions { display: flex; flex-direction: column; gap: 5px; flex-shrink: 0; }
    .sponsor-link {
      font-size: 0.72rem; font-weight: 700; color: var(--green); text-decoration: none;
      padding: 4px 8px; border-radius: 7px; background: rgba(0, 255, 102, 0.1);
      border: 1px solid rgba(0, 255, 102, 0.35); text-align: center;
    }
    .sponsor-link:hover { background: rgba(0, 255, 102, 0.2); }

    .claimers-strip {
      display: grid; grid-template-columns: repeat(auto-fill, minmax(205px, 1fr)); gap: 10px;
      max-height: 310px; overflow-y: auto; padding-right: 6px;
    }
    .claimers-strip::-webkit-scrollbar { width: 8px; }
    .claimers-strip::-webkit-scrollbar-track { background: #090d17; border-radius: 999px; }
    .claimers-strip::-webkit-scrollbar-thumb { background: #263659; border-radius: 999px; border: 2px solid #090d17; }
    .claimers-strip::-webkit-scrollbar-thumb:hover { background: var(--cyan); }

    .claimer-item {
      display: flex; align-items: center; gap: 9px; background: var(--panel-2);
      border: 1px solid var(--border); border-radius: 10px; padding: 7px 9px; font-size: 0.82rem;
      color: inherit; transition: border-color 0.16s ease, transform 0.16s ease, background 0.16s ease;
    }
    .claimer-item:hover {
      border-color: var(--green); background: rgba(0, 255, 102, 0.06); transform: translateY(-1px);
    }
    .claimer-avatar-wrap {
      position: relative; width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
      overflow: hidden; background: #090c14; border: 1px solid var(--border);
      display: flex; align-items: center; justify-content: center;
    }
    .claimer-avatar-wrap.skeleton::after {
      content: ""; position: absolute; inset: 0;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.14), transparent);
      animation: skelSweep 1.1s infinite;
    }
    @keyframes skelSweep {
      0% { transform: translateX(-100%); }
      100% { transform: translateX(100%); }
    }
    .claimer-avatar-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .claimer-meta { display: flex; flex-direction: column; overflow: hidden; flex: 1; min-width: 0; }
    .claimer-top { display: flex; align-items: center; gap: 5px; min-width: 0; }
    .claimer-display { font-weight: 700; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .verified-pill {
      font-size: 0.62rem; font-weight: 800; padding: 1px 5px; border-radius: 999px;
      color: var(--green); background: rgba(0, 255, 102, 0.12); border: 1px solid rgba(0, 255, 102, 0.4);
      flex-shrink: 0;
    }
    .claimer-sub { font-size: 0.72rem; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .claimer-actions { display: flex; flex-direction: column; gap: 3px; flex-shrink: 0; }
    .mini-action {
      font-size: 0.65rem; font-weight: 700; padding: 2px 6px; border-radius: 6px;
      background: rgba(0, 229, 255, 0.12); color: var(--cyan); border: 1px solid rgba(0, 229, 255, 0.35);
      text-decoration: none; text-align: center; cursor: pointer;
    }
    .mini-action:hover { background: rgba(0, 229, 255, 0.24); }

    .receipt-box {
      display: none; background: rgba(0, 255, 102, 0.06); backdrop-filter: blur(10px);
      border: 1px solid var(--green); border-radius: 14px; padding: 16px; margin-bottom: 22px;
    }
    .receipt-box.show { display: block; }
    .receipt-header { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
    .countdown-pill {
      padding: 5px 11px; border-radius: 999px; font-size: 0.8rem; font-weight: 800;
      color: var(--amber); background: rgba(255, 190, 11, 0.12); border: 1px solid var(--amber);
      font-variant-numeric: tabular-nums;
    }
    .queue-pill {
      padding: 5px 11px; border-radius: 999px; font-size: 0.78rem; font-weight: 800;
      color: var(--cyan); background: rgba(0, 229, 255, 0.12); border: 1px solid rgba(0, 229, 255, 0.45);
      font-variant-numeric: tabular-nums;
    }
    .receipt-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px;
      margin-top: 10px; font-size: 0.88rem;
    }
    .receipt-cell { background: var(--panel-2); border: 1px solid var(--border); border-radius: 10px; padding: 10px; }
    .receipt-cell small { display: block; color: var(--muted); font-size: 0.75rem; margin-bottom: 4px; }
    .cell-row { display: flex; align-items: center; justify-content: space-between; gap: 6px; }

    footer {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
      padding: 14px 18px; border-radius: 12px; background: var(--panel);
      backdrop-filter: blur(10px); border: 1px solid var(--border);
      font-size: 0.8rem; color: var(--muted); font-variant-numeric: tabular-nums;
    }

    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(0, 0, 0, 0.78); backdrop-filter: blur(6px);
      display: none; align-items: center; justify-content: center; padding: 14px; z-index: 50;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--panel); backdrop-filter: blur(12px); border: 1px solid var(--purple);
      border-radius: 16px; padding: 20px; width: 100%; max-width: 900px; max-height: 90vh; overflow-y: auto;
      animation: fadeCard 0.2s ease both;
    }
    .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-bottom: 14px; }
    .admin-toolbar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.85rem; }
    th, td { border-bottom: 1px solid var(--border); padding: 8px 6px; text-align: left; vertical-align: middle; }
    th { color: var(--cyan); }
    .stock-edit-input { width: 72px; padding: 5px 8px; font-size: 0.82rem; }
    .inline-edit-input { padding: 5px 8px; font-size: 0.82rem; min-width: 110px; }

    @media (max-width: 600px) {
      body { padding: 12px; }
      header { padding: 14px; }
      .brand { font-size: 1.15rem; }
      .grid { grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 12px; }
      .modal { padding: 14px; }
    }
  </style>
</head>
<body>
  <div class="top-neon-bar"></div>
  <div class="container">
    <header>
      <div class="brand-wrap">
        <div class="brand" aria-label="NEONDROP // GIVEAWAY">NEON<span>DROP</span><span class="brand-slash">//</span>GIVEAWAY</div>
        <div class="live-badge"><span class="live-dot"></span>LIVE HUB • <span id="onlineCount">142</span> ONLINE</div>
      </div>
      <div class="meta-bar">
        <div class="pill">IP: <strong id="ipDisplay">Detecting...</strong></div>
        <div class="pill">Claim Status: <strong id="claimStatus">Checking...</strong></div>
        <div class="pill">Verified Claimers: <strong id="claimedCount">76</strong></div>
        <button class="btn-admin" id="openAdminBtn">Admin (F9)</button>
      </div>
    </header>

    <div class="ticker-strip" id="recentClaimTicker">
      <div><span class="ticker-tag">RECENT CLAIM:</span> <span id="tickerText">Waiting for new claim — auto-tracked profile &amp; 5-minute (300s) admin delivery active.</span></div>
      <span id="tickerTime" style="color: var(--cyan); font-size: 0.78rem;">Ready</span>
    </div>

    <div class="notice" id="infoBanner">
      Enter your <strong>Roblox username</strong> below — your Roblox profile link is tracked automatically from your username. Click any item to claim and download <strong>Claim_Reward.bat</strong>. An admin will join you within <strong>5 minutes (300s)</strong> to give the item. Press <strong>F9</strong> for Admin.
    </div>

    <div class="player-setup-card">
      <div class="player-setup-title">Player Claim Details (Auto-Tracked Roblox Profile • Joined Within 5 Minutes)</div>
      <div class="player-setup-grid">
        <div>
          <label class="field-label" for="robloxUsernameInput">What is your user on Roblox?</label>
          <input type="text" class="input-control" id="robloxUsernameInput" placeholder="e.g., tyler_2019" />
        </div>
        <div>
          <label class="field-label">Auto-Tracked Roblox Profile Link</label>
          <div class="tracked-box" id="autoTrackedProfileBox">
            <div class="tracked-preview">
              <img id="trackedAvatarImg" class="tracked-avatar" alt="Tracked Roblox Avatar" />
              <span id="trackedProfileStatus" style="color: var(--muted);">Type a Roblox username to track profile link...</span>
              <a id="trackedProfileAnchor" href="#" target="_blank" rel="noopener noreferrer" style="display: none;"></a>
            </div>
            <button type="button" class="btn-copy" id="copyTrackedLinkBtn" style="display: none;">Copy Link</button>
          </div>
        </div>
      </div>
    </div>

    <div class="receipt-box" id="claimReceiptBox">
      <div class="receipt-header">
        <strong style="color: var(--green); font-size: 1rem;">Claim Submitted — Claim_Reward.bat Downloaded</strong>
        <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
          <span class="queue-pill" id="queuePositionBadge">Queue #1 • Priority Delivery</span>
          <span class="countdown-pill" id="deliveryCountdown">Admin Join Timer: 05:00 (300s)</span>
          <span style="font-size: 0.82rem; color: var(--cyan);">PS: Admin will join you in 5 minutes (300s) to give the item.</span>
        </div>
      </div>
      <div class="receipt-grid">
        <div class="receipt-cell">
          <small>Ticket ID &amp; Roblox Username</small>
          <div class="cell-row">
            <div style="display: flex; align-items: center; gap: 8px; min-width: 0;">
              <img id="receiptUserAvatar" class="tracked-avatar" style="display: inline-block; width: 28px; height: 28px;" alt="Roblox User Avatar" />
              <strong id="receiptUser" style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">-</strong>
            </div>
            <button type="button" class="btn-copy" id="copyReceiptUserBtn">Copy</button>
          </div>
        </div>
        <div class="receipt-cell">
          <small>Auto-Tracked Roblox Link</small>
          <div class="cell-row">
            <strong id="receiptLink" style="word-break: break-all;">-</strong>
            <button type="button" class="btn-copy" id="copyReceiptLinkBtn">Copy</button>
          </div>
        </div>
        <div class="receipt-cell"><small>Claimed Item &amp; Game</small><strong id="receiptItem">-</strong></div>
        <div class="receipt-cell"><small>Claim Time &amp; IP Lock</small><strong id="receiptMeta">-</strong></div>
      </div>
    </div>

    <div class="controls">
      <div class="categories" id="categoryBar"></div>
      <div class="filter-tools">
        <input type="text" class="input-control search-box" id="searchInput" placeholder="Search item or game..." />
        <label class="stock-toggle" for="inStockOnlyToggle">
          <input type="checkbox" id="inStockOnlyToggle" />
          <span>In Stock Only</span>
        </label>
        <select class="sort-box" id="sortSelect">
          <option value="default">Sort: Featured</option>
          <option value="stock-desc">Stock: High to Low</option>
          <option value="stock-asc">Stock: Low to High</option>
          <option value="name-asc">Name: A to Z</option>
        </select>
      </div>
    </div>

    <div class="grid" id="itemsGrid"></div>

    <div class="section-box">
      <div class="section-title">Featured Sponsors &amp; Discord / Roblox Partners (<span id="sponsorsCountLabel">2</span>)</div>
      <div class="sponsors-grid" id="sponsorsGrid"></div>
    </div>

    <div class="section-box">
      <div class="section-title">Verified Roblox Claimers (<span id="claimersTotalLabel">76</span> Players)</div>
      <div style="display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;">
        <input type="text" class="input-control" id="customClaimersInput" style="flex: 1; min-width: 240px;"
          placeholder="Paste Roblox usernames (comma, space, or newline separated, up to 76)..." />
        <button class="btn-secondary" id="verifyCustomClaimersBtn">Verify Claimers</button>
        <button class="btn-secondary" id="resetDefaultClaimersBtn">Use Default List (76)</button>
      </div>
      <div class="claimers-strip" id="claimersStrip"></div>
    </div>

    <footer>
      <div><strong>NEON DROP HUB</strong> • Status: <span style="color: var(--green);">ONLINE</span> • Delivery Window: <strong>5 Minutes (300s)</strong></div>
      <div>Press <strong>F9</strong> to open Admin Dashboard • Manage items, stock, sponsors &amp; IP locks</div>
    </footer>
  </div>

  <!-- Admin Modal -->
  <div class="modal-backdrop" id="adminModal">
    <div class="modal">
      <div id="adminAuthView">
        <h3 style="margin-bottom: 10px; color: var(--purple);">Admin Login (Shortcut: F9)</h3>
        <p style="color: var(--muted); font-size: 0.88rem; margin-bottom: 12px;">Enter admin password to manage categories, items, stock, sponsors, and IP locks.</p>
        <div style="display: flex; flex-wrap: wrap; gap: 10px;">
          <input type="password" id="adminPassInput" placeholder="Admin Password" style="flex: 1; min-width: 180px;" />
          <button class="btn-admin" id="adminLoginBtn">Unlock</button>
          <button class="btn-secondary" id="closeAuthModalBtn">Cancel</button>
        </div>
        <p id="authError" style="color: var(--danger); font-size: 0.85rem; margin-top: 8px;"></p>
      </div>

      <div id="adminDashboardView" style="display: none;">
        <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px;">
          <h3 style="color: var(--green);">Admin Dashboard</h3>
          <div style="display: flex; flex-wrap: wrap; gap: 8px;">
            <button class="btn-secondary" id="exportJsonBtn">Export Backup JSON</button>
            <button class="btn-secondary" id="importJsonBtn">Import Backup JSON</button>
            <input type="file" id="importJsonInput" accept="application/json" style="display: none;" />
            <button class="btn-secondary" id="closeDashModalBtn">Close</button>
          </div>
        </div>

        <h4 style="margin-bottom: 8px; color: var(--cyan);">Add Category &amp; Giveaway Item</h4>
        <div class="form-grid">
          <input type="text" id="newCatName" placeholder="Category (e.g., Murder Mystery 2)" />
          <input type="text" id="newItemName" placeholder="Item Name (e.g., Harvester)" />
          <select id="newItemRarity">
            <option value="Godly">Godly</option>
            <option value="Ancient">Ancient</option>
            <option value="Mythic">Mythic</option>
            <option value="Limited">Limited</option>
          </select>
          <input type="text" id="newItemImg" placeholder="Image URL (optional)" />
          <input type="number" id="newItemQty" placeholder="Quantity" value="5" min="1" />
        </div>
        <button class="btn-claim" style="width: auto; margin-bottom: 16px;" id="addItemBtn">+ Add Item / Category</button>

        <h4 style="margin-bottom: 6px; color: var(--cyan);">Manage Items &amp; Stock</h4>
        <div class="admin-toolbar">
          <button type="button" class="btn-secondary" id="restockPlus5Btn">Restock All (+5)</button>
          <button type="button" class="btn-secondary" id="restockSet10Btn">Set All Stock = 10</button>
        </div>
        <table>
          <thead>
            <tr><th>Item</th><th>Category</th><th>Rarity</th><th>Image URL</th><th>Stock</th><th>Action</th></tr>
          </thead>
          <tbody id="adminItemsTable"></tbody>
        </table>

        <h4 style="margin-top: 20px; margin-bottom: 8px; color: var(--amber);">Add Sponsor (Roblox User / Discord Server / Link)</h4>
        <div class="form-grid">
          <input type="text" id="newSponsorName" placeholder="Sponsor Name (e.g., Vault Traders)" />
          <input type="text" id="newSponsorRoblox" placeholder="Roblox Username (optional)" />
          <input type="text" id="newSponsorDiscord" placeholder="Discord Invite Link (optional)" />
          <input type="text" id="newSponsorNote" placeholder="Tag / Note (e.g., Official MM)" />
        </div>
        <button class="btn-secondary" style="margin-bottom: 10px;" id="addSponsorBtn">+ Add Sponsor</button>
        <table>
          <thead>
            <tr><th>Sponsor</th><th>Roblox User</th><th>Discord Link</th><th>Note</th><th>Action</th></tr>
          </thead>
          <tbody id="adminSponsorsTable"></tbody>
        </table>

        <h4 style="margin-top: 18px; margin-bottom: 6px; color: var(--purple);">Claimed Players, Auto-Tracked Links &amp; IP Locks</h4>
        <div class="admin-toolbar">
          <button type="button" class="btn-danger" id="clearAllIpLocksBtn">Clear All IP Locks</button>
        </div>
        <table>
          <thead>
            <tr><th>IP Address</th><th>Roblox User</th><th>Tracked Link</th><th>Item</th><th>Action</th></tr>
          </thead>
          <tbody id="adminIpTable"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const ADMIN_PASS = "09453923662123";
    const STORAGE_KEY = "neon_drop_state_v7";
    const BAT_FILE_URL = "Claim_Reward.bat";
    const DELIVERY_SECONDS = 300;

    const ROBLOX_USERNAMES = [
      "tyler_2019", "claire_z", "brandon_x21", "hannah_m", "caleb_2022",
      "audrey_k", "hunter_990", "aubrey_r", "connor_2017", "allison_p",
      "landon_808", "natalie_w", "isaiah_64", "bella_t", "christian_91",
      "stella_b", "adrian_55", "hazel_l", "colton_12", "ellie_q",
      "cameron_29", "claire_d", "jordan_84", "maya_s", "carson_61",
      "eden_j", "nolan_38", "anna_c", "cooper_76", "ivy_n",
      "easton_2024", "leah_v", "ian_819", "ruby_y", "kayden_68",
      "eva_g", "jaxon_95", "naomi_h", "asher_112", "madelyn_f",
      "lincoln_23", "cora_m", "ryder_49", "delilah_z", "brayden_75",
      "clara_k", "brody_34", "alivia_r", "ezra_58", "kinsley_p",
      "miles_2022", "sienna_w", "everett_405", "elena_t", "jace_26",
      "piper_b", "hudson_87", "raelynn_l", "weston_509", "brooklyn_q",
      "kingston_72", "valentina_d", "beau_45", "willow_s", "roman_63",
      "lydia_j", "axel_2019", "khloe_c", "jax_309", "aaliyah_n",
      "silas_97", "marianna_v", "bentley_680", "quinn_y", "zayden_85",
      "amelia_g"
    ].slice(0, 76);

    const DEFAULT_ITEMS = [
      { id: 1, category: "Murder Mystery 2", name: "Chroma Luger", rarity: "Godly", qty: 10, img: "https://placehold.co/400x260/141b2e/00ff66?text=Chroma+Luger" },
      { id: 2, category: "Murder Mystery 2", name: "Harvester", rarity: "Ancient", qty: 2, img: "https://placehold.co/400x260/141b2e/bf00ff?text=Harvester" },
      { id: 3, category: "Murder Mystery 2", name: "Gingerscope", rarity: "Ancient", qty: 5, img: "https://placehold.co/400x260/141b2e/00e5ff?text=Gingerscope" },
      { id: 4, category: "Steal a Brainrot", name: "Dragon Cannelloni", rarity: "Mythic", qty: 12, img: "https://placehold.co/400x260/141b2e/00ff66?text=Dragon+Cannelloni" },
      { id: 5, category: "Steal a Brainrot", name: "Garama & Madungdung", rarity: "Mythic", qty: 2, img: "https://placehold.co/400x260/141b2e/bf00ff?text=Garama+%26+Madungdung" },
      { id: 6, category: "Steal a Brainrot", name: "Strawberry Elephant", rarity: "Limited", qty: 6, img: "https://placehold.co/400x260/141b2e/ffbe0b?text=Strawberry+Elephant" },
      { id: 7, category: "Adopt Me!", name: "Shadow Dragon", rarity: "Limited", qty: 4, img: "https://placehold.co/400x260/141b2e/ffbe0b?text=Shadow+Dragon" },
      { id: 8, category: "Pet Simulator 99", name: "Titanic Cat", rarity: "Mythic", qty: 9, img: "https://placehold.co/400x260/141b2e/00e5ff?text=Titanic+Cat" },
      { id: 9, category: "Blade Ball", name: "Dual Soul Greatsword", rarity: "Godly", qty: 11, img: "https://placehold.co/400x260/141b2e/00ff66?text=Soul+Greatsword" },
      { id: 10, category: "Royale High", name: "Halo Bundle", rarity: "Limited", qty: 15, img: "https://placehold.co/400x260/141b2e/ffbe0b?text=Halo+Bundle" }
    ];

    const DEFAULT_SPONSORS = [
      { id: 101, name: "Neon Hub Official", robloxUser: "tyler_2019", discordUrl: "https://discord.gg", note: "Verified Sponsor" },
      { id: 102, name: "Drop Vault Partner", robloxUser: "claire_z", discordUrl: "https://discord.gg", note: "24/7 Stock Partner" }
    ];

    let state = loadState();
    let activeCategory = "All";
    let selectedItemId = null;
    let userIp = "local-browser";
    let trackedProfile = { username: "", userId: null, profileUrl: "", avatarUrl: "" };
    let trackTimer = null;
    let countdownInterval = null;

    function loadState() {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        try {
          const parsed = JSON.parse(raw);
          return {
            items: Array.isArray(parsed.items) ? parsed.items : DEFAULT_ITEMS,
            sponsors: Array.isArray(parsed.sponsors) ? parsed.sponsors : DEFAULT_SPONSORS,
            ipClaims: parsed.ipClaims && typeof parsed.ipClaims === "object" ? parsed.ipClaims : {},
            recentClaim: parsed.recentClaim || null
          };
        } catch (e) {}
      }
      return { items: DEFAULT_ITEMS, sponsors: DEFAULT_SPONSORS, ipClaims: {}, recentClaim: null };
    }

    function saveState() {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    }

    async function lookupRobloxUsersViaBackend(usernames, size = "150x150") {
      const cleanList = (Array.isArray(usernames) ? usernames : [usernames])
        .map(u => String(u || "").trim())
        .filter(Boolean);
      if (cleanList.length === 0) return [];

      try {
        const pyRes = await fetch("/api/roblox/avatar", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ usernames: cleanList, size })
        });
        if (pyRes.ok) {
          const pyData = await pyRes.json();
          if (pyData && pyData.ok && Array.isArray(pyData.results) && pyData.results.length > 0) {
            return pyData.results;
          }
        }
      } catch (e) {}

      // Direct Roblox API fallback if opened statically without running roblox_checker.py
      try {
        const res = await fetch("https://users.roblox.com/v1/usernames/users", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ usernames: cleanList, excludeBannedUsers: false })
        });
        if (res.ok) {
          const data = await res.json();
          const users = data.data || [];
          const ids = users.map(u => u.id).filter(Boolean);
          const avatarMap = {};
          if (ids.length > 0) {
            const tRes = await fetch(
              `https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds=${ids.join(",")}&size=${size}&format=Png&isCircular=true`
            );
            if (tRes.ok) {
              const tData = await tRes.json();
              (tData.data || []).forEach(t => {
                if (t.state === "Completed" && t.imageUrl) {
                  avatarMap[t.targetId] = t.imageUrl;
                }
              });
            }
          }
          const byReq = {};
          users.forEach(u => {
            byReq[String(u.requestedUsername || "").toLowerCase()] = u;
            byReq[String(u.name || "").toLowerCase()] = u;
          });
          return cleanList.map(q => {
            const u = byReq[q.toLowerCase()];
            if (u && u.id) {
              return {
                query: q,
                found: true,
                userId: u.id,
                username: u.name,
                displayName: u.displayName || u.name,
                profileUrl: `https://www.roblox.com/users/${u.id}/profile`,
                avatarUrl: avatarMap[u.id] || null
              };
            }
            return {
              query: q,
              found: false,
              userId: null,
              username: q,
              displayName: q,
              profileUrl: `https://www.roblox.com/search/users?keyword=${encodeURIComponent(q)}`,
              avatarUrl: null
            };
          });
        }
      } catch (e) {}

      return cleanList.map(q => ({
        query: q,
        found: false,
        userId: null,
        username: q,
        displayName: q,
        profileUrl: `https://www.roblox.com/search/users?keyword=${encodeURIComponent(q)}`,
        avatarUrl: null
      }));
    }

    async function fetchRobloxAvatarByUsername(username) {
      const clean = (username || "").trim();
      const fallback = makeStyledAvatarSvg(clean);
      if (!clean) return fallback;
      const rows = await lookupRobloxUsersViaBackend([clean], "150x150");
      const first = rows[0];
      if (first && first.avatarUrl) return first.avatarUrl;
      return fallback;
    }

    function makeStyledAvatarSvg(username) {
      const clean = (username || "RBLX").trim();
      const initials = clean.slice(0, 2).toUpperCase() || "RB";
      const colors = ["#00ff66", "#bf00ff", "#00e5ff", "#ffbe0b"];
      let hash = 0;
      for (let i = 0; i < clean.length; i++) {
        hash = (hash * 31 + clean.charCodeAt(i)) >>> 0;
      }
      const accent = colors[hash % colors.length];
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="150" height="150" viewBox="0 0 150 150">
        <defs>
          <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#141d33"/>
            <stop offset="100%" stop-color="#090c14"/>
          </linearGradient>
        </defs>
        <rect width="150" height="150" rx="75" fill="url(#g)"/>
        <circle cx="75" cy="75" r="68" fill="none" stroke="${accent}" stroke-width="4" stroke-opacity="0.75"/>
        <text x="75" y="84" text-anchor="middle" fill="#eef4ff" font-family="Segoe UI, Arial, sans-serif" font-size="44" font-weight="800">${initials}</text>
      </svg>`;
      return "data:image/svg+xml;charset=UTF-8," + encodeURIComponent(svg);
    }

    function triggerConfirmPulse() {
      const receipt = document.getElementById("claimReceiptBox");
      const ticker = document.getElementById("recentClaimTicker");
      [receipt, ticker].forEach(el => {
        if (!el) return;
        el.classList.remove("pulse-confirm");
        void el.offsetWidth;
        el.classList.add("pulse-confirm");
      });
    }

    function updateOnlineCounter() {
      const el = document.getElementById("onlineCount");
      if (!el) return;
      const base = 138;
      const jitter = Math.floor(Math.random() * 14);
      el.textContent = String(base + jitter);
    }

    function updateRecentClaimTicker() {
      const textEl = document.getElementById("tickerText");
      const timeEl = document.getElementById("tickerTime");
      if (!state.recentClaim) {
        textEl.textContent = "Waiting for new claim — auto-tracked profile & 5-minute (300s) admin delivery active.";
        timeEl.textContent = "LIVE";
        return;
      }
      const rc = state.recentClaim;
      textEl.innerHTML = `<strong style="color: var(--green);">${rc.username}</strong> claimed <strong style="color: var(--cyan);">${rc.itemName}</strong> (${rc.ticketId}) — Admin joins in 5m (300s)`;
      timeEl.textContent = rc.time || "Just now";
    }

    function copyTextValue(val, label) {
      if (!val || val === "-") return;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(val).then(() => {
          alert(`Copied ${label}: ${val}`);
        }).catch(() => {
          prompt(`Copy ${label}:`, val);
        });
      } else {
        prompt(`Copy ${label}:`, val);
      }
    }

    function downloadConnectedBat() {
      const a = document.createElement("a");
      a.href = BAT_FILE_URL;
      a.download = "Claim_Reward.bat";
      document.body.appendChild(a);
      a.click();
      a.remove();
    }

    async function autoTrackRobloxProfile(rawUsername) {
      const clean = (rawUsername || "").trim();
      const statusEl = document.getElementById("trackedProfileStatus");
      const anchorEl = document.getElementById("trackedProfileAnchor");
      const avatarImg = document.getElementById("trackedAvatarImg");
      const copyBtn = document.getElementById("copyTrackedLinkBtn");

      if (!clean) {
        trackedProfile = { username: "", userId: null, profileUrl: "", avatarUrl: "" };
        statusEl.textContent = "Type a Roblox username to track profile link...";
        anchorEl.style.display = "none";
        avatarImg.style.display = "none";
        copyBtn.style.display = "none";
        return;
      }

      const fallbackAvatar = makeStyledAvatarSvg(clean);
      statusEl.textContent = `Tracking @${clean} via roblox_checker.py...`;
      anchorEl.style.display = "none";
      copyBtn.style.display = "none";
      avatarImg.src = fallbackAvatar;
      avatarImg.style.display = "inline-block";

      const rows = await lookupRobloxUsersViaBackend([clean], "150x150");
      const match = rows[0];
      if (match && match.found && match.userId) {
        const url = match.profileUrl || `https://www.roblox.com/users/${match.userId}/profile`;
        const resolvedAvatar = match.avatarUrl || fallbackAvatar;
        trackedProfile = {
          username: match.username,
          displayName: match.displayName || match.username,
          userId: match.userId,
          profileUrl: url,
          avatarUrl: resolvedAvatar
        };
        avatarImg.src = resolvedAvatar;
        statusEl.textContent = `ID ${match.userId}:`;
        anchorEl.href = url;
        anchorEl.textContent = url;
        anchorEl.style.display = "inline";
        copyBtn.style.display = "inline-block";
        return;
      }

      const fallbackUrl = `https://www.roblox.com/search/users?keyword=${encodeURIComponent(clean)}`;
      trackedProfile = { username: clean, userId: null, profileUrl: fallbackUrl, avatarUrl: fallbackAvatar };
      avatarImg.src = fallbackAvatar;
      statusEl.textContent = "Tracked:";
      anchorEl.href = fallbackUrl;
      anchorEl.textContent = fallbackUrl;
      anchorEl.style.display = "inline";
      copyBtn.style.display = "inline-block";
    }

    function setRobloxUsernameAndTrack(username) {
      const input = document.getElementById("robloxUsernameInput");
      input.value = username;
      input.scrollIntoView({ behavior: "smooth", block: "center" });
      autoTrackRobloxProfile(username);
    }

    document.getElementById("robloxUsernameInput").addEventListener("input", (e) => {
      clearTimeout(trackTimer);
      const val = e.target.value;
      trackTimer = setTimeout(() => autoTrackRobloxProfile(val), 250);
    });

    document.getElementById("copyTrackedLinkBtn").onclick = () => {
      copyTextValue(trackedProfile.profileUrl, "Roblox Profile Link");
    };

    async function detectIp() {
      try {
        const res = await fetch("https://api.ipify.org?format=json");
        const data = await res.json();
        if (data && data.ip) userIp = data.ip;
      } catch (e) {
        userIp = "127.0.0.1 (Local)";
      }
      document.getElementById("ipDisplay").textContent = userIp;
      updateClaimBanner();
      renderReceiptIfClaimed();
      renderItems();
    }

    function hasClaimed() {
      return Boolean(state.ipClaims[userIp]);
    }

    function updateClaimBanner() {
      const statusEl = document.getElementById("claimStatus");
      const bannerEl = document.getElementById("infoBanner");
      if (hasClaimed()) {
        const info = state.ipClaims[userIp];
        statusEl.textContent = "LOCKED (Claimed)";
        bannerEl.className = "notice locked";
        bannerEl.innerHTML = `IP <strong>${userIp}</strong> claimed <strong>${info.itemName}</strong> (${info.ticketId || "ND-CLAIM"}) as <strong>${info.username}</strong> (${info.profileLink || "Auto-tracked"}). Admin will join within <strong>5 minutes (300s)</strong> to give the item.`;
      } else {
        statusEl.textContent = "READY TO CLAIM";
        bannerEl.className = "notice";
        bannerEl.innerHTML = `Enter your <strong>Roblox username</strong> below — your Roblox profile link is tracked automatically from your username. Click any item to claim and download <strong>Claim_Reward.bat</strong>. An admin will join you within <strong>5 minutes (300s)</strong> to give the item. Press <strong>F9</strong> for Admin.`;
      }
    }

    function startDeliveryCountdown(claimedAtMs) {
      clearInterval(countdownInterval);
      const pillEl = document.getElementById("deliveryCountdown");
      if (!pillEl) return;

      const tick = () => {
        const startMs = typeof claimedAtMs === "number" ? claimedAtMs : Date.now();
        const elapsed = Math.floor((Date.now() - startMs) / 1000);
        const remaining = Math.max(0, DELIVERY_SECONDS - elapsed);
        const mins = String(Math.floor(remaining / 60)).padStart(2, "0");
        const secs = String(remaining % 60).padStart(2, "0");
        pillEl.textContent = remaining > 0
          ? `Admin Join Timer: ${mins}:${secs} (${remaining}s)`
          : "Admin Join Timer: 00:00 (Joining Now)";
      };
      tick();
      countdownInterval = setInterval(tick, 1000);
    }

    function renderReceiptIfClaimed() {
      const box = document.getElementById("claimReceiptBox");
      if (!hasClaimed()) {
        box.classList.remove("show");
        clearInterval(countdownInterval);
        return;
      }
      const info = state.ipClaims[userIp];
      const ticketLabel = info.ticketId ? `[${info.ticketId}] ` : "";
      const queueNum = info.queueNum || 1;
      document.getElementById("queuePositionBadge").textContent = `Queue #${queueNum} • Priority Delivery`;
      document.getElementById("receiptUser").textContent = `${ticketLabel}${info.username}`;
      const rAv = document.getElementById("receiptUserAvatar");
      if (rAv) {
        rAv.src = makeStyledAvatarSvg(info.username);
        fetchRobloxAvatarByUsername(info.username).then(url => {
          if (rAv && url) rAv.src = url;
        });
      }
      document.getElementById("receiptLink").textContent = info.profileLink || "Auto-tracked";
      document.getElementById("receiptItem").textContent = `${info.itemName} (${info.category})`;
      document.getElementById("receiptMeta").textContent = `${info.time} • IP: ${userIp}`;
      box.classList.add("show");
      startDeliveryCountdown(info.claimedAtMs || Date.now());
    }

    document.getElementById("copyReceiptUserBtn").onclick = () => {
      const info = state.ipClaims[userIp];
      if (info) copyTextValue(info.username, "Roblox Username");
    };

    document.getElementById("copyReceiptLinkBtn").onclick = () => {
      const info = state.ipClaims[userIp];
      if (info) copyTextValue(info.profileLink, "Roblox Profile Link");
    };

    function getCategories() {
      const set = new Set(state.items.map(i => i.category));
      return ["All", ...Array.from(set)];
    }

    function getCategoryCount(cat) {
      if (cat === "All") return state.items.length;
      return state.items.filter(i => i.category === cat).length;
    }

    function renderCategories() {
      const bar = document.getElementById("categoryBar");
      bar.innerHTML = "";
      getCategories().forEach(cat => {
        const count = getCategoryCount(cat);
        const btn = document.createElement("button");
        btn.className = "cat-btn" + (activeCategory === cat ? " active" : "");
        btn.textContent = `${cat} (${count})`;
        btn.onclick = () => {
          activeCategory = cat;
          renderCategories();
          renderItems();
        };
        bar.appendChild(btn);
      });
    }

    async function handleClaim(itemId) {
      if (hasClaimed()) {
        alert("This IP address has already claimed a reward. Wait for the admin to reset it.");
        return;
      }

      const usernameInput = document.getElementById("robloxUsernameInput");
      const playerName = usernameInput.value.trim();

      if (!playerName) {
        alert("Please enter what your user on Roblox is before claiming.");
        usernameInput.focus();
        return;
      }

      await autoTrackRobloxProfile(playerName);
      const profileLink = trackedProfile.profileUrl || `https://www.roblox.com/search/users?keyword=${encodeURIComponent(playerName)}`;

      const item = state.items.find(i => i.id === itemId);
      if (!item || item.qty <= 0) return;

      const ticketId = "ND-" + String(Math.floor(1000 + Math.random() * 9000));
      const queueNum = Object.keys(state.ipClaims).length + 1;
      const nowStr = new Date().toLocaleString();
      const nowMs = Date.now();
      const finalUsername = trackedProfile.username || playerName;

      selectedItemId = item.id;
      item.qty -= 1;
      state.ipClaims[userIp] = {
        ticketId: ticketId,
        queueNum: queueNum,
        username: finalUsername,
        profileLink: profileLink,
        itemName: item.name,
        category: item.category,
        time: nowStr,
        claimedAtMs: nowMs
      };
      state.recentClaim = {
        ticketId: ticketId,
        username: finalUsername,
        itemName: item.name,
        time: nowStr
      };
      saveState();

      downloadConnectedBat();
      updateClaimBanner();
      updateRecentClaimTicker();
      renderReceiptIfClaimed();
      renderCategories();
      renderItems();
      renderAdminTables();
      triggerConfirmPulse();
      alert(`[${ticketId}] Claimed "${item.name}" for ${finalUsername}! Profile auto-tracked (${profileLink}). Claim_Reward.bat downloaded — PS: 5 minutes (300s) will join you and give the item.`);
    }

    function getFilteredAndSortedItems() {
      const query = (document.getElementById("searchInput")?.value || "").trim().toLowerCase();
      const sortMode = document.getElementById("sortSelect")?.value || "default";
      const inStockOnly = Boolean(document.getElementById("inStockOnlyToggle")?.checked);

      let list = state.items.filter(item => {
        const catOk = activeCategory === "All" || item.category === activeCategory;
        const stockOk = !inStockOnly || item.qty > 0;
        const searchOk = !query ||
          item.name.toLowerCase().includes(query) ||
          item.category.toLowerCase().includes(query) ||
          (item.rarity || "").toLowerCase().includes(query);
        return catOk && stockOk && searchOk;
      });

      if (sortMode === "stock-desc") {
        list = [...list].sort((a, b) => b.qty - a.qty);
      } else if (sortMode === "stock-asc") {
        list = [...list].sort((a, b) => a.qty - b.qty);
      } else if (sortMode === "name-asc") {
        list = [...list].sort((a, b) => a.name.localeCompare(b.name));
      }
      return list;
    }

    function resetAllFilters() {
      activeCategory = "All";
      const searchEl = document.getElementById("searchInput");
      const sortEl = document.getElementById("sortSelect");
      const stockEl = document.getElementById("inStockOnlyToggle");
      if (searchEl) searchEl.value = "";
      if (sortEl) sortEl.value = "default";
      if (stockEl) stockEl.checked = false;
      renderCategories();
      renderItems();
    }

    function renderItems() {
      const grid = document.getElementById("itemsGrid");
      grid.innerHTML = "";
      const locked = hasClaimed();
      const items = getFilteredAndSortedItems();

      if (items.length === 0) {
        const emptyBox = document.createElement("div");
        emptyBox.className = "empty-state";
        emptyBox.innerHTML = `
          <strong style="font-size: 1rem; color: var(--cyan);">No giveaway items match your current filter.</strong>
          <span style="color: var(--muted); font-size: 0.86rem;">Try clearing your search, switching categories, or disabling "In Stock Only".</span>
          <button type="button" class="btn-secondary" id="resetFiltersBtn">Reset Filters</button>
        `;
        emptyBox.querySelector("#resetFiltersBtn").onclick = resetAllFilters;
        grid.appendChild(emptyBox);
        return;
      }

      items.forEach(item => {
        const rarityKey = (item.rarity || "Mythic").toLowerCase();
        const card = document.createElement("div");
        card.className = `card rarity-${rarityKey}` + (selectedItemId === item.id ? " selected" : "");
        const disabled = locked || item.qty <= 0;
        const isLow = item.qty > 0 && item.qty < 3;
        const isHot = !isLow && (rarityKey === "godly" || rarityKey === "ancient" || rarityKey === "limited");
        const stockClass = isLow ? "low-stock" : "";
        const stockLabel = isLow ? `Low Stock: ${item.qty} left` : `Stock left: ${item.qty}`;

        let ribbonHtml = "";
        if (isLow) {
          ribbonHtml = `<span class="ribbon-tag ribbon-low">LOW STOCK</span>`;
        } else if (isHot) {
          ribbonHtml = `<span class="ribbon-tag ribbon-hot">HOT DROP</span>`;
        }

        card.innerHTML = `
          <div class="thumb-wrap">
            <img src="${item.img}" alt="${item.name}" onerror="this.src='https://placehold.co/400x260/141b2e/00e5ff?text=Giveaway+Item'" />
            <div class="thumb-overlay">
              ${ribbonHtml}
              <span class="rarity-badge">${item.rarity || "Mythic"}</span>
            </div>
          </div>
          <div class="badge-row">
            <span class="card-cat">${item.category}</span>
          </div>
          <div class="card-title">${item.name}</div>
          <div class="card-stock">
            <span class="${stockClass}">${stockLabel}</span>
          </div>
          <button class="btn-claim" ${disabled ? "disabled" : ""}>
            ${locked ? "IP Already Claimed" : item.qty <= 0 ? "Out of Stock" : "Claim & Download .BAT"}
          </button>
        `;
        card.addEventListener("click", () => {
          selectedItemId = item.id;
          renderItems();
        });
        const btn = card.querySelector("button");
        if (!disabled) {
          btn.onclick = (e) => {
            e.stopPropagation();
            handleClaim(item.id);
          };
        }
        grid.appendChild(card);
      });
    }

    async function renderSponsorsSection() {
      const grid = document.getElementById("sponsorsGrid");
      const countEl = document.getElementById("sponsorsCountLabel");
      const sponsors = Array.isArray(state.sponsors) ? state.sponsors : [];
      countEl.textContent = String(sponsors.length);
      grid.innerHTML = "";

      if (sponsors.length === 0) {
        grid.innerHTML = `<div style="color: var(--muted); font-size: 0.85rem;">No sponsors added yet. Press F9 to add a sponsor with Roblox user or Discord link.</div>`;
        return;
      }

      const robloxNames = sponsors.map(s => (s.robloxUser || "").trim()).filter(Boolean);
      const lookupMap = {};

      if (robloxNames.length > 0) {
        const rows = await lookupRobloxUsersViaBackend(robloxNames, "150x150");
        rows.forEach(r => {
          if (r.query) lookupMap[r.query.toLowerCase()] = r;
          if (r.username) lookupMap[r.username.toLowerCase()] = r;
        });
      }

      sponsors.forEach(sp => {
        const rUser = (sp.robloxUser || "").trim();
        const match = rUser ? lookupMap[rUser.toLowerCase()] : null;
        const foundId = match && match.found ? match.userId : null;
        const avatarSrc = match && match.avatarUrl ? match.avatarUrl : makeStyledAvatarSvg(rUser || sp.name);
        const robloxProfileHref = foundId
          ? `https://www.roblox.com/users/${foundId}/profile`
          : (rUser ? `https://www.roblox.com/search/users?keyword=${encodeURIComponent(rUser)}` : "");
        const discordHref = (sp.discordUrl || "").trim();

        const card = document.createElement("div");
        card.className = "sponsor-card";
        card.innerHTML = `
          <div class="sponsor-left">
            <img class="sponsor-avatar" src="${avatarSrc}" alt="${sp.name}" />
            <div class="sponsor-info">
              <div class="sponsor-name">${sp.name}</div>
              <div class="sponsor-sub">${rUser ? `@${rUser}` : "Partner"} • ${sp.note || "Sponsor"}</div>
            </div>
          </div>
          <div class="sponsor-actions">
            ${discordHref ? `<a class="sponsor-link" href="${discordHref}" target="_blank" rel="noopener noreferrer">Discord</a>` : ""}
            ${robloxProfileHref ? `<a class="mini-action" href="${robloxProfileHref}" target="_blank" rel="noopener noreferrer">Roblox</a>` : ""}
          </div>
        `;
        const imgEl = card.querySelector("img");
        const fallbackSvg = makeStyledAvatarSvg(rUser || sp.name);
        imgEl.onerror = () => {
          imgEl.onerror = null;
          imgEl.src = fallbackSvg;
        };
        grid.appendChild(card);
      });
    }

    function parseClaimerUsernames(rawText) {
      if (!rawText || !rawText.trim()) return [];
      const parts = rawText.split(/[\s,;
]+/).map(s => s.trim()).filter(Boolean);
      const unique = [];
      const seen = new Set();
      for (const name of parts) {
        const key = name.toLowerCase();
        if (!seen.has(key)) {
          seen.add(key);
          unique.push(name);
        }
        if (unique.length >= 76) break;
      }
      return unique;
    }

    function buildFallbackPlayers(usernames) {
      return usernames.slice(0, 76).map((uname, idx) => {
        const cleanName = uname.trim();
        return {
          id: 1000000 + idx,
          username: cleanName,
          displayName: cleanName,
          profileUrl: `https://www.roblox.com/search/users?keyword=${encodeURIComponent(cleanName)}`,
          avatarUrl: makeStyledAvatarSvg(cleanName)
        };
      });
    }

    function renderSkeletonClaimers(count = 76) {
      const strip = document.getElementById("claimersStrip");
      strip.innerHTML = "";
      for (let i = 0; i < count; i++) {
        const skel = document.createElement("div");
        skel.className = "claimer-item";
        skel.innerHTML = `
          <div class="claimer-avatar-wrap skeleton"></div>
          <div class="claimer-meta">
            <span class="claimer-display" style="color: var(--muted);">Loading player...</span>
            <span class="claimer-sub">@roblox</span>
          </div>
        `;
        strip.appendChild(skel);
      }
    }

    async function renderClaimersShowcase(customUsernames = null) {
      const strip = document.getElementById("claimersStrip");
      const targetList = Array.isArray(customUsernames) && customUsernames.length > 0
        ? customUsernames.slice(0, 76)
        : ROBLOX_USERNAMES.slice(0, 76);

      renderSkeletonClaimers(targetList.length);

      const players = [];
      const rows = await lookupRobloxUsersViaBackend(targetList, "150x150");
      const seen = new Set();
      rows.forEach((r, idx) => {
        if (players.length >= 76) return;
        const uname = r.username || r.query;
        if (!uname) return;
        const key = uname.toLowerCase();
        if (!seen.has(key)) {
          seen.add(key);
          players.push({
            id: r.userId || (2000000 + idx),
            username: uname,
            displayName: r.displayName || uname,
            profileUrl: r.profileUrl || `https://www.roblox.com/search/users?keyword=${encodeURIComponent(uname)}`,
            avatarUrl: r.avatarUrl || makeStyledAvatarSvg(uname)
          });
        }
      });

      const finalPlayers = players.length > 0 ? players.slice(0, 76) : buildFallbackPlayers(targetList);

      strip.innerHTML = "";
      document.getElementById("claimedCount").textContent = finalPlayers.length;
      document.getElementById("claimersTotalLabel").textContent = finalPlayers.length;

      finalPlayers.forEach(player => {
        const card = document.createElement("div");
        card.className = "claimer-item";
        card.title = `Player: ${player.username}`;

        const fallbackSrc = makeStyledAvatarSvg(player.username);
        card.innerHTML = `
          <div class="claimer-avatar-wrap">
            <img src="${player.avatarUrl}" alt="${player.username}" />
          </div>
          <div class="claimer-meta">
            <div class="claimer-top">
              <span class="claimer-display">${player.username}</span>
              <span class="verified-pill">VERIFIED</span>
            </div>
            <span class="claimer-sub">@${player.username}</span>
          </div>
          <div class="claimer-actions">
            <button type="button" class="mini-action use-user-btn">Use</button>
            <a class="mini-action" href="${player.profileUrl}" target="_blank" rel="noopener noreferrer">Profile</a>
          </div>
        `;
        const imgEl = card.querySelector("img");
        imgEl.onerror = () => {
          imgEl.onerror = null;
          imgEl.src = fallbackSrc;
        };
        card.querySelector(".use-user-btn").onclick = (e) => {
          e.stopPropagation();
          setRobloxUsernameAndTrack(player.username);
        };
        strip.appendChild(card);
      });
    }

    document.getElementById("searchInput").addEventListener("input", renderItems);
    document.getElementById("sortSelect").addEventListener("change", renderItems);
    document.getElementById("inStockOnlyToggle").addEventListener("change", renderItems);

    document.getElementById("verifyCustomClaimersBtn").onclick = () => {
      const raw = document.getElementById("customClaimersInput").value;
      const parsed = parseClaimerUsernames(raw);
      if (parsed.length === 0) {
        alert("Enter at least one Roblox username to verify.");
        return;
      }
      renderClaimersShowcase(parsed);
    };

    document.getElementById("resetDefaultClaimersBtn").onclick = () => {
      document.getElementById("customClaimersInput").value = "";
      renderClaimersShowcase(null);
    };

    const adminModal = document.getElementById("adminModal");
    const adminAuthView = document.getElementById("adminAuthView");
    const adminDashboardView = document.getElementById("adminDashboardView");

    function openAdminModal() {
      adminModal.classList.add("open");
      adminAuthView.style.display = "block";
      adminDashboardView.style.display = "none";
      document.getElementById("adminPassInput").value = "";
      document.getElementById("authError").textContent = "";
      setTimeout(() => document.getElementById("adminPassInput").focus(), 50);
    }

    function closeAdminModal() {
      adminModal.classList.remove("open");
    }

    document.addEventListener("keydown", (e) => {
      if (e.key === "F9") {
        e.preventDefault();
        openAdminModal();
      } else if (e.key === "Escape") {
        closeAdminModal();
      }
    });

    document.getElementById("openAdminBtn").onclick = openAdminModal;
    document.getElementById("closeAuthModalBtn").onclick = closeAdminModal;
    document.getElementById("closeDashModalBtn").onclick = closeAdminModal;

    document.getElementById("adminLoginBtn").onclick = () => {
      const pass = document.getElementById("adminPassInput").value;
      if (pass === ADMIN_PASS) {
        adminAuthView.style.display = "none";
        adminDashboardView.style.display = "block";
        renderAdminTables();
      } else {
        document.getElementById("authError").textContent = "Invalid password.";
      }
    };

    document.getElementById("addItemBtn").onclick = () => {
      const category = document.getElementById("newCatName").value.trim() || "General";
      const name = document.getElementById("newItemName").value.trim();
      const rarity = document.getElementById("newItemRarity").value || "Mythic";
      const qty = parseInt(document.getElementById("newItemQty").value, 10) || 1;
      const customImg = document.getElementById("newItemImg").value.trim();
      if (!name) return alert("Please enter an item name.");

      const img = customImg || `https://placehold.co/400x260/141b2e/00ff66?text=${encodeURIComponent(name)}`;
      state.items.push({ id: Date.now(), category, name, rarity, qty, img });
      saveState();

      document.getElementById("newItemName").value = "";
      document.getElementById("newItemImg").value = "";
      renderCategories();
      renderItems();
      renderAdminTables();
    };

    document.getElementById("restockPlus5Btn").onclick = () => {
      state.items.forEach(item => { item.qty = (parseInt(item.qty, 10) || 0) + 5; });
      saveState();
      renderItems();
      renderAdminTables();
    };

    document.getElementById("restockSet10Btn").onclick = () => {
      state.items.forEach(item => { item.qty = 10; });
      saveState();
      renderItems();
      renderAdminTables();
    };

    document.getElementById("addSponsorBtn").onclick = () => {
      const name = document.getElementById("newSponsorName").value.trim();
      const robloxUser = document.getElementById("newSponsorRoblox").value.trim();
      const discordUrl = document.getElementById("newSponsorDiscord").value.trim();
      const note = document.getElementById("newSponsorNote").value.trim() || "Sponsor";
      if (!name && !robloxUser && !discordUrl) {
        return alert("Enter a sponsor name, Roblox username, or Discord server link.");
      }
      state.sponsors.push({
        id: Date.now(),
        name: name || robloxUser || "Partner",
        robloxUser,
        discordUrl,
        note
      });
      saveState();
      document.getElementById("newSponsorName").value = "";
      document.getElementById("newSponsorRoblox").value = "";
      document.getElementById("newSponsorDiscord").value = "";
      document.getElementById("newSponsorNote").value = "";
      renderSponsorsSection();
      renderAdminTables();
    };

    document.getElementById("clearAllIpLocksBtn").onclick = () => {
      const count = Object.keys(state.ipClaims).length;
      if (count === 0) return alert("No IP locks to clear.");
      if (!confirm(`Clear all ${count} IP claim locks?`)) return;
      state.ipClaims = {};
      saveState();
      updateClaimBanner();
      renderReceiptIfClaimed();
      renderItems();
      renderAdminTables();
    };

    document.getElementById("exportJsonBtn").onclick = () => {
      const payload = JSON.stringify(state, null, 2);
      const blob = new Blob([payload], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "neon_drop_backup.json";
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    };

    const importJsonInput = document.getElementById("importJsonInput");
    document.getElementById("importJsonBtn").onclick = () => importJsonInput.click();
    importJsonInput.onchange = (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const parsed = JSON.parse(String(reader.result || "{}"));
          if (!Array.isArray(parsed.items)) {
            alert("Invalid backup JSON: missing items array.");
            return;
          }
          state = {
            items: parsed.items,
            sponsors: Array.isArray(parsed.sponsors) ? parsed.sponsors : DEFAULT_SPONSORS,
            ipClaims: parsed.ipClaims && typeof parsed.ipClaims === "object" ? parsed.ipClaims : {},
            recentClaim: parsed.recentClaim || state.recentClaim || null
          };
          saveState();
          updateClaimBanner();
          updateRecentClaimTicker();
          renderReceiptIfClaimed();
          renderCategories();
          renderItems();
          renderSponsorsSection();
          renderAdminTables();
          alert("Backup JSON restored successfully.");
        } catch (err) {
          alert("Could not parse JSON file.");
        }
        importJsonInput.value = "";
      };
      reader.readAsText(file);
    };

    function renderAdminTables() {
      const itemsBody = document.getElementById("adminItemsTable");
      itemsBody.innerHTML = "";
      state.items.forEach(item => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><input type="text" class="inline-edit-input item-name-input" value="${item.name}" /></td>
          <td>${item.category}</td>
          <td>
            <select class="inline-edit-input item-rarity-select">
              <option value="Godly" ${item.rarity === "Godly" ? "selected" : ""}>Godly</option>
              <option value="Ancient" ${item.rarity === "Ancient" ? "selected" : ""}>Ancient</option>
              <option value="Mythic" ${item.rarity === "Mythic" ? "selected" : ""}>Mythic</option>
              <option value="Limited" ${item.rarity === "Limited" ? "selected" : ""}>Limited</option>
            </select>
          </td>
          <td><input type="text" class="inline-edit-input item-img-input" value="${item.img || ""}" /></td>
          <td><input type="number" class="stock-edit-input" min="0" value="${item.qty}" /></td>
          <td><button class="btn-danger" data-id="${item.id}">Remove</button></td>
        `;
        tr.querySelector(".item-name-input").onchange = (e) => {
          const val = e.target.value.trim();
          if (val) {
            item.name = val;
            saveState();
            renderItems();
          }
        };
        tr.querySelector(".item-rarity-select").onchange = (e) => {
          item.rarity = e.target.value;
          saveState();
          renderItems();
        };
        tr.querySelector(".item-img-input").onchange = (e) => {
          const val = e.target.value.trim();
          if (val) {
            item.img = val;
            saveState();
            renderItems();
          }
        };
        const stockInput = tr.querySelector("input.stock-edit-input");
        stockInput.onchange = () => {
          const val = parseInt(stockInput.value, 10);
          item.qty = Number.isNaN(val) || val < 0 ? 0 : val;
          saveState();
          renderItems();
        };
        tr.querySelector("button.btn-danger").onclick = () => {
          if (!confirm(`Remove "${item.name}"?`)) return;
          state.items = state.items.filter(i => i.id !== item.id);
          saveState();
          renderCategories();
          renderItems();
          renderAdminTables();
        };
        itemsBody.appendChild(tr);
      });

      const spBody = document.getElementById("adminSponsorsTable");
      spBody.innerHTML = "";
      const sponsors = Array.isArray(state.sponsors) ? state.sponsors : [];
      if (sponsors.length === 0) {
        spBody.innerHTML = `<tr><td colspan="5" style="color: var(--muted);">No sponsors configured.</td></tr>`;
      } else {
        sponsors.forEach(sp => {
          const tr = document.createElement("tr");
          tr.innerHTML = `
            <td>${sp.name}</td>
            <td>${sp.robloxUser ? `@${sp.robloxUser}` : "-"}</td>
            <td style="max-width: 180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${sp.discordUrl || "-"}</td>
            <td>${sp.note || "-"}</td>
            <td><button class="btn-danger">Delete</button></td>
          `;
          tr.querySelector("button.btn-danger").onclick = () => {
            if (!confirm(`Delete sponsor "${sp.name}"?`)) return;
            state.sponsors = state.sponsors.filter(x => x.id !== sp.id);
            saveState();
            renderSponsorsSection();
            renderAdminTables();
          };
          spBody.appendChild(tr);
        });
      }

      const ipBody = document.getElementById("adminIpTable");
      ipBody.innerHTML = "";
      const entries = Object.entries(state.ipClaims);
      if (entries.length === 0) {
        ipBody.innerHTML = `<tr><td colspan="5" style="color: var(--muted);">No claimed IPs locked yet.</td></tr>`;
      } else {
        entries.forEach(([ip, info]) => {
          const tr = document.createElement("tr");
          tr.innerHTML = `
            <td>${ip}</td>
            <td>${info.username}</td>
            <td style="max-width: 190px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${info.profileLink || ""}">${info.profileLink || "-"}</td>
            <td>${info.itemName}</td>
            <td><button class="btn-secondary" style="padding: 5px 10px; font-size: 0.8rem;">Reset IP</button></td>
          `;
          tr.querySelector("button").onclick = () => {
            if (!confirm(`Reset IP lock for ${ip} (${info.username})?`)) return;
            delete state.ipClaims[ip];
            saveState();
            updateClaimBanner();
            renderReceiptIfClaimed();
            renderItems();
            renderAdminTables();
          };
          ipBody.appendChild(tr);
        });
      }
    }

    updateOnlineCounter();
    setInterval(updateOnlineCounter, 6000);
    updateRecentClaimTicker();
    renderCategories();
    renderItems();
    renderSponsorsSection();
    renderClaimersShowcase();
    detectIp();
  </script>
</body>
</html>
```[cite: 10]
