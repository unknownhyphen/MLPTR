# qBittorrent 5.1.0 — experimental MLPTR Linux runtime

Stock Debian trixie amd64 qBittorrent 5.1.0-2 with the exact Daybreak Xach
adapter and 720 runtime files (138,965,432 bytes), including the supported
POSIX storage mode. The original qualified stock executable is unchanged.
This is an opt-in large offline package, **not** an APKG v1 catalog row.

## Artifact and trust

`release.json` pins `qbittorrent-5.1.0-mlptr.tar.zst`, 64,286,194 bytes,
SHA-256 `402e6289ca4ebbd33791dac0207d596f46f56ec484ea7374d04919b5aa5f0061`.
The binary bundle is delivered separately to the project owner, not committed
as a large Git blob. It contains the exact runtime, source/provenance and
licenses, with test downloads/torrents removed. The build recipe reconstructs
it from the pinned original Daybreak fixture (zstd 1.5.x, GNU tar stream).

The disposable development publisher key fingerprint (SHA-256 of DER) is
`0ad90047cb8d53d43ba2f7c6b2fc5e9ba733cfcb9afc8a06e90ddab922117f13`.
Independently pin this fingerprint before trusting the detached signature.
Do not add it to the Store trust configuration or treat it as a production root.

```sh
xxd -r -p release-key.der.hex release-key.der
xxd -r -p release.sig.hex release.sig
sha256sum release-key.der
openssl pkeyutl -verify -rawin -pubin -keyform DER -inkey release-key.der -sigfile release.sig -in release.json
python3 package.py verify qbittorrent-5.1.0-mlptr.tar.zst 402e6289ca4ebbd33791dac0207d596f46f56ec484ea7374d04919b5aa5f0061
```

## Offline staging

With the exact Achernar Daybreak source and built `build/libachfs3.so`,
stage only a **new** disposable disk image; no existing installation or
physical disk is written.

```sh
python3 package.py stage qbittorrent-5.1.0-mlptr.tar.zst 402e6289ca4ebbd33791dac0207d596f46f56ec484ea7374d04919b5aa5f0061 qbit.img --achernar /path/to/achernar
```

The staging adapter checks every payload hash before writing and again on a
cold remount, excludes seed data, and supplies a clean profile with
`Session\\DiskIOType=Posix`. In the Daybreak guest use Terminal:
`runwindow /bin/xach-bounded :0 /bin/dash /qbit-launch`.

Prior stock qBittorrent transfer qualified 1 MiB over a private isolated
loopback network with normal piece checks; direct public torrents remain
unqualified. The graphical Store's 256 KiB APKG v1 importer cannot consume
this 64 MB Linux bundle. A versioned large-package installer and Linux
application launcher integration are separate tasks; no GUI Store support
is claimed.
