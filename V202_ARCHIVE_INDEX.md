# V202 complete checkpoint
Download all v202_complete.tar.xz.part* files plus v202_parts.sha256 and v202_complete.sha256 into one directory. Verify and assemble:
```sh
sha256sum -c v202_parts.sha256
cat v202_complete.tar.xz.part* > v202_complete.tar.xz
sha256sum -c v202_complete.sha256
tar -xJf v202_complete.tar.xz
cd v202_development
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 development_fixtures.sha256 inputs_frozen.sha256 results_frozen.sha256
```
Full source, libraries, 344 literal inputs and references, every cold output/process/replay, raw development records, tests, logs, and portable local Git freeze history included. Selected review files also visible in branch. Original archive extraction checked every listed entry.
