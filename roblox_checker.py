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
