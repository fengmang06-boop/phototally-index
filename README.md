# Proofroll · Cross-computer index

Compare a Google Photos Takeout folder with a backup on another computer using two small lists of SHA-256 fingerprints. Renaming a file makes no difference. If two files have the same name and size but different bytes, they count separately.

Runs locally with Python 3.10+ and the standard library. No Google credentials or network connection needed. The only file the scanner writes is the new index you specify. Existing indexes are never overwritten.

## Try it

On the computer with the old backup, scan the folder containing your photos and videos.

```sh
python phototally_index.py scan "/path/to/old/backup" old.ptindex
```

Copy just old.ptindex to the other computer. Extract your Takeout ZIPs and scan the photo folder. The source index goes first in the comparison.

```sh
python phototally_index.py scan "/path/to/Takeout/Google Photos" source.ptindex
python phototally_index.py compare source.ptindex old.ptindex
```

Example output from a six-image test with four renamed matches

```text
4 matched, 2 unmatched, 54732 unmatched bytes.
```

## What's in the index?

A UTF-8 JSON object containing a format tag, UTC timestamp and one pair of SHA-256 and byte length per distinct file. It contains no names, photos or folder paths. Keep it private. Someone who already has a copy of a photo could check whether its fingerprint is present. Only compare trusted, recent snapshots.

The tool uses the extension list in the script. It skips symlinks and unrelated files, including ZIPs and metadata sidecars. An empty media file or read error fails the scan. Re-encoding or metadata edits change file bytes. A match cannot tell you whether a backup is still readable today, whether every album was exported, or whether the file decodes. Never delete originals based on this output.

## Prefer to scan ZIPs or see filenames?

This is a companion to [Proofroll Pro](https://proofroll.comet-mink-8698.chatgpt.site/?utm_source=github), our commercial desktop browser tool. Load old.ptindex into box 2 of the [free checker](https://proofroll.comet-mink-8698.chatgpt.site/demo?utm_source=github) to compare unextracted ZIPs and export reports. Packaging your own media with an offline album viewer is an optional $9 purchase. Neither a purchase nor an account is needed for this script.

Run tests with `python -m unittest -v`. Report reproducible bugs with synthetic examples. Please don't post personal media, filenames or indexes.

