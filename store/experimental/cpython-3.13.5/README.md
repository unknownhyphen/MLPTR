# CPython 3.13.5 — MLPTR Linux runtime

Actual stock Debian trixie x86-64 CPython 3.13.5-2+deb13u5 executable and
standard-library files with pinned Debian runtime dependencies. The executable
SHA-256 is identical to the original qualified Python test. The optional
private libffi 3.4.8 static-trampoline build is selected by the launcher only;
it does not replace the operating system library or permit W+X pages.
The bundle includes Debian copyright notices, exact archive provenance, and
the original libffi source plus its Achernar patch.

- Compressed package: 13,959,818 bytes, 688 runtime files (38,208,102 bytes).
- SHA-256: `cb2641612509cd7a5f736be39da704495295f36edcf1c3d7f891d7d90a7d6c10`
- This is an experimental offline Linux package, not a graphical APKG v1 Store
  row. NumPy, Pillow, Cython, Pyglet, Minecraft, pip and Tk are not included.
  General standard-library completeness/networking are not claimed.

## Reassemble the actual package

The 27 binary parts in `chunks/` are committed in this private repository,
not download placeholders. The Ed25519 release signature binds their ordered
hashes and the final compressed artifact, recipe and lockfile hashes.
The disposable development publisher key fingerprint (SHA-256 of DER) is
`7bdc48f2033ded55ebff502fafcebdfb3f8cdb1a0d1d49803d2e01ffeebb6ca1`. Independently pin it before using the detached signature.

```sh
python3 assemble.py cpython-3.13.5-mlptr.tar.zst --trusted-key-sha256 7bdc48f2033ded55ebff502fafcebdfb3f8cdb1a0d1d49803d2e01ffeebb6ca1
python3 package.py verify cpython-3.13.5-mlptr.tar.zst cb2641612509cd7a5f736be39da704495295f36edcf1c3d7f891d7d90a7d6c10
```

## Stage and use

Use the Achernar `solar/tanzanite-python` branch with `build/libachfs3.so` built.
Only a new disposable 128 MiB ACHFS003 image is accepted. No existing
installation or physical disk is written.

```sh
python3 package.py stage cpython-3.13.5-mlptr.tar.zst cb2641612509cd7a5f736be39da704495295f36edcf1c3d7f891d7d90a7d6c10 python.img --achernar /path/to/achernar
```

Boot the matching QEMU ISO with the new disk. In Terminal, use
`runlinuxlive /bin/dash /python-launch /path/to/script.py`.
The launcher with no script requests an interactive Python session. The
actual prompt appeared, but typed evaluation and EOF exit were not qualified
(the repeat test timed out). Prefer running script files for now. Scripts and documents can be saved under
`/home/user/Documents`.

Fresh package execution passed compression, math, 25 static ctypes callbacks
with RX code and no W+X, in-memory SQLite, SHA-256, OpenSSL import, Manaus time
zone data, JSON write and exact verification after remount. See
`acceptance-probe.py` and `acceptance.json`. Do not interpret the test as
public HTTPS, pip, physical hardware or automatic Store installation coverage.

## Rebuild

`package-lock.json` pins the exact original Debian archives by SHA-256 and
their HTTPS URLs. Build the separate libffi port with the Achernar build
script and the included pinned source. Run `python3 package.py build DEBS
LIBFFI_SO LIBFFI_SOURCE_TAR PATCH OUTPUT` on a Linux host; it rejects changed
inputs and records all runtime member hashes. The archive is deterministic
for the exact inputs and zstd version. The recipe does not execute Debian
package maintainer scripts or alter the host.

## Native Software Center APKG conversion

Achernar `solar/store-large` supports a bounded file-backed large APKG installer. The package-local launcher, source, musl notice and exact APKG release receipt are in this directory (`apkg-launcher`, `apkg-launcher.c`, `MUSL-COPYRIGHT`, `apkg-release.json`). Reassemble the original signed bundle above, then from the integrated Achernar source run:

```sh
python3 scripts/mlptr_python_apkg.py cpython-3.13.5-mlptr.tar.zst /path/to/apkg-launcher python.apkg /path/to/MUSL-COPYRIGHT
```

The resulting 40,222,358-byte APKG must hash to `bdc80a8a2e35d654fd7ecda3d6673e6072b20da472693cc749fd74fd08fa09a5`. It is the exact ISO-pinned Python release, including its own loader and libraries under `apps/python/3.13.5`. Stage `python.apkg` locally, choose Python in the Software Center, and install. No public or private GitHub network credential is embedded in the guest; the original compressed parts remain the single canonical payload, so the uncompressed APKG need not be duplicated in Git.
