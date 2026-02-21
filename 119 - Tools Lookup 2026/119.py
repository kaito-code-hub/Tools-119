import os
import time
import requests
import re
from datetime import datetime

# Couleurs ANSI
CYAN    = "\033[96m"
PURPLE  = "\033[95m"
BLUE    = "\033[94m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
RED     = "\033[91m"
RESET   = "\033[0m"

CLEAR = lambda: os.system('cls' if os.name == 'nt' else 'clear')

# ─── CLÉS API ────────────────────────────────────────────────────────────────
PHONE_API_KEY_OMKAR = "ok_84f636872c4858259013cc1bb7eec4c2"
EMAIL_API_KEY       = "c46S6BnJz3sZvrvC"   # ← Ta clé MyEmailVerifier
WHOIS_API_KEY       = "6YHWWQdiQd3f7bwC30pGQ8Ya0t66xTli5cWuh421"
DISCORD_BOT_TOKEN   = "MTQ2OTY4MDU3MzMxNTQxNjA5NQ.GKfMg2.TbY7fXz0Wyk6nDByiyiO3V58M_4ctkw1KXcsq8"

# ─── ANIMATION TITRE ─────────────────────────────────────────────────────────
def show_title_animation():
    CLEAR()
    title_lines = [
        "  ██╗ ██╗ █████╗ ",
        "  ███║███║██╔══██╗",
        "  ╚██║╚██║╚██████║",
        "   ██║ ██║ ╚═══██║",
        "   ██║ ██║ █████╔╝",
        "   ╚═╝ ╚═╝ ╚════╝ ",
        "",
        "     LOOKUP TOOL 2026",
        ""
    ]
    for i in range(len(title_lines) + 1):
        CLEAR()
        for j in range(i):
            print(f"{PURPLE}{title_lines[j]}{RESET}")
        time.sleep(0.12)
    time.sleep(0.8)
    CLEAR()
    for line in title_lines:
        print(f"{PURPLE}{line}{RESET}")
    time.sleep(0.6)

# ─── DATE CRÉATION DISCORD ───────────────────────────────────────────────────
def discord_creation_date(user_id: str) -> str:
    try:
        snowflake = int(user_id)
        timestamp_ms = (snowflake >> 22) + 1420070400000
        dt = datetime.utcfromtimestamp(timestamp_ms / 1000)
        return dt.strftime("%d/%m/%Y %H:%M:%S UTC")
    except:
        return "Inconnu"

# ─── EMAIL LOOKUP (CORRIGÉ - MyEmailVerifier) ────────────────────────────────
def email_lookup(email: str) -> dict:
    email = email.strip().lower()
    if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
        return {"error": "Format d'email invalide"}

    try:
        url = f"https://client.myemailverifier.com/verifier/validate_single/{email}/{EMAIL_API_KEY}"
        r = requests.get(url, timeout=12)

        if r.status_code == 200:
            data = r.json()
            status = data.get("Status", "UNKNOWN").upper()

            return {
                "email": email,
                "status": status,
                "score": data.get("score", data.get("confidence", "—")),
                "deliverable": "✅ OUI" if status in ["VALID", "OK", "DELIVERABLE"] else "❌ NON",
                "disposable": "Oui" if str(data.get("Disposable_Domain", False)).lower() == "true" or "disposable" in status.lower() else "Non",
                "free_provider": "Oui" if data.get("free_email", False) else "Non",
                "catch_all": "Oui" if str(data.get("catch_all", False)).lower() == "true" else "Non",
                "reason": data.get("reason", data.get("details", "—"))
            }
        else:
            return {"error": f"HTTP {r.status_code}", "detail": r.text[:200]}
    except Exception as e:
        return {"error": f"Erreur : {str(e)}"}

