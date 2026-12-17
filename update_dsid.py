"""Replace the DSID in .msd files: one file, or every .msd in a folder and its subfolders.

Saves a dated backup copy next to each .msd first, then updates the .msd itself.
Backups made by this script are skipped.
"""

# ============ EDIT THESE ============
# A folder (subfolders are included), or a single .msd file.
MSD_PATH = r"C:\Users\Ayite\Downloads"

# Put the new DSID between the quotes.
NEW_DSID = ""

# The DSID to replace. Can be blank if every file uses the same one.
# "ALL" replaces every DSID in every file, so use it with care.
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
BACKUP = re.compile(r"_backup_[0-9]{8}_[0-9]{6}[.]msd$", re.IGNORECASE)


def clean(value):
    value = value.strip()
    return value[5:] if value.upper().startswith("DSID=") else value


def find_msd_files(path, problems):
    if os.path.isfile(path):
        return [path]

    def skipped(error):
        problems.append("{}: {}".format(error.filename, error.strerror))

    paths = []
    for current, _, names in os.walk(path, onerror=skipped):
        paths.extend(os.path.join(current, n) for n in names
                     if n.lower().endswith(".msd") and not BACKUP.search(n))
    return sorted(paths, key=str.lower)


def read_entries(path):
    with zipfile.ZipFile(path) as z:
        return [(info, z.read(info)) for info in z.infolist()]


def is_json(info):
    return info.filename.lower().endswith(".json")


def dsids_in(path):
    return {m.group(2).decode("utf-8", "replace").lower()
            for info, data in read_entries(path) if is_json(info)
            for m in DSID.finditer(data)}


def update_file(path, new, old):
    """Back up and update one .msd. Returns (backup path, [(json name, old value)])."""
    changes = []
    updated = []
    for info, data in read_entries(path):
        if is_json(info):
            def replace(match):
                current = match.group(2).decode("utf-8", "replace")
                if (old and old != "all" and current.lower() != old) or current == new:
                    return match.group(0)
                changes.append((info.filename, current))
                return match.group(1) + new.encode("ascii")
            data = DSID.sub(replace, data)
        updated.append((info, data))
    if not changes:
        return None, changes

    backup = os.path.splitext(path)[0] + time.strftime("_backup_%Y%m%d_%H%M%S") + ".msd"
    if os.path.exists(backup):
        raise OSError("backup already exists: " + backup)
    shutil.copy2(path, backup)

    # Build the new file separately, then swap it in, so a failure
    # part way through can't leave a half-written .msd.
    temp = path + ".tmp"
    try:
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as z:
            for info, data in updated:
                z.writestr(info, data)  # keeps each entry's name, date and compression
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.remove(temp)
        raise
    return backup, changes


def main():
    new = clean(NEW_DSID)
    old = clean(OLD_DSID).lower()

    if not new:
        print("ERROR: enter a value for NEW_DSID at the top of this script.")
        return
    if not VALID.fullmatch(new):
        print("ERROR: '{}' is not a valid DSID (32 hex digits, dashes optional)".format(new))
        return
    if not os.path.exists(MSD_PATH):
        print("ERROR: file or folder not found: " + MSD_PATH)
        return

    # Look at every file before changing any of them.
    problems = []
    used_by = {}  # DSID -> list of .msd files that use it
    readable = []
    msd_files = find_msd_files(MSD_PATH, problems)
    for path in msd_files:
        try:
            values = dsids_in(path)
        except Exception as e:  # one bad file shouldn't stop the rest
            problems.append("{}: {}".format(path, e))
            continue
        readable.append(path)
        for value in values:
            used_by.setdefault(value, []).append(path)

    stop = None
    others = [v for v in used_by if v != new.lower()]
    if not used_by:
        stop = "No DSIDs found. Nothing was changed."
    elif old and old != "all" and old not in used_by:
        stop = "ERROR: OLD_DSID {} was not found. Nothing was changed.".format(old)
    elif len(others) > 1 and not old:
        stop = ('ERROR: found several different DSIDs. Nothing was changed.\n'
                'Set OLD_DSID to the one to replace, or to "ALL".')
    if stop:
        print(stop)
        for value in sorted(used_by):
            print("    {}  (in {} .msd file(s))".format(value, len(used_by[value])))
            for path in used_by[value]:
                print("        " + path)
    else:
        files_changed = values_changed = 0
        for path in readable:
            try:
                backup, changes = update_file(path, new, old)
            except Exception as e:
                problems.append("{}: NOT changed. Is it open in another program? ({})".format(path, e))
                continue
            if not changes:
                continue
            files_changed += 1
            values_changed += len(changes)
            print("=" * 70)
            print(path)
            for name, previous in changes:
                print(name)
                print("    {} -> {}".format(previous, new))
            print("Backup saved: " + backup)
        print("=" * 70)
        print("{} .msd file(s) checked, {} updated, {} value(s) changed".format(
            len(msd_files), files_changed, values_changed))

    if problems:
        print()
        print("{} problem(s):".format(len(problems)))
        for problem in problems:
            print("    " + problem)


if __name__ == "__main__":
    main()
    # Keep the window open when double-clicked (not needed in IDLE).
    if "idlelib" not in sys.modules and sys.stdin and sys.stdin.isatty():
        input("Press Enter to close...")
