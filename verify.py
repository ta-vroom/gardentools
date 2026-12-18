"""Verify the sample images offline without loop devices or root privileges."""

import base64
import sys
import json
from pathlib import Path
import subprocess
import tempfile


def verify(image, work):
    table = json.loads(subprocess.check_output(["sfdisk", "-J", image]))["partitiontable"]
    sector = table["sectorsize"]
    data, tree, signature = (work / name for name in ("data", "tree", "signature"))
    with image.open("rb") as source:
        for part, path in zip(table["partitions"], (data, tree, signature), strict=True):
            source.seek(part["start"] * sector)
            path.write_bytes(source.read(part["size"] * sector))

    metadata = json.loads(signature.read_bytes().rstrip(b"\0"))
    digest = metadata["rootHash"]
    signature.write_bytes(base64.b64decode(metadata["signature"], validate=True))
    # Ignore certificates supplied by the image. Only the build signer is trusted.
    subprocess.run([
        "openssl", "cms", "-verify", "-binary", "-inform", "DER", "-nointern",
        "-certfile", sys.argv[1], "-noverify", "-content", "/dev/stdin",
        "-in", str(signature), "-out", "/dev/null",
    ], input=digest.encode(), check=True)
    command = ["veritysetup", "verify", data, tree, digest]
    subprocess.run(command, check=True)
    root = work / "root"
    subprocess.run(["fsck.erofs", f"--extract={root}", data], check=True)
    if image.stem.endswith("-config"):
        (root / "etc/motd.d/80-gardenwall-example").read_text()
    else:
        plugins = root / "usr/share/gardenwall/plugins"
        manifest = json.loads((plugins / "example/manifest.json").read_text())
        entry = plugins / Path(manifest["ui_entry"]).relative_to("/plugins")
        subprocess.run(["node", "--input-type=module", "--check"], input=entry.read_bytes(), check=True)
    with data.open("r+b") as payload:
        byte = payload.read(1)[0]
        payload.seek(0)
        payload.write(bytes([byte ^ 1]))
    if subprocess.run(command, capture_output=True).returncode == 0:
        raise RuntimeError(f"{image} passed verification after tampering")
    print(f"{image} verified and rejected corruption")


for suffix in ("", "-config"):
    with tempfile.TemporaryDirectory() as directory:
        verify(Path(f"target/images/gardenwall-plugin-example{suffix}.raw"), Path(directory))
