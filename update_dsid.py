"""Replace the DSID in the JSON files inside an .msd file.

Saves a dated backup copy next to the .msd first, then updates the .msd itself.
"""

# ============ EDIT THESE ============
MSD_FILE = r"C:\Users\Ayite\Downloads\Updated_edit_postes.msd"

# Put the new DSID between the quotes.
NEW_DSID = ""

# Optional. Only matters if the file has several different DSIDs:
# enter the one to replace, or "ALL" to replace every one.
OLD_DSID = ""
# ====================================

import os
import re
import shutil
import sys
import time
import zipfile

# The value ends at a quote, backslash (x5c), semicolon or whitespace.
DSID = re.compile(rb'(DSID=)([^"\x5c;\s]*)', re.IGNORECASE)
# 32 hex digits, with or without GUID dashes.
VALID = re.compile(r"[0-9a-f]{32}|[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.IGNORECASE)


def clean(value):
    value = value.strip()
    return value[5:] if value.upper().startswith("DSID=") else value


def main():
    new = clean(NEW_DSID)
    old = clean(OLD_DSID).lower()

    if not new:
        print("ERROR: enter a value for NEW_DSID at the top of this script.")
        return
    if not VALID.fullmatch(new):
        print("ERROR: '{}' is not a valid DSID (32 hex digits, dashes optional)".format(new))
        return

    try:
        with zipfile.ZipFile(MSD_FILE) as z:
            entries = [(info, z.read(info)) for info in z.infolist()]
    except (OSError, zipfile.BadZipFile) as e:
        print("ERROR: could not read {}: {}".format(MSD_FILE, e))
        return

    found = {m.group(2).decode("utf-8", "replace").lower()
             for info, data in entries if info.filename.lower().endswith(".json")
             for m in DSID.finditer(data)}
    if not found:
        print("No DSIDs found. Nothing written.")
        return
    if old and old != "all" and old not in found:
        print("ERROR: OLD_DSID {} is not in this file. Found:".format(old))
        for value in sorted(found):
            print("    " + value)
        return
    if len(found) > 1 and not old:
        print("ERROR: this file has several different DSIDs:")
        for value in sorted(found):
            print("    " + value)
        print('Set OLD_DSID to the one to replace, or to "ALL".')
        return

    changed = 0

    def replace(match):
        nonlocal changed
        current = match.group(2).decode("utf-8", "replace")
        if (old and old != "all" and current.lower() != old) or current == new:
            return match.group(0)
        changed += 1
        print("    {} -> {}".format(current, new))
        return match.group(1) + new.encode("ascii")

    updated = []
    for info, data in entries:
        if info.filename.lower().endswith(".json") and DSID.search(data):
            print(info.filename)
            data = DSID.sub(replace, data)
        updated.append((info, data))

    if not changed:
        print("Already set to that DSID. Nothing written.")
        return

    base = os.path.splitext(MSD_FILE)[0]
    backup = base + time.strftime("_backup_%Y%m%d_%H%M%S") + ".msd"
    temp = MSD_FILE + ".tmp"
    print()
    try:
        if os.path.exists(backup):
            raise OSError("backup already exists: " + backup)
        shutil.copy2(MSD_FILE, backup)
        print("Backup saved: " + backup)

        # Build the new file separately, then swap it in, so a failure
        # part way through can't leave a half-written .msd.
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as z:
            for info, data in updated:
                z.writestr(info, data)  # keeps each entry's name, date and compression
        os.replace(temp, MSD_FILE)
    except OSError as e:
        if os.path.exists(temp):
            os.remove(temp)
        print("ERROR: {}".format(e))
        print("The .msd was NOT changed. Is it open in another program?")
        return

    print("{} value(s) updated in: {}".format(changed, MSD_FILE))


if __name__ == "__main__":
    main()
    # Keep the window open when double-clicked (not needed in IDLE).
    if "idlelib" not in sys.modules and sys.stdin and sys.stdin.isatty():
        input("Press Enter to close...")
