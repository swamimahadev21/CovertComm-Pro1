import os
import sys
import time
import json
import random
import datetime
from colorama import init, Fore, Style

# Initialize colorama for cross-platform ANSI color support
init(autoreset=True)

# --- Configuration ---
CODE_WORD = "171978"
MAX_ATTEMPTS = 3
STORY_FILE = "stories.txt"
PAYLOAD_FILE = "covertcomm_payload.json"
STORY_ROTATION_SECONDS = 30

# --- ANSI Color Codes ---
class Colors:
    RED = Fore.RED
    GREEN = Fore.GREEN
    YELLOW = Fore.YELLOW
    BLUE = Fore.BLUE
    CYAN = Fore.CYAN
    WHITE = Fore.WHITE
    RESET = Style.RESET_ALL

# --- Helper Functions ---
def clear_screen():
    """Clears the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def type_writer(text, delay=0.03):
    """Prints text with a typewriter effect."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def progress_bar(duration, description):
    """Displays a simple progress bar."""
    sys.stdout.write(f"{Colors.CYAN}{description}: [")
    for i in range(20):
        sys.stdout.write("#")
        sys.stdout.flush()
        time.sleep(duration / 20)
    sys.stdout.write("] 100%\n")

def load_stories():
    """Loads cover stories from the text file."""
    try:
        with open(STORY_FILE, 'r') as f:
            stories = [line.strip() for line in f if line.strip()]
        if not stories:
            print(f"{Colors.RED}Error: '{STORY_FILE}' is empty. Please add cover stories.")
            sys.exit(1)
        return stories
    except FileNotFoundError:
        print(f"{Colors.RED}Error: '{STORY_FILE}' not found. Make sure it's in the same directory.")
        sys.exit(1)

