import json
import os
import random
import string
import time
import webbrowser
import concurrent.futures
import requests
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from rich.table import Table
from rich.live import Live
from rich.prompt import Prompt

console = Console()
working_proxies = set()

DEFAULT_CLAIMER_CANDIDATES = [
    "Roblox", "Builderman", "Stickmasterluke", "Shedletsky", "KreekCraft", "DenisDaily",
    "Sketch", "Flamingo", "SubZeroExtabyte", "LankyBox", "RussoPlays", "BGS_Player",
    "MM2_Trader", "BrainrotKing", "AdoptMePro", "PS99_Hunter", "BladeBallX", "RoyaleStar",
    "CebuGamer", "ManilaLegend", "NeonVortex", "PixelPhantom", "CyberDrift", "ShadowPulse",
    "NovaStriker", "LunarEcho", "SolarFlare99", "TurboViper", "GlitchFox", "FrostByteX",
    "CrimsonApex", "VelvetKnight", "AstroRacer", "OmegaTitan", "ZenithWave", "CobaltSpark",
    "PhantomClaw", "HyperionZ", "EchoBlaze", "VortexRunner", "DriftKingPH", "StormBreaker",
    "NightOwl_24", "Ironclad01", "StarlightGem", "PulseRider", "MythicSoul", "TurboSloth",
    "BlazeFury", "CrystalWolf", "RogueSpecter", "DeltaForceX", "NeonSamurai", "VoltMaster",
    "SkyeWalker", "TitanForge", "CipherZero", "SonicBoomer", "AetherWing", "QuantumLeap",
    "InfernoRex", "PrismKnight", "SolsticeRun", "GravityShift", "NebulaFlux", "RiftWalker",
    "ArcadeAce", "VanguardPro", "EmberShade", "HorizonX", "ZephyrWind", "ObsidianEdge",
    "MagmaCore", "RadiantStar", "PulseNova", "KuroNeko_X", "Linkmon99", "Othius4",
    "Clockwork", "BrightEyes", "Sorcus", "Merely", "Dued1", "Alexnewtron"
]


def get_roblox_avatar_url(user_id: int, size: str = "420x420", proxy: str = None):
    if not user_id:
        return None
    proxies = {"http": f"http://{proxy}", "https": f"http://{proxy}"} if proxy else None
    url = (
        f"https://thumbnails.roblox.com/v1/users/avatar-headshot"
        f"?userIds={user_id}&size={size}&format=Png&isCircular=false"
    )
    try:
        res = requests.get(url, proxies=proxies, timeout=8)
        if res.status_code == 200:
            items = res.json().get("data", [])
            if items and items[0].get("state") == "Completed":
                return items[0].get("imageUrl")
    except requests.RequestException:
        pass
    return None


def get_robux_from_cookie(cookie: str, proxy: str = None):
    clean_cookie = cookie.strip()
    if not clean_cookie.startswith(".ROBLOSECURITY="):
        clean_cookie = f".ROBLOSECURITY={clean_cookie}"

    headers = {
        "Cookie": clean_cookie,
        "User-Agent": "Mozilla/5.0",
    }
    proxies = {"http": f"http://{proxy}", "https": f"http://{proxy}"} if proxy else None

    try:
        user_res = requests.get(
            "https://users.roblox.com/v1/users/authenticated",
            headers=headers,
            proxies=proxies,
            timeout=8,
        )
        if user_res.status_code != 200:
            return None, f"Invalid/expired cookie (HTTP {user_res.status_code})"

        user_data = user_res.json()
        user_id = user_data.get("id")
        username = user_data.get("name")
        display_name = user_data.get("displayName")

        robux_res = requests.get(
            "https://economy.roblox.com/v1/user/currency",
            headers=headers,
            proxies=proxies,
            timeout=8,
        )
        robux = robux_res.json().get("robux", "N/A") if robux_res.status_code == 200 else "N/A"
        avatar_url = get_roblox_avatar_url(user_id, proxy=proxy)

        return {
            "id": user_id,
            "username": username,
            "display_name": display_name,
            "robux": robux,
            "avatar_url": avatar_url,
        }, None
    except requests.RequestException as e:
        return None, f"Request error: {e}"