# ─── PHONE LOOKUP ────────────────────────────────────────────────────────────
def phone_lookup(local_input: str, calling_code: str) -> dict:
    cleaned = re.sub(r'[^0-9+]', '', local_input.strip()).lstrip('+')
    if cleaned.startswith('0'):
        cleaned = cleaned[1:]
    full_number = f"+{calling_code}{cleaned}"

    try:
        r = requests.get(
            "https://carrier-lookup-api.omkar.cloud/lookup",
            params={"phone": full_number},
            headers={"API-Key": PHONE_API_KEY_OMKAR},
            timeout=10
        )
        if r.status_code == 200:
            return r.json()
        return {"error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"error": str(e)}

# ─── IP LOOKUP ───────────────────────────────────────────────────────────────
def ip_lookup(ip: str = None) -> dict:
    url = "https://ipapi.co/json/" if not ip else f"https://ipapi.co/{ip}/json/"
    try:
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            return r.json()
        return {"error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"error": str(e)}

# ─── ROBLOX INFO (très complet) ──────────────────────────────────────────────
def roblox_info(user_id: str) -> dict:
    if not user_id.isdigit():
        return {"error": "User ID doit être un nombre"}

    try:
        # Profil
        r = requests.get(f"https://users.roblox.com/v1/users/{user_id}", timeout=8)
        d = r.json()

        # Amis
        friends = "—"
        try:
            rf = requests.get(f"https://friends.roblox.com/v1/users/{user_id}/friends/count", timeout=6)
            if rf.status_code == 200:
                friends = rf.json().get("count", "—")
        except: pass

        # Statut
        presence = "Offline"
        try:
            rp = requests.post("https://presence.roblox.com/v1/presence/users", json={"userIds": [int(user_id)]}, timeout=6)
            if rp.status_code == 200:
                p = rp.json()["userPresences"][0]
                if p.get("userPresenceType") == 2:
                    presence = "En ligne"
                elif p.get("lastOnline"):
                    presence = f"Dernière connexion : {p['lastOnline'][:16]}"
        except: pass

        return {
            "username": d.get("name", "—"),
            "display_name": d.get("displayName", "—"),
            "date_creation": d.get("created", "—").replace("T", " ")[:19],
            "description": (d.get("description") or "—")[:100],
            "verified_badge": "✅ Oui" if d.get("hasVerifiedBadge") else "Non",
            "banned": "Oui" if d.get("isBanned") else "Non",
            "amis": friends,
            "statut": presence,
            "lien_profil": f"https://www.roblox.com/users/{user_id}/profile"
        }
    except Exception as e:
        return {"error": str(e)}

# ─── DISCORD INFO ────────────────────────────────────────────────────────────
def discord_info(user_id: str) -> dict:
    if not DISCORD_BOT_TOKEN.strip():
        return {"error": "Bot Token Discord manquant"}

    try:
        headers = {"Authorization": f"Bot {DISCORD_BOT_TOKEN}"}
        r = requests.get(f"https://discord.com/api/v10/users/{user_id}", headers=headers, timeout=8)
        if r.status_code == 200:
            d = r.json()
            return {
                "username actuel": d.get("username", "—"),
                "global name": d.get("global_name", "—"),
                "discriminator": d.get("discriminator", "—"),
                "date création": discord_creation_date(user_id),
                "lien profil": f"https://discord.com/users/{user_id}",
                "avatar": f"https://cdn.discordapp.com/avatars/{user_id}/{d.get('avatar')}.png" if d.get("avatar") else "—"
            }
        return {"error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"error": str(e)}

# ─── WHOIS ───────────────────────────────────────────────────────────────────
def whois_info(domain: str) -> dict:
    if not WHOIS_API_KEY.strip():
        return {"error": "Clé api-ninjas manquante"}

    try:
        r = requests.get(
            "https://api.api-ninjas.com/v1/whois",
            headers={'X-Api-Key': WHOIS_API_KEY},
            params={'domain': domain},
            timeout=10
        )
        if r.status_code == 200:
            return r.json()
        return {"error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"error": str(e)}

# ─── AFFICHAGE ───────────────────────────────────────────────────────────────
def show_result(title: str, data: dict):
    CLEAR()
    print(f"\n{PURPLE}════ {title.upper()} ════{RESET}\n")
    if "error" in data:
        print(f"{RED}ÉCHEC → {data['error']}{RESET}")
        if "detail" in data:
            print(f"  {data['detail']}")
        print()
        return
    for key, value in data.items():
        print(f"  {key.title().ljust(22)} : {value}")
    print(f"{PURPLE}═══════════════════════════════{RESET}\n")

# ─── MENU PAYS ───────────────────────────────────────────────────────────────
COUNTRIES = [
    ("France",       "FR", "33"),
    ("États-Unis",   "US", "1"),
    ("Canada",       "CA", "1"),
    ("Royaume-Uni",  "GB", "44"),
    ("Allemagne",    "DE", "49"),
    ("Espagne",      "ES", "34"),
]

def select_country():
    print(f"\n{CYAN}Sélectionne un pays :{RESET}")
    for i, (nom, _, code) in enumerate(COUNTRIES, 1):
        print(f"  {i:2d} - {nom.ljust(14)} (+{code})")
    print()
    while True:
        try:
            choix = int(input(f"{CYAN}→ {RESET}")) - 1
            if 0 <= choix < len(COUNTRIES):
                return COUNTRIES[choix]
        except:
            print(f"{RED}Choix invalide.{RESET}")

# ─── MAIN ────────────────────────────────────────────────────────────────────
def main():
    show_title_animation()

    while True:
        show_title_animation()

        print(f"{GREEN}╔════════════════════════════════════════════╗{RESET}")
        print(f"{GREEN}║           LOOKUP TOOL - 2026               ║{RESET}")
        print(f"{GREEN}╚════════════════════════════════════════════╝{RESET}\n")

        print("  [1] Phone Lookup")
        print("  [2] Email Lookup (MyEmailVerifier)")
        print("  [3] IP Lookup")
        print("  [5] Roblox Info (complet)")
        print("  [6] Discord Info")
        print("  [7] Whois / Site Info")
        print("  [q] Quitter\n")

        choix = input(f"{PURPLE}Ton choix → {RESET}").strip().lower()

        if choix in ('q', 'quit', 'exit'):
            CLEAR()
            print(f"{CYAN}Au revoir !{RESET}\n")
            break

        if choix == '1':
            pays = select_country()
            if not pays: continue
            num = input(f"{CYAN}Numéro : {RESET}").strip()
            res = phone_lookup(num, pays[2])
            show_result(f"PHONE - {pays[0]}", res)

        elif choix == '2':
            email = input(f"{CYAN}Email : {RESET}").strip()
            if email:
                res = email_lookup(email)
                show_result("EMAIL LOOKUP", res)

        elif choix == '3':
            ip = input(f"{CYAN}IP (vide = ta IP) : {RESET}").strip()
            res = ip_lookup(ip or None)
            show_result("IP LOOKUP", res)

        elif choix == '5':
            uid = input(f"{CYAN}Roblox User ID : {RESET}").strip()
            res = roblox_info(uid)
            show_result("ROBLOX INFO", res)

        elif choix == '6':
            uid = input(f"{CYAN}Discord User ID : {RESET}").strip()
            res = discord_info(uid)
            show_result("DISCORD INFO", res)

        elif choix == '7':
            dom = input(f"{CYAN}Domaine (ex: google.com) : {RESET}").strip()
            if dom:
                res = whois_info(dom)
                show_result("WHOIS", res)

        else:
            print(f"{RED}Option inconnue.{RESET}")

        input(f"\n{BLUE}Appuie sur Entrée pour continuer...{RESET}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        CLEAR()
        print(f"\n{RED}Arrêté.{RESET}")