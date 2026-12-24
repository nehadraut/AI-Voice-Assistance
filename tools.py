"""Safe desktop commands. Only the actions listed here can ever run."""
import datetime
import platform
import shutil
import subprocess
import webbrowser
from pathlib import Path

APPS = {"notepad": "notepad.exe", "calculator": "calc.exe",
        "paint": "mspaint.exe", "file explorer": "explorer.exe"}
SITES = {"youtube": "https://youtube.com", "google": "https://google.com",
         "github": "https://github.com", "gmail": "https://mail.google.com"}


def run_command(text):
    """Return a reply if the text is a desktop command, otherwise None."""
    t = text.lower().strip(" .?!")
    if t.startswith("open "):
        name = t[5:]
        if name in APPS:
            subprocess.Popen(APPS[name])
            return f"Opening {name}."
        if name in SITES:
            webbrowser.open(SITES[name])
            return f"Opening {name}."
    if t in ("what time is it", "what is the time", "what is today's date", "what is the date"):
        return datetime.datetime.now().strftime("It is %I:%M %p on %A, %d %B %Y.")
    if t == "system information":
        free = shutil.disk_usage(Path.home()).free / 1024 ** 3
        return f"{platform.system()} {platform.release()}, {free:.0f} GB free on your disk."
    if t.startswith("search file "):
        word = t[12:]
        found = []
        for folder in ("Desktop", "Documents", "Downloads"):
            found += [str(p) for p in (Path.home() / folder).glob("*") if word in p.name.lower()]
        return "Found: " + ", ".join(found[:5]) if found else "No matching file found."
    return None