def get_roblox_user_by_username(username: str, proxy: str = None):
    proxies = {"http": f"http://{proxy}", "https": f"http://{proxy}"} if proxy else None
    try:
        res = requests.post(
            "https://users.roblox.com/v1/usernames/users",
            json={"usernames": [username], "excludeBannedUsers": False},
            proxies=proxies,
            timeout=8,
        )
        if res.status_code == 200:
            data = res.json().get("data", [])
            if data:
                info = data[0]
                user_id = info["id"]
                avatar_url = get_roblox_avatar_url(user_id, proxy=proxy)
                return {
                    "id": user_id,
                    "username": info["name"],
                    "display_name": info["displayName"],
                    "avatar_url": avatar_url,
                }
    except requests.RequestException:
        pass
    return None


def download_avatar_image(avatar_url: str, username: str, folder: str = "roblox_avatars"):
    if not avatar_url:
        return None
    os.makedirs(folder, exist_ok=True)
    safe_name = "".join(c for c in username if c.isalnum() or c in ("_", "-"))
    filepath = os.path.join(folder, f"{safe_name}_avatar.png")
    try:
        res = requests.get(avatar_url, timeout=10)
        if res.status_code == 200:
            with open(filepath, "wb") as f:
                f.write(res.content)
            return filepath
    except requests.RequestException:
        pass
    return None


def fetch_existing_roblox_users(usernames: list[str], target_count: int = 76):
    resolved = []
    seen_ids = set()

    for i in range(0, len(usernames), 100):
        if len(resolved) >= target_count:
            break
        batch = [u.strip() for u in usernames[i : i + 100] if u.strip()]
        if not batch:
            continue
        try:
            res = requests.post(
                "https://users.roblox.com/v1/usernames/users",
                json={"usernames": batch, "excludeBannedUsers": False},
                timeout=8,
            )
            if res.status_code != 200:
                continue
            users = res.json().get("data", [])
            id_to_user = {}
            for u in users:
                uid = u["id"]
                if uid not in seen_ids:
                    seen_ids.add(uid)
                    id_to_user[uid] = u
                if len(resolved) + len(id_to_user) >= target_count:
                    break

            ids = list(id_to_user.keys())
            avatar_map = {}
            if ids:
                thumb_res = requests.get(
                    "https://thumbnails.roblox.com/v1/users/avatar-headshot",
                    params={
                        "userIds": ",".join(str(uid) for uid in ids),
                        "size": "150x150",
                        "format": "Png",
                        "isCircular": "true",
                    },
                    timeout=8,
                )
                if thumb_res.status_code == 200:
                    for item in thumb_res.json().get("data", []):
                        if item.get("state") == "Completed":
                            avatar_map[item["targetId"]] = item.get("imageUrl")

            for uid, u in id_to_user.items():
                resolved.append(
                    {
                        "id": uid,
                        "username": u["name"],
                        "displayName": u["displayName"],
                        "avatarUrl": avatar_map.get(uid),
                    }
                )
                if len(resolved) >= target_count:
                    break
        except requests.RequestException:
            continue

    return resolved[:target_count]


def export_claimers_json(usernames: list[str], output_file: str = "claimers.json", target_count: int = 76):
    data = fetch_existing_roblox_users(usernames, target_count=target_count)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return data


def run_export_claimers_menu():
    console.print(Panel.fit(
        "[bold cyan]Export Verified Roblox Claimers (JSON)[/bold cyan]",
        border_style="cyan"
    ))
    target_count = int(Prompt.ask("[bold yellow]How many claimers to export?[/bold yellow]", default="76"))
    output_file = Prompt.ask("[bold yellow]Output JSON filename[/bold yellow]", default="claimers.json").strip() or "claimers.json"

    console.print(f"[cyan]Resolving up to {target_count} Roblox users and profile images...[/cyan]")
    exported = export_claimers_json(DEFAULT_CLAIMER_CANDIDATES, output_file=output_file, target_count=target_count)
    console.print(f"[bold green]Saved {len(exported)} claimers to {output_file}.[/bold green]")


