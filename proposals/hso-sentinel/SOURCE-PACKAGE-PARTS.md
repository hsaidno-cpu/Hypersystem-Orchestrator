# Source archive reconstruction

The full source snapshot contains 30 files and is stored as Base64 text fragments so it can be committed through the GitHub text-file API without introducing a binary upload path.

Run from the repository root:

```bash
bash scripts/assemble-hso-sentinel-source.sh
```

Expected archive: `proposals/hso-sentinel/source-package-v0.1.1.tar.gz`  
Expected SHA-256: `f9012187d29a7300912c774f242c829cefffb70ca6c3c837e01e1a1b377c710f`

Concatenation order:
- `source-package-v0.1.1.tar.gz.b64.00` through `.06`
- `source-package-v0.1.1.tar.gz.b64.07.00` through `.07.05`

Each fragment is independently checked against the local fragment SHA-256 before this file was committed. The assembly script checks the final archive SHA-256 and validates the tar/gzip structure. Do not concatenate lexically with a wildcard: it can include obsolete or unexpected fragments. Use the explicit ordered list in the script.

The platform package ZIP and the HSO source tarball are separate artifacts. Their digests are not interchangeable. Source/package parity is still `NOT_COMPARED` until the complete Plugin Creator archive is read back and compared file-by-file.