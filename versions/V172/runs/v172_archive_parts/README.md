# Complete V172 raw experiment archive

The three binary part files are consecutive bytes of one xz-compressed tar archive. No data is omitted. The parts are used to stay within publishing payload limits. SHA256SUMS.txt checks every part. Reassemble and verify from this directory:

```sh
sha256sum -c SHA256SUMS.txt
cat v172_development.tar.xz.part00 v172_development.tar.xz.part01 v172_development.tar.xz.part02 > v172_development.tar.xz
echo '387146c6005c97db084b4f88bcc7ca1e6e4decda690f383eec83637b7aa7c15a  v172_development.tar.xz' | sha256sum -c -
tar -xJf v172_development.tar.xz
(cd v172_development && sha256sum -c MANIFEST.sha256)
```

221 tar entries (including the enclosing directory); all 207 run records, protocol, source freeze manifest, verification and replay logs, regression log, compact results and post-analysis script/results. All parts uploaded with user authorization. 
