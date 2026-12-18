# Build and verify the example using an external dm-verity signer.
build key cert:
    #!/usr/bin/env bash
    set -euo pipefail
    key=$(realpath -e "{{key}}")
    cert=$(realpath -e "{{cert}}")
    version=$(python3 -c 'import json; print(json.load(open("plugins/example/sysext/mkosi.extra/usr/share/gardenwall/plugins/example/manifest.json"))["version"])')
    [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
    mkdir -p target/{images,release}
    for kind in sysext confext; do
        mkosi -C "plugins/example/$kind" --distribution=alma --release=10 \
            --output-directory="$PWD/target/images" --image-version="$version" \
            --verity-key="$key" --verity-certificate="$cert" \
            --cache-directory="$PWD/target/cache" --cache-only=always --force build
    done
    python3 verify.py "$cert"
    case "$(uname -m)" in
        x86_64) arch=x86-64 ;;
        aarch64) arch=arm64 ;;
        *) arch=$(LC_ALL=C systemd-analyze architectures | awk '$2 == "native" { print $1 }') ;;
    esac
    test -n "$arch"
    assets=()
    for name in gardenwall-plugin-example gardenwall-plugin-example-config; do
        asset="${name}_${version}_${arch}.raw.zst"
        zstd -qf "target/images/$name.raw" -o "target/release/$asset"
        assets+=("$asset")
    done
    cd target/release
    sha256sum --binary "${assets[@]}" > SHA256SUMS

# Sign the exact compressed release files consumed by systemd-sysupdate.
sign fingerprint:
    cd target/release && sha256sum --check SHA256SUMS && gpg --local-user "{{fingerprint}}" --detach-sign --output SHA256SUMS.gpg SHA256SUMS
