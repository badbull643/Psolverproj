"""Recover original checkpoint ZIPs from the preserved chain. No package installs."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
def check(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("SHA-256 mismatch. Use a clean copy of the save point.")

def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("versions", nargs="*", help="For example V32 V51_Proof or all. No argument verifies the save point.")
    targets = set(arg.parse_args().versions)
    for row in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = row.split("  ",1)
        check((root / name).read_bytes(),digest)
    print("All save point file hashes match.")
    if not targets:
        return
    audit = json.loads((root / "CHAIN.json").read_text(encoding="utf-8"))
    keys = {r["id"] for r in audit["links"]} | {"master"}
    if targets == {"all"}:
        targets = keys.copy()
    if not targets <= keys:
        arg.error("Choose all or IDs from INDEX.md. Unknown IDs " + repr(targets-keys))
    folder = root / "Recovered"
    folder.mkdir(exist_ok=True)
    def write(name, data, digest):
        check(data, digest)
        if Path(name).name != name:
            raise ValueError("Unsafe file name")
        out = folder / name
        if out.exists():
            check(out.read_bytes(), digest)
        else:
            with out.open("xb") as f:
                f.write(data)
        print("Verified", name)
    data = (root / "Archive" / audit["links"][0]["archive"]).read_bytes()
    for row in audit["links"]:
        check(data, row["sha256"])
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if row["id"] in targets:
                write(row["checkpoint"],archive.read(row["checkpoint"]),row["checkpoint_sha256"])
                targets.remove(row["id"])
            if not targets:
                return
            data = archive.read(row["predecessor"])
    if targets == {"master"}:
        write("original_master.zip",data,audit["original_master_sha256"])
    else:
        raise ValueError("Unexpected end of chain")

if __name__ == "__main__":
    main()
