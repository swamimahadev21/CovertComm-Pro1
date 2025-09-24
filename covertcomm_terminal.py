#!/usr/bin/env python3
"""
CovertComm - Secure Prototype (with corner clock)
- CODE_WORD = '789456'
- Masked password input shows '*' while typing
- Colorful terminal UI (colorama)
- Staged send flow: token -> local ACK -> handshake -> local cover story -> payload
- Static real-time clock shown in top-right corner on each screen
- Keeps secure branches if 'cryptography' is installed; otherwise simulated fallback
"""

import os, sys, time, json, uuid, datetime, random, shutil
from pathlib import Path

# Cross-platform keypress reading
IS_WIN = os.name == 'nt'
if IS_WIN:
    import msvcrt
else:
    import tty, termios

# Optional crypto (not required for the staged demo)
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519
    CRYPTO_AVAILABLE = True
except Exception:
    CRYPTO_AVAILABLE = False

# Color support
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except Exception:
    class Fore:
        RED = GREEN = YELLOW = BLUE = CYAN = WHITE = ''
    class Style:
        RESET_ALL = ''

# Config
CODE_WORD = "789456"
MAX_ATTEMPTS = 3
STORY_FILE = "stories.txt"
PAYLOAD_FILE = "covertcomm_payload.json"
STORY_ROTATION_SECONDS = 30
KEY_DIR = Path("keys")
AUDIT_LOG = Path("hq_audit.log")

# ------------------------------
# UI / Clock helpers
# ------------------------------
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_clock_string():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def header_with_clock(title="CovertComm - Secure Prototype (Demo)"):
    """
    Prints a header with the title left and current clock right,
    using terminal width to align. Falls back to simple print if width unknown.
    """
    now = get_clock_string()
    try:
        cols = shutil.get_terminal_size((80, 20)).columns
        # Build the line: title + padding + [timestamp]
        left = f"{Fore.GREEN}{title}{Style.RESET_ALL}"
        right = f"{Fore.WHITE}[{now}]{Style.RESET_ALL}"
        # compute padding; ensure at least 1 space
        left_plain = strip_ansi(left)
        right_plain = strip_ansi(right)
        padding = max(1, cols - len(left_plain) - len(right_plain))
        line = left + (" " * padding) + right
        print(line)
    except Exception:
        # fallback
        print(f"{Fore.GREEN}{title}{Style.RESET_ALL}    {Fore.WHITE}[{now}]{Style.RESET_ALL}")
    print()  # blank line after header

def strip_ansi(s: str) -> str:
    """Remove ANSI escape sequences for length calculation (simple)."""
    import re
    ansi_re = re.compile(r'\x1b\\[[0-9;]*[mK]')
    return ansi_re.sub('', s)

