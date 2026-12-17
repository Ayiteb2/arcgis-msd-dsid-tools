# ArcGIS MSD DSID tools

**Current version: v1.5.** Download the zip from [Releases](https://github.com/Ayiteb2/arcgis-msd-dsid-tools/releases/latest). See [CHANGELOG.md](CHANGELOG.md) for what changed.

Two Python scripts for the DSID (data store ID) values in ArcGIS `.msd` files. Standard library only.

| Script | What it does |
|---|---|
| `find_dsid_v1.5.py` | Checks every `.msd` in a folder and its subfolders, and lists each JSON file that has a DSID, with its value. Read-only. |
| `update_dsid_v1.5.py` | Works on one `.msd`, or every `.msd` in a folder and its subfolders. Backs up each file, replaces the DSID and prints the old and new values. |

## How to use

1. Open the script in IDLE or Notepad.
2. Edit the settings at the top: `MSD_FOLDER` in `find_dsid_v1.5.py`, or `MSD_PATH`, `BACKUP_FOLDER` and `NEW_DSID` in `update_dsid_v1.5.py`.
3. Save, then press F5 in IDLE or double-click the script.

Backups are saved in `BACKUP_FOLDER`. Each run gets its own `<date>_<time>` folder, with the same subfolders and file names as the originals.
To undo an update, copy the files from that folder back over the updated ones.

Leave `OLD_DSID` blank to replace every DSID found, even if there are different ones. Enter a DSID there to replace only that one. Run the finder first to see which DSIDs are in use.
Files in `BACKUP_FOLDER` are never updated.
