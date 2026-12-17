# Changelog

The version is in the script file names, in the zip name, and printed when a script runs.

## v1.5 - 2026-12-16
- The update script no longer stops when it finds different DSIDs. Blank `OLD_DSID` replaces all of them; a value in `OLD_DSID` replaces only that one.

## v1.4 - 2026-12-16
- Script file names now include the version, and each script prints its version when it runs.
- First version published as a release zip.

## v1.3 - 2026-12-16
- The update script saves backups to a separate `BACKUP_FOLDER`, in a dated folder for each run.

## v1.2 - 2026-12-16
- The update script works on a folder and its subfolders, or on a single `.msd`. `MSD_PATH` replaces `MSD_FILE`.

## v1.1 - 2026-12-16
- The finder checks every `.msd` in a folder and its subfolders. `MSD_FOLDER` replaces `MSD_FILE`.

## v1.0 - 2026-12-16
- First version: find and update DSIDs in one `.msd`, with a backup.