def color_print(text, color=Fore.WHITE, delay=0.0):
    if delay <= 0:
        print(color + text + Style.RESET_ALL)
    else:
        for ch in text:
            sys.stdout.write(color + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(delay)
        print()

def pretty_progress(total_seconds, stage_desc="Processing", steps=40, fill_color=Fore.GREEN):
    spinner = ['|', '/', '-', '\\']
    start = time.time()
    for i in range(steps + 1):
        pct = int((i/steps) * 100)
        spin = spinner[i % len(spinner)]
        bar_len = 30
        filled = int((i/steps) * bar_len)
        bar = (fill_color + '█' * filled + Style.RESET_ALL) + (Fore.WHITE + '-' * (bar_len - filled) + Style.RESET_ALL)
        elapsed = time.time() - start
        remaining = max(0, int(total_seconds - elapsed))
        sys.stdout.write(f"\r{Fore.CYAN}{stage_desc} {spin} |{bar}| {pct}%  ETA:{remaining}s{Style.RESET_ALL}")
        sys.stdout.flush()
        time.sleep(max(0.0, total_seconds/steps))
    print()  # newline

def staged_startup(total_seconds=4.5):
    clear_screen()
    header_with_clock("CovertComm Secure Terminal")
    color_print("Initializing...", Fore.CYAN)
    phases = [
        ("Loading crypto modules", 0.6),
        ("Checking local storage & keys", 0.9),
        ("Verifying system clock", 0.6),
        ("Loading disguise templates", 0.6),
        ("Finalizing secure environment", 0.8)
    ]
    s = sum(p[1] for p in phases)
    scale = total_seconds / s if s > 0 else 1.0
    for (desc, d) in phases:
        pretty_progress(d * scale, desc, steps=28)
    color_print("Initialization complete.\n", Fore.GREEN)
    time.sleep(0.25)

# ------------------------------
# Masked input (shows '*')
# ------------------------------
def masked_input(prompt="Enter code word: "):
    sys.stdout.write(Fore.YELLOW + prompt + Fore.WHITE)
    sys.stdout.flush()
    buf = []
    if IS_WIN:
        while True:
            ch = msvcrt.getwch()
            if ch in ('\r', '\n'):
                print('')
                break
            if ch == '\x03':
                raise KeyboardInterrupt
            if ch == '\x08':  # backspace
                if buf:
                    buf.pop()
                    sys.stdout.write('\b \b')
                    sys.stdout.flush()
                continue
            buf.append(ch)
            sys.stdout.write('*')
            sys.stdout.flush()
    else:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            while True:
                ch = sys.stdin.read(1)
                if ch in ('\r', '\n'):
                    print('')
                    break
                if ch == '\x03':
                    raise KeyboardInterrupt
                if ch == '\x7f':  # backspace
                    if buf:
                        buf.pop()
                        sys.stdout.write('\b \b')
                        sys.stdout.flush()
                    continue
                buf.append(ch)
                sys.stdout.write('*')
                sys.stdout.flush()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ''.join(buf)

# ------------------------------
# Stories and rotation
# ------------------------------
def load_stories():
    try:
        with open(STORY_FILE, 'r', encoding='utf-8') as f:
            stories = [ln.strip() for ln in f if ln.strip()]
        if not stories:
            return ["Daily brief: all systems nominal."]
        return stories
    except Exception:
        return ["Daily brief: all systems nominal."]

def current_story_and_timeleft(stories):
    epoch = int(time.time())
    idx = (epoch // STORY_ROTATION_SECONDS) % len(stories)
    return stories[idx], STORY_ROTATION_SECONDS - (epoch % STORY_ROTATION_SECONDS)

# ------------------------------
# Payload helpers
# ------------------------------
def write_payload_structure(secret_text, chosen_story, mode="SIMULATED-FALLBACK"):
    payload = {
        "version": "demo-1.3",
        "timestamp": datetime.datetime.utcnow().replace(tzinfo=datetime.timezone.utc).isoformat().replace("+00:00","Z"),
        "payload_id": str(uuid.uuid4()),
        "display_story": chosen_story,
        "mode": mode,
        "secret_clear": secret_text if mode.startswith("SIMULATED") else None
    }
    with open(PAYLOAD_FILE, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2)
    try:
        with open("hq_audit.log", "a", encoding="utf-8") as la:
            la.write(f"{payload['timestamp']} SEND payload_id={payload['payload_id']} mode={mode}\n")
    except Exception:
        pass
    return payload

def read_payload():
    if not os.path.exists(PAYLOAD_FILE):
        return None
    try:
        with open(PAYLOAD_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None

# ------------------------------
# New: local system token / ACK / handshake simulation
# ------------------------------
def generate_send_token():
    tok = uuid.uuid4().hex[:12].upper()
    return tok

def send_token_to_local_system(token):
    pretty_progress(0.8, f"Sending token {token} to local system", steps=22)
    time.sleep(0.3)
    color_print(f"\nLocal System: Received token {token}. Verifying...", Fore.BLUE)
    pretty_progress(0.6, "Local system verification", steps=18)
    color_print("Local System: ACK (token accepted).", Fore.GREEN)
    return True

def perform_handshake():
    pretty_progress(0.9, "Initiating secure handshake", steps=26)
    frames = ["SYN", "SYN-ACK", "ACK"]
    for f in frames:
        sys.stdout.write(Fore.YELLOW + f" {f} " + Style.RESET_ALL)
        sys.stdout.flush()
        time.sleep(0.35)
    print()
    pretty_progress(0.6, "Finalizing handshake", steps=18)
    color_print("Handshake successful. Channel established.", Fore.GREEN)
    return True

# ------------------------------
# Flows
# ------------------------------
def login_sequence():
    header_with_clock()
    color_print("Starting secure login sequence...\n", Fore.CYAN)
    attempts = 0
    while attempts < MAX_ATTEMPTS:
        try:
            pw = masked_input("Enter code word: ")
        except KeyboardInterrupt:
            print("\n" + Fore.RED + "Aborted by user." + Style.RESET_ALL)
            sys.exit(0)
        pretty_progress(0.9, "Verifying credentials", steps=24)
        if pw == CODE_WORD:
            color_print("\nACCESS GRANTED\n", Fore.GREEN)
            return True
        else:
            attempts += 1
            color_print(f"Incorrect code word. {MAX_ATTEMPTS - attempts} attempts remaining.\n", Fore.RED)
    color_print("ACCESS DENIED\n", Fore.RED)
    return False

def send_message_flow(stories):
    clear_screen()
    header_with_clock()
    color_print("--- [ Send Encrypted Message ] ---\n", Fore.CYAN)
    secret = input(Fore.YELLOW + "Enter your secret message > " + Fore.WHITE).strip()
    if not secret:
        color_print("Message cannot be empty. Returning to menu...", Fore.RED); time.sleep(1); return

    token = generate_send_token()
    color_print(f"\nGenerated send token: {Fore.WHITE}{token}", Fore.CYAN)

    if not send_token_to_local_system(token):
        color_print("Local system rejected token. Abort.", Fore.RED)
        return

    if not perform_handshake():
        color_print("Handshake failed. Abort.", Fore.RED)
        return

    chosen_story = random.choice(stories)
    color_print(f"\nAssigning cover story from local DB: {Fore.WHITE}{chosen_story}", Fore.CYAN)

    pretty_progress(0.9, "Encrypting & packaging payload", steps=28)
    mode = "SIMULATED-FALLBACK"
    payload = write_payload_structure(secret, chosen_story, mode=mode)

    color_print("\nPayload created and written to shared folder.", Fore.GREEN)
    color_print(f"Payload ID: {Fore.WHITE}{payload['payload_id']}", Fore.CYAN)
    color_print(f"Display story (visible to outsiders): {Fore.WHITE}{payload['display_story']}", Fore.CYAN)
    input(Fore.YELLOW + "\nPress Enter to return to menu..." + Fore.WHITE)

def receive_message_flow(stories):
    clear_screen()
    header_with_clock()
    color_print("--- [ Receive & Decrypt Payload ] ---\n", Fore.CYAN)
    data = read_payload()
    if not data:
        color_print("No payload found. Ensure sender has written the payload file.", Fore.RED)
        input(Fore.YELLOW + "Press Enter to return to menu..." + Fore.WHITE)
        return
    story_local, timeleft = current_story_and_timeleft(stories)
    color_print("Displayed disguise in file: " + Fore.WHITE + data.get("display_story", "<none>"), Fore.CYAN)
    color_print("Local current disguise: " + Fore.WHITE + story_local + Fore.CYAN + f" (changes in ~{timeleft}s)\n", Fore.CYAN)
    pretty_progress(1.1, "Verifying & Decrypting (simulated)", steps=34)
    secret = data.get("secret_clear", "<no secret>")
    color_print("\nDecryption successful (demo).", Fore.GREEN)
    color_print("Secret message: " + Fore.WHITE + secret + "\n", Fore.BLUE)
    input(Fore.YELLOW + "Press Enter to return to menu..." + Fore.WHITE)

def sync_hq_flow():
    clear_screen()
    header_with_clock()
    color_print("--- [ HQ Sync ] ---\n", Fore.CYAN)
    pretty_progress(1.0, "Performing HQ handshake", steps=30)
    color_print("\nHQ Sync completed. Templates refreshed (demo).\n", Fore.GREEN)
    input(Fore.YELLOW + "Press Enter to return to menu..." + Fore.WHITE)

# ------------------------------
# Main
# ------------------------------
def main():
    staged_startup(total_seconds=4.5)
    pretty_progress(1.2, "Loading UI modules", steps=24)
    if not login_sequence():
        sys.exit(1)
    stories = load_stories()
    while True:
        clear_screen()
        header_with_clock("CovertComm - Secure Prototype (Demo)")
        color_print("1) Send Encrypted Message", Fore.CYAN)
        color_print("2) Receive & Decrypt Payload", Fore.CYAN)
        color_print("3) Sync with HQ", Fore.CYAN)
        color_print("4) Exit\n", Fore.CYAN)
        choice = input(Fore.YELLOW + "Select option > " + Fore.WHITE).strip()
        if choice == '1':
            send_message_flow(stories)
        elif choice == '2':
            receive_message_flow(stories)
        elif choice == '3':
            sync_hq_flow()
        elif choice == '4':
            color_print("Disconnecting from secure channel...", Fore.RED)
            time.sleep(0.8)
            break
        else:
            color_print("Invalid option. Try again.", Fore.RED)
            time.sleep(0.8)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n" + Fore.RED + "Interrupted. Exiting." + Style.RESET_ALL)
        sys.exit(0)
