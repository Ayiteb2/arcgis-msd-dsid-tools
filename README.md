# ArcGIS MSD DSID tools

Two Python scripts for the DSID (data store ID) values in ArcGIS `.msd` files. Standard library only.

| Script | What it does |
|---|---|
| `find_dsid.py` | Checks every `.msd` in a folder and its subfolders, and lists each JSON file that has a DSID, with its value. Read-only. |
| `update_dsid.py` | Works on one `.msd`, or every `.msd` in a folder and its subfolders. Backs up each file, replaces the DSID and prints the old and new values. |

## How to use

1. Open the script in IDLE or Notepad.
2. Edit the settings at the top: `MSD_FOLDER` in `find_dsid.py`, or `MSD_PATH`, `BACKUP_FOLDER` and `NEW_DSID` in `update_dsid.py`.
3. Save, then press F5 in IDLE or double-click the script.

Backups are saved in `BACKUP_FOLDER`. Each run gets its own `<date>_<time>` folder, with the same subfolders and file names as the originals.
To undo an update, copy the files from that folder back over the updated ones.

If the files use several different DSIDs, nothing is changed until you set `OLD_DSID` to the one to replace, or to `"ALL"`.
Files in `BACKUP_FOLDER` are never updated.
