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
it to the protected `master` branch and store signing secrets only there.
Require approval if you want a manual signing gate. Repository rules must allow
the publish job to create `v*` tags and releases.

| Setting | Value |
| --- | --- |
| Secret `GARDENTOOLS_VERITY_KEY` | Unencrypted PEM plugin signing key |
| Secret `GARDENTOOLS_VERITY_CERT` | Matching PEM X.509 certificate |
| Secret `GARDENTOOLS_GPG_PRIVATE_KEY` | ASCII-armored release signing key |
| Secret `GARDENTOOLS_GPG_PASSPHRASE` | Passphrase for the GPG key |
| Variable `GARDENTOOLS_GPG_FINGERPRINT` | Full release key fingerprint |

Each push to `master` checks the example manifest version. If the matching tag
already exists, the run skips the build and release. Otherwise, after both
images pass verification and the checksums are signed, the publish job creates
the tag at the exact commit that was built and publishes all four assets as
the latest release. Only this job requests repository write access.

For example, merging version `1.0.1` creates `v1.0.1`. Do not pre-create the tag.
The first push with this workflow also releases the current version if untagged.
Use increasing versions and extend the release asset list before adding more
plugins or architectures to the shared latest download endpoint.
