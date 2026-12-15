# Complete V177 research archive
The binary files in `archive/` are ordered consecutive chunks of one tar.xz.
Clone or download the branch; from the v177_development directory:
```sh
cat archive/part-* > v177_complete.tar.xz
sha256sum v177_complete.tar.xz
tar -xJf v177_complete.tar.xz
(cd v177 && sha256sum -c MANIFEST.sha256)
```
Compare the complete SHA-256 with ARCHIVE_INDEX.json. Per-chunk SHA-256,
Git blob IDs and full compressed archive length are recorded there.
The recovered v177 folder contains complete engine source, tests, actual raw
statements and old formal controls, independent reference computations and
values, 256 primary CLI results plus 3 supplemental ladder results, complete
checked certificates, process measurements, raw logs, replay and diagnostic
records. No V176 private addendum is included. Local complete archive
reconstruction and every manifest file passed before publication.
