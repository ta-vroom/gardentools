# GardenTools

The Gardenwall example plugin ships as two independently installable signed images.
The sysext provides the Example Plugin tab. The optional confext adds a login
notice under `/etc/motd.d`.

## Build and verify

Use a Linux build host with just, mkosi 27, systemd-analyze with the architectures
command, EROFS tools, sfdisk, OpenSSL, veritysetup, Python 3.10+, Node.js and zstd.
Supply an external private key and a certificate trusted by the appliance for
dm-verity. Keep private keys outside this checkout.

```sh
just build ../gardenwall/image/mkosi.key ../gardenwall/image/mkosi.crt
```

The build checks both CMS signatures, verifies the payloads, extracts the
filesystems and tests corruption detection. Raw images are in `target/images/`.
Both release filenames use the version in the [plugin manifest](plugins/example/sysext/mkosi.extra/usr/share/gardenwall/plugins/example/manifest.json).
Bump it before publishing changed contents.

## Publish

Run `just sign GPG_KEY_FINGERPRINT` with a release key trusted by Gardenwall's
sysupdate keyring. Verify with `gpg --verify target/release/SHA256SUMS.gpg target/release/SHA256SUMS`.
Upload the two compressed assets listed in `SHA256SUMS`, the checksum file and
its detached signature to the same latest GitHub release of ta-vroom/gardentools.
For multiple architectures, combine all checksum entries before signing once.
GitHub's release URL must serve all four files without authentication.

The plugin originated in Gardenwall and is licensed under GPL-3.0-or-later.

## GitHub Actions

Run **Build and release example plugin** manually from Actions to test the
x86-64 build with a disposable verity signer. Download the example-x86-64
artifact to inspect the images. Manual runs never publish or sign SHA256SUMS.

For releases, create a protected GitHub environment named `production`. Restrict
it to reviewed release tags, require approval and protect tag creation with a
repository ruleset. Put signing secrets only in that environment.

| Setting | Value |
| --- | --- |
| Secret `GARDENTOOLS_VERITY_KEY` | Unencrypted PEM plugin signing key |
| Secret `GARDENTOOLS_VERITY_CERT` | Matching PEM X.509 certificate |
| Secret `GARDENTOOLS_GPG_PRIVATE_KEY` | ASCII-armored release signing key |
| Secret `GARDENTOOLS_GPG_PASSPHRASE` | Passphrase for the GPG key |
| Variable `GARDENTOOLS_GPG_FINGERPRINT` | Full release key fingerprint |

After merging the plugin and workflow, push a tag matching the manifest version
(e.g. `v1.0.0`). The workflow builds both images with mkosi, verifies them,
signs and checks SHA256SUMS, then publishes all four files as the latest GitHub
release. Only the publish job requests repository write access. Publish newer
versions in order. A tag replaces the latest download set for the whole repo,
so extend the asset list before adding more plugins or architectures.
