# Complete V175 integration experiment archive
Three consecutive binary parts reconstruct the full audit: 1296 individually checksummed files plus the internal manifest. Includes 80 literal statements/encodings, all 160 measured executions, outputs, libraries, timing and process logs, saved native certificates, independent reference and replay checks, pre-freeze harness logs, exposed-only diagnostic and generated plans, source/input freeze manifests and analysis. No measured failures omitted. Frozen V175 engine source is in versions/V175/psolve.
From this directory:
```sh
sha256sum -c SHA256SUMS.txt
cat v175_development.tar.xz.part[0-9][0-9] > v175_development.tar.xz
echo '9b3a80af896fdedcf1ac13f81c298e300cc58159ec4ec685dcd002a4909454f9  v175_development.tar.xz' | sha256sum -c -
xz -t v175_development.tar.xz
tar -xf v175_development.tar.xz
(cd v175_development && sha256sum -c MANIFEST.sha256)
```
Source freeze d714a00b0df1d28fd768b7e6fbd6454d907906d8; input freeze a7769430379a5b1aa6955a0eccd58a0b815b85e8. Complete raw publication explicitly approved.
