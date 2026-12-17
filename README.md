# ArcGIS MSD DSID tools

Two Python scripts for the DSID (data store ID) values in ArcGIS `.msd` files. Standard library only.

| Script | What it does |
|---|---|
| `find_dsid.py` | Checks every `.msd` in a folder and its subfolders, and lists each JSON file that has a DSID, with its value. Read-only. |
| `update_dsid.py` | Works on one `.msd`, or every `.msd` in a folder and its subfolders. Backs up each file, replaces the DSID and prints the old and new values. |

## How to use

1. Open the script in IDLE or Notepad.
2. Edit the settings at the top: `MSD_FOLDER` in `find_dsid.py`, or `MSD_PATH` and `NEW_DSID` in `update_dsid.py`.
3. Save, then press F5 in IDLE or double-click the script.

Backups are saved next to the `.msd` as `<name>_backup_<date>_<time>.msd`.
To undo an update, delete the updated `.msd` and rename the backup to the original name.

If the files use several different DSIDs, nothing is changed until you set `OLD_DSID` to the one to replace, or to `"ALL"`.
Backups made by the script are never updated.
