# V176 full raw experiment archive
The seven consecutive binary parts reconstruct the complete xz-compressed tar archive. Download the raw binary bytes of all part00 through part06 to one directory (not the GitHub HTML pages), then:
 
    sha256sum -c SHA256SUMS.txt
    cat v176_development.tar.xz.part* > v176_development.tar.xz
    sha256sum v176_development.tar.xz
    tar -xJf v176_development.tar.xz
    cd v176_development
    sha256sum -c MANIFEST.sha256
    sha256sum -c measured.sha256
    sha256sum -c frozen.sha256

Expected combined SHA-256: a286ae6d2eed01f71409ae1fb0efff958fa9bca76fc0ccecf12e62ee9dfd902e.
Internal manifest: 2,016 files (+ manifest); source/input frozen manifest 389; measured manifest 1,558. All checks were performed on reconstructed archive. Contains 232 CLI runs (paired 160, pilot 28, cold ladder 28, scale 12, scale-long 4), literal inputs, frozen control and candidate code, references, raw certificates and proof checkpoints, replay outputs, diagnostics, timing, stdout/stderr, preserved failure logs and generated runtime planner/structure caches. Prior V175 archive remains unchanged.
