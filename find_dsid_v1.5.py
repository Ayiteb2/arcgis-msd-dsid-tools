"""List every DSID in all the .msd files in a folder and its subfolders. Read-only."""

# ============ EDIT THIS ============
MSD_FOLDER = r"C:\Users\Ayite\Downloads"
# ===================================

VERSION = "1.5"

import os
import re
import sys
import zipfile

# The value ends at a quote, backslash (x5c), semicolon or whitespace.
DSID = re.compile(rb'DSID=([^"\x5c;\s]*)', re.IGNORECASE)


def find_msd_files(folder, problems):
    def skipped(error):
        problems.append("{}: {}".format(error.filename, error.strerror))

    paths = []
    for current, _, names in os.walk(folder, onerror=skipped):
        paths.extend(os.path.join(current, n) for n in names if n.lower().endswith(".msd"))
    return sorted(paths, key=str.lower)


def read_dsids(path):
    """Return a list of (json file name, [DSIDs]) for one .msd file."""
    results = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.lower().endswith(".json"):
                found = [v.decode("utf-8", "replace") for v in DSID.findall(z.read(name))]
                if found:
                    results.append((name, found))
    return results


def main():
    print("find_dsid v" + VERSION)
    if not os.path.isdir(MSD_FOLDER):
        print("ERROR: folder not found: " + MSD_FOLDER)
        return

    problems = []
    msd_files = find_msd_files(MSD_FOLDER, problems)
    json_count = 0
    used_by = {}  # DSID -> set of .msd files that use it

    for path in msd_files:
        print("=" * 70)
        print(path)
        try:
            results = read_dsids(path)
        except Exception as e:  # one bad file shouldn't stop the rest
            print("    ERROR: could not read this file: {}".format(e))
            problems.append("{}: {}".format(path, e))
            continue
        if not results:
            print("    No DSIDs found")
        for name, found in results:
            json_count += 1
            print(name)
            for value in found:
                print("    DSID=" + value)
                used_by.setdefault(value, set()).add(path)

    print("=" * 70)
    print("{} .msd file(s) checked, {} JSON file(s) with a DSID, {} unique value(s)".format(
        len(msd_files), json_count, len(used_by)))
    for value in sorted(used_by):
        print("    {}  (in {} .msd file(s))".format(value, len(used_by[value])))

    if problems:
        print()
        print("{} item(s) could not be read:".format(len(problems)))
        for problem in problems:
            print("    " + problem)


if __name__ == "__main__":
    main()
    # Keep the window open when double-clicked (not needed in IDLE).
    if "idlelib" not in sys.modules and sys.stdin and sys.stdin.isatty():
        input("Press Enter to close...")
