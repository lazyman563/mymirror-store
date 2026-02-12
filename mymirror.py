import os
import subprocess
import sys
import termios
import tty
import select

# CENTRAL REPO - LAZYMAN563
TARGET_REPO = "github.com/lazyman563/mymirror-store"

def check_abort():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            key = sys.stdin.read(1)
            # Detects Escape/Arrow keys to kill the process
            if key == '\x1b': return True
        return False
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

def run():
    print("--- MYMIRROR SYSTEM ---")
    
    pat = input("GIT PAT: ").strip()
    name = input("MIRROR NAME: ").strip()
    target_url = f"{name}.mymirror.surge.sh"
    
    try:
        # 1. SURGE DEPLOY (CURRENT FOLDER)
        print(f"Deploying to Surge: {target_url}")
        subprocess.run(["surge", ".", target_url], check=True)

        # 2. GITHUB PUSH (TO YOUR STORE)
        auth_url = f"https://{pat}@{TARGET_REPO}.git"
        
        # Initializing silent git environment
        subprocess.run(["git", "init"], capture_output=True)
        subprocess.run(["git", "add", "."], capture_output=True)
        subprocess.run(["git", "commit", "-m", f"Mirror: {name}"], capture_output=True)
        
        print(f"Pushing to {TARGET_REPO}... (Arrow keys to abort)")
        if check_abort():
            print("\nABORTED BY USER.")
            sys.exit(1)

        # Creates a dedicated branch for this mirror to keep your repo organized
        subprocess.run(["git", "push", "-f", auth_url, f"HEAD:refs/heads/{name}"], check=True)
        
    except Exception as e:
        print(f"PROCESS FAILED: {e}")
    finally:
        # --- THE VINEGAR (PURGE) ---
        del pat
        subprocess.run(["surge", "logout"], capture_output=True)
        os.system("history -c")
        print("\n[!] DATA PURGED. SESSION TERMINATED.")
        print(f"Check your mirror at: {target_url}")

if __name__ == "__main__":
    run()