def get_current_story_and_index(stories):
    """Gets the current story based on a time-based rotation."""
    current_epoch = int(time.time())
    index = (current_epoch // STORY_ROTATION_SECONDS) % len(stories)
    return stories[index], index

def get_time_left():
    """Calculates time left until the next story rotation."""
    current_epoch = int(time.time())
    return STORY_ROTATION_SECONDS - (current_epoch % STORY_ROTATION_SECONDS)

# --- Core Feature Functions ---
def display_logo():
    """Displays the welcome message."""
    # The ASCII art logo has been removed as requested.
    print(f"\n{Colors.GREEN}============================")
    print(f"{Colors.GREEN}  Entered Secured Connection  ")
    print(f"{Colors.GREEN}============================\n")
    time.sleep(1.5)

def login_sequence():
    """Handles the initial terminal login process."""
    type_writer(f"{Colors.CYAN}Initializing secure terminal...", 0.05)
    progress_bar(1.5, "Establishing quantum-entangled link")
    
    attempts = 0
    while attempts < MAX_ATTEMPTS:
        try:
            password = input(f"{Colors.YELLOW}Enter code word: {Colors.WHITE}")
            if password == CODE_WORD:
                print(f"\n{Colors.GREEN}ACCESS GRANTED")
                time.sleep(1)
                return True
            else:
                attempts += 1
                print(f"{Colors.RED}Incorrect code word. {MAX_ATTEMPTS - attempts} attempts remaining.")
        except KeyboardInterrupt:
            print(f"\n{Colors.RED}Operation aborted by user.")
            sys.exit(0)

    print(f"\n{Colors.RED}==================")
    print(f"{Colors.RED}   ACCESS DENIED  ")
    print(f"{Colors.RED}==================")
    return False

def send_message(stories):
    """Simulates sending an encrypted message."""
    clear_screen()
    print(f"{Colors.CYAN}---[ Send Encrypted Message ]---\n")
    try:
        secret_message = input(f"{Colors.YELLOW}Enter your secret message > {Colors.WHITE}")
        if not secret_message:
            print(f"{Colors.RED}Message cannot be empty.")
            time.sleep(2)
            return

        progress_bar(2, "Encrypting message with AES-256")
        
        # Simulate encrypted blob
        encrypted_blob = ''.join(random.choices('0123456789abcdef', k=128))
        print(f"{Colors.BLUE}Simulated Cyphertext: {encrypted_blob[:64]}...")

        cover_story, _ = get_current_story_and_index(stories)
        print(f"\n{Colors.CYAN}Using AI Cover Story: '{Colors.WHITE}{cover_story}{Colors.CYAN}'")

        payload = {
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "secret_message": secret_message,
        }

        with open(PAYLOAD_FILE, 'w') as f:
            json.dump(payload, f, indent=4)
        
        print(f"\n{Colors.GREEN}Message payload embedded and ready for exfiltration.")
        input(f"\n{Colors.YELLOW}Press Enter to return to the main menu...")

    except KeyboardInterrupt:
        print(f"\n{Colors.RED}Send operation cancelled.")
        time.sleep(2)

def receive_message(stories):
    """Simulates receiving and decrypting a message."""
    clear_screen()
    print(f"{Colors.CYAN}---[ Receive & Decrypt Payload ]---\n")
    
    if not os.path.exists(PAYLOAD_FILE):
        print(f"{Colors.RED}No payload file ('{PAYLOAD_FILE}') found. Nothing to decrypt.")
        input(f"\n{Colors.YELLOW}Press Enter to return to the main menu...")
        return
        
    cover_story, _ = get_current_story_and_index(stories)
    time_left = get_time_left()
    print(f"{Colors.CYAN}Current Cover Story: '{Colors.WHITE}{cover_story}{Colors.CYAN}'")
    print(f"{Colors.CYAN}Story changes in: {Colors.YELLOW}{time_left} seconds\n")

    progress_bar(2, "Decrypting payload")

    try:
        with open(PAYLOAD_FILE, 'r') as f:
            payload = json.load(f)
        
        timestamp = payload.get("timestamp", "N/A")
        secret_message = payload.get("secret_message", "N/A")

        print(f"\n{Colors.GREEN}Decryption successful.")
        print(f"{Colors.BLUE}Timestamp: {Colors.WHITE}{timestamp}")
        print(f"{Colors.BLUE}Secret Message: {Colors.WHITE}{secret_message}")

    except (json.JSONDecodeError, KeyError):
        print(f"{Colors.RED}Payload file is corrupted or in an invalid format.")

    input(f"\n{Colors.YELLOW}Press Enter to return to the main menu...")

def sync_hq():
    """Simulates syncing with headquarters."""
    clear_screen()
    print(f"{Colors.CYAN}---[ Sync with HQ ]---\n")
    print("Initiating handshake protocol...")
    time.sleep(1)
    
    handshake_frames = ["[ <-> ]", "[<-->]", "[<--->]", "[ <--> ]"]
    for _ in range(3):
        for frame in handshake_frames:
            sys.stdout.write(f"\r{Colors.YELLOW}Syncing... {frame}")
            sys.stdout.flush()
            time.sleep(0.2)
            
    print(f"\r{Colors.GREEN}Syncing... [COMPLETE]")
    print(f"{Colors.GREEN}\nTemplates updated successfully.")
    input(f"\n{Colors.YELLOW}Press Enter to return to the main menu...")

# --- Main Application Logic ---
def main():
    """Main function to run the terminal application."""
    clear_screen()
    display_logo()
    if not login_sequence():
        sys.exit(1)

    stories = load_stories()

    while True:
        clear_screen()
        print(f"{Colors.BLUE}CovertComm")
        print(f"{Colors.BLUE}==========")
        print(f"{Colors.CYAN}1) Send Encrypted Message")
        print(f"{Colors.CYAN}2) Receive & Decrypt Payload")
        print(f"{Colors.CYAN}3) Sync with HQ")
        print(f"{Colors.CYAN}4) Exit")
        print("==========")
        
        try:
            choice = input(f"{Colors.YELLOW}Select an option > {Colors.WHITE}")
            
            if choice == '1':
                send_message(stories)
            elif choice == '2':
                receive_message(stories)
            elif choice == '3':
                sync_hq()
            elif choice == '4':
                print(f"{Colors.RED}Disconnecting from secure channel...")
                time.sleep(1)
                break
            else:
                print(f"{Colors.RED}Invalid option. Please try again.")
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n{Colors.RED}Disconnecting from secure channel...")
            time.sleep(1)
            sys.exit(0)

if __name__ == "__main__":
    main()
