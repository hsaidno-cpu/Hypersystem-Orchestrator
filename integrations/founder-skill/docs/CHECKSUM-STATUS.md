# Founder Skill — Checksum and Integrity Status

## Source integrity basis

- Repository: `https://github.com/Jakeschincariol/founder-skill`
- Pinned commit: `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`
- File blobs inventoried: 30
- Recursive tree entries: 44
- Every source path and Git blob SHA is recorded in `source-pin.json`.
- The parent HSO tree records the upstream commit through a Git submodule gitlink.

## SHA-256 archive status

`PENDING_ARCHIVE_BYTES`. The GitHub connector exposed repository text and Git object metadata but did not supply exact source archive bytes for a package-archive SHA-256. Do not substitute a Git blob SHA or commit SHA for an archive digest.

## Required next step

After a reproducible archive of the exact pinned commit is materialized in an authorized build environment:
1. record filename and byte length;
2. calculate SHA-256 from the exact archive bytes;
3. verify that the archive unpacks to the same source revision;
4. store the digest with archive identity and capture time;
5. update checksum status only after independent read-back.
