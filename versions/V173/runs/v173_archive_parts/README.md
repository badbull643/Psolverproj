# Complete V173 development raw archive

216 individual files are listed in the internal MANIFEST.sha256 (plus that manifest itself). Includes all 204 experiment records, all measurements/certificates/traces, independent replay and regression logs, prospective freeze materials, protocols, and post-analysis. The archive is split into six consecutive binary parts, without omissions.

From this directory:

```sh
sha256sum -c SHA256SUMS.txt
cat v173_development.tar.xz.part[0-9][0-9] > v173_development.tar.xz
echo 'cdebe3c332deabce715af9205a70e85b3de132662206a835af6558275c8e95db  v173_development.tar.xz' | sha256sum -c -
xz -t v173_development.tar.xz
tar -xf v173_development.tar.xz
(cd v173_development && sha256sum -c MANIFEST.sha256)
```

The compressed archive was locally reconstructed byte-for-byte from parts and integrity tested before publication. Source freeze: 9b78cc7b720f349262dfe28cd5fcc0785982cd1d.