def show_roblox_profile_and_robux():
    console.print(Panel.fit(
        "[bold cyan]Roblox Profile Image & Robux Checker[/bold cyan]",
        border_style="cyan"
    ))

    mode = Prompt.ask(
        "[bold yellow]Choose lookup mode[/bold yellow]",
        choices=["username", "cookie"],
        default="username"
    )

    if mode == "username":
        target_user = Prompt.ask("[bold yellow]Enter Roblox username[/bold yellow]").strip()
        info = get_roblox_user_by_username(target_user)
        if not info:
            console.print(f"[bold red]User '{target_user}' not found.[/bold red]")
            return

        saved_path = download_avatar_image(info["avatar_url"], info["username"])
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Username", info["username"])
        table.add_row("Display Name", info["display_name"])
        table.add_row("User ID", str(info["id"]))
        table.add_row("Robux", "Private (requires account .ROBLOSECURITY cookie)")
        table.add_row("Profile Image URL", info["avatar_url"] or "N/A")
        table.add_row("Saved Image", saved_path or "Not saved")
        console.print(table)

        if info["avatar_url"] and Prompt.ask("[bold yellow]Open profile image in browser?[/bold yellow]", choices=["yes", "no"], default="yes") == "yes":
            webbrowser.open(info["avatar_url"])
    else:
        cookie = Prompt.ask("[bold yellow]Paste .ROBLOSECURITY cookie[/bold yellow]", password=True).strip()
        info, err = get_robux_from_cookie(cookie)
        if err:
            console.print(f"[bold red]{err}[/bold red]")
            return

        saved_path = download_avatar_image(info["avatar_url"], info["username"])
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Username", info["username"])
        table.add_row("Display Name", info["display_name"])
        table.add_row("User ID", str(info["id"]))
        table.add_row("Robux Balance", f"{info['robux']:,}" if isinstance(info["robux"], int) else str(info["robux"]))
        table.add_row("Profile Image URL", info["avatar_url"] or "N/A")
        table.add_row("Saved Image", saved_path or "Not saved")
        console.print(table)

        if info["avatar_url"] and Prompt.ask("[bold yellow]Open profile image in browser?[/bold yellow]", choices=["yes", "no"], default="yes") == "yes":
            webbrowser.open(info["avatar_url"])


def fetch_proxies(country='de', limit=20):
    url = f"https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&country={country}&ssl=all&anonymity=all&limit={limit}"
    try:
        response = requests.get(url, timeout=8)
        if response.status_code == 200:
            proxies = response.text.strip().split('\r\n')
            return [proxy for proxy in proxies if proxy]
    except requests.RequestException as e:
        console.print(f"[bold red]Error fetching proxies: {e}[/bold red]")
    return []


def fetch_english_words(min_length=3, max_length=5, limit=100):
    url = f"https://random-word-api.herokuapp.com/word?number={limit}"
    try:
        response = requests.get(url, timeout=8)
        if response.status_code == 200:
            words = response.json()
            return [word for word in words if min_length <= len(word) <= max_length]
    except requests.RequestException as e:
        console.print(f"[bold red]Error fetching English words: {e}[/bold red]")
    return []


def check_roblox_username(username, proxy=None):
    url = f"https://auth.roblox.com/v1/usernames/validate?request.username={username}&request.birthday=2000-01-01"
    try:
        if proxy:
            response = requests.get(
                url,
                proxies={'http': f'http://{proxy}', 'https': f'http://{proxy}'},
                timeout=5
            )
        else:
            response = requests.get(url, timeout=5)

        if response.status_code == 200:
            data = response.json()
            return username if data.get('code') == 0 else None
        elif response.status_code == 429:
            time.sleep(0.1)
            return None
    except requests.RequestException:
        if proxy:
            working_proxies.discard(proxy)
        return None
    return None


def generate_username(min_length, max_length, use_english_words=False):
    length = random.randint(min_length, max_length)
    if use_english_words:
        words = fetch_english_words(min_length=length, max_length=length, limit=100)
        return random.choice(words) if words else None
    characters = string.ascii_letters + string.digits + '_'
    return ''.join(random.choices(characters, k=length))


