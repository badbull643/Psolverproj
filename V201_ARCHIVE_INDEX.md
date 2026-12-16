# V201 complete checkpoint (split archive)
The archive is split for upload. Download all numbered v201_complete.tar.xz.part* files and v201_parts.sha256 and v201_complete.sha256 into one directory. Verify and reassemble:
```sh
sha256sum -c v201_parts.sha256
cat v201_complete.tar.xz.part* > v201_complete.tar.xz
sha256sum -c v201_complete.sha256
tar -xJf v201_complete.tar.xz
cd v201_development
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 development_fixtures.sha256 inputs_frozen.sha256 results_frozen.sha256
```
Complete archive includes every cold answer/process/replay record, every task and reference, complete inherited source and learning fixtures, new sources, tests, logs and portable local freeze Git history. Selected files are additionally exposed in the branch for convenient review. Original local archive extraction verified all 5505 listed entries.
