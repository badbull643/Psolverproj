# Complete V174 cross-domain audit raw archive

The two consecutive binary parts reconstruct the full audit: 1168 individually checksummed files plus the internal manifest. Includes 48 original statements, all literal encodings, 144 general process records, 48 projection attempts and 30 native controller measurements/certificates (within the ten admitted projection records), stdout/stderr logs, fresh libraries, independent references, source/input freeze hashes, scoring and replay. No failures omitted. The unchanged solver source is in versions/V174/psolve (same Git tree as V173).

From this directory:
```sh
sha256sum -c SHA256SUMS.txt
cat v174_development.tar.xz.part[0-9][0-9] > v174_development.tar.xz
echo '2eeec0e2163f7a5b3022f5feae80f993415054ce11d615f2fc1c0c3edd53e4af  v174_development.tar.xz' | sha256sum -c -
xz -t v174_development.tar.xz
tar -xf v174_development.tar.xz
(cd v174_development && sha256sum -c MANIFEST.sha256)
```
Source freeze 23894bb268a69c1e149cc3ed9d450e51c63d466e; input freeze e0c27a529d4aa2799ccb5fda688f925728cbce60. Complete archive user-approved.