def generate_and_check_usernames(num_usernames=5, use_proxies=True, use_english_words=False, min_length=5, max_length=20):
    available_usernames = []
    total_checked = 0

    progress = Progress(
        SpinnerColumn(),
        "[progress.description]{task.description}",
        BarColumn(),
        "[progress.percentage]{task.percentage:>3.0f}%",
        TextColumn("[bold blue]{task.fields[username]}"),
    )

    task = progress.add_task("[cyan]Checking usernames...", total=num_usernames, username="")

    def check_single_username():
        nonlocal total_checked
        username = generate_username(min_length, max_length, use_english_words)
        if not username:
            return None
        proxy = random.choice(list(working_proxies)) if use_proxies and working_proxies else None
        progress.update(task, description=f"[cyan]Checking[/cyan] [bold yellow]{username}[/bold yellow]")
        result = check_roblox_username(username, proxy)
        total_checked += 1
        progress.update(task, username=f"Checked: {total_checked}")
        return result

    with Live(progress, refresh_per_second=10):
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            while len(available_usernames) < num_usernames:
                if use_proxies and not working_proxies:
                    console.print("[bold yellow]Fetching new proxies...[/bold yellow]")
                    new_proxies = fetch_proxies()
                    working_proxies.update(new_proxies)
                    if not working_proxies:
                        console.print("[bold red]No working proxies found. Switching to direct connections.[/bold red]")
                        use_proxies = False

                batch_size = min(100, num_usernames - len(available_usernames))
                futures = [executor.submit(check_single_username) for _ in range(batch_size)]

                for future in concurrent.futures.as_completed(futures):
                    result = future.result()
                    if result:
                        available_usernames.append(result)
                        progress.update(task, advance=1, username=f"Found: {result}")
                        if len(available_usernames) >= num_usernames:
                            break

    return available_usernames, total_checked


def run_username_generator():
    use_proxies = Prompt.ask(
        "[bold yellow]Do you want to use proxies?[/bold yellow]",
        choices=["yes", "no"],
        default="yes"
    ) == "yes"

    use_english_words = Prompt.ask(
        "[bold yellow]Do you want to use English words for usernames?[/bold yellow]",
        choices=["yes", "no"],
        default="no"
    ) == "yes"

    min_length = int(Prompt.ask(
        "[bold yellow]Enter the minimum username length[/bold yellow]",
        default="5"
    ))

    max_length = int(Prompt.ask(
        "[bold yellow]Enter the maximum username length[/bold yellow]",
        default="20"
    ))

    if use_proxies:
        console.print("[bold cyan]Fetching proxies from API...[/bold cyan]")
        initial_proxies = fetch_proxies()
        working_proxies.update(initial_proxies)
        console.print(f"[bold cyan]Fetched {len(working_proxies)} proxies for checking.[/bold cyan]")
    else:
        console.print("[bold cyan]Not using proxies. Checks will be performed directly.[/bold cyan]")

    num_usernames = int(Prompt.ask(
        "[bold yellow]How many usernames do you want to generate?[/bold yellow]",
        default="5"
    ))

    console.print("\n[bold cyan]Generating and checking usernames...[/bold cyan]")
    available_usernames, total_checked = generate_and_check_usernames(
        num_usernames, use_proxies, use_english_words, min_length, max_length
    )

    result_table = Table(show_header=True, header_style="bold magenta")
    result_table.add_column("Available Usernames", style="cyan", width=20)
    result_table.add_column("Total Checked", style="green", width=15)
    result_table.add_column("Success Rate", style="yellow", width=15)

    for username in available_usernames:
        result_table.add_row(username, "", "")

    success_rate = (len(available_usernames) / total_checked) * 100 if total_checked > 0 else 0
    result_table.add_row("", str(total_checked), f"{success_rate:.2f}%")

    console.print(Panel(result_table, title="[bold]Results[/bold]", expand=False))


def main():
    while True:
        console.clear()
        console.print(Panel.fit(
            "[bold green]Roblox Username Checker, Avatar, Robux & Claimers Exporter[/bold green]",
            border_style="bold",
            padding=(1, 1)
        ))

        action = Prompt.ask(
            "[bold yellow]What do you want to do?[/bold yellow]\n"
            "  [cyan]1[/cyan] - Generate & Check Available Usernames\n"
            "  [cyan]2[/cyan] - Check Roblox Username, Profile Image & Robux\n"
            "  [cyan]3[/cyan] - Export Verified Roblox Claimers (JSON)\n"
            "  [cyan]4[/cyan] - Exit",
            choices=["1", "2", "3", "4"],
            default="1"
        )

        if action == "1":
            run_username_generator()
            Prompt.ask("\n[dim]Press Enter to return to menu...[/dim]", default="")
        elif action == "2":
            show_roblox_profile_and_robux()
            Prompt.ask("\n[dim]Press Enter to return to menu...[/dim]", default="")
        elif action == "3":
            run_export_claimers_menu()
            Prompt.ask("\n[dim]Press Enter to return to menu...[/dim]", default="")
        elif action == "4":
            console.print("\n[bold yellow]Exiting. Goodbye![/bold yellow]")
            break


if __name__ == "__main__":
    main()
