# Ladybird 2026.53.1 — experimental Achernar Linux package

This is a reproducible **lab candidate**, not a production Software Center catalogue row or a claim of graphical compatibility. The official upstream Ubuntu 24.04 amd64 package is unmodified; its bundled binaries and resources are materialized as regular files inside the package. No maintainer hooks are executed and no browser sandbox is disabled.

- Upstream release: [official manifest](https://download.ladybird.org/releases.json), [original Debian-format artifact](https://apt.ladybird.org/pool/main/l/ladybird/ladybird_2026.53.1-1~ubuntu24.04_amd64.deb), [source](https://github.com/LadybirdBrowser/ladybird/tree/2026.53.1).
- Original .deb: 85,645,944 bytes, SHA-256 `bc8db16241855e0945b65c755195d4f3b93589d4dd840986a3f1b6c79a223402`.
- Exact upstream executable SHA-256: `6ef4492bf4795d288f73e1cbf74ab1536b209b848073c440ccd120fda0d9da0b`.
- Signed Debian trixie generation `bfacad4ca61899ce20d4a0d439f29339f66541561b67506364efb88e27dee870`; 117 candidate dependency archives downloaded and checked against authenticated records; 60 used by the package.
- APKG: 446,057,557 bytes, 695 members; SHA-256 `9750b7d45abd6b21008cc45c41c11d869ee38fd1f4421dfefe45665f674d2136`; manifest SHA-256 `9b9bd5db6f31371d23db1d433c106575ebbed21deab7f6c5e03c453fceb0dbce`.
- Entry `bin/ladybird`, registered command profile `linux-xach`. The native file broker must seal the installation before the generic Applications menu exposes it.
- The included upstream license resources and Debian copyright notices are preserved in the generated package. Fetch the original release bytes from upstream; this directory does not rehost binary archives.

## Reproduce in a fresh private lab

Use Achernar source at `solar/newyear-network` commit `ac4a1ed3d6154d672448ee412d3ce95049079726`, on a Linux amd64 host with the required compiler, Python and the project-pinned Debian archive keys.

```sh
python3 fetch-runtime.py /path/to/achernar /path/to/new/lab
python3 build-package.py /path/to/achernar /path/to/new/lab ladybird-launch.c
```

The fetcher refuses an unrecognized signed generation, changed hashes, or missing package identity rather than substituting unsigned packages. A matching authenticated cache must be supplied if the mirror has rotated. Compare the reviewed APKG digest before installation. Use a disposable native 2 GiB Home virtual disk and the verified Xach helper; no physical disk or personal installation was modified. Native installation seals the command receipt. Host-only staging does not seal it and was observed not to expose Ladybird in Applications.

Host APKG creation and exact installed receipt verification passed. On a disposable installed 2 GiB QEMU SSD the native installer reported `Package installed and verified` with its real progress UI after checking the archive, staging and verifying the files, and sealing the command receipt. Clean shutdown timed out, but cold remount verified every exact file and the real Applications menu displayed `ladybird` as a Linux application. Selecting it authenticated the sealed command and executed the actual package; the original program initially aborted on a Rust allocation failure. A narrow memory diagnostic identified a 75 GiB lazy reservation and a 4 KiB PROT_NONE interior guard returning ENOMEM despite ample free frames. The candidate Achernar fix on `solar/ladybird-vm` (8631fed) passed the complete anonymous-VM regression, including the new sparse guard case. The original browser progressed through its allocation and next faulted at POPCNT under the default virtual CPU. The `-cpu max` experiment cleared POPCNT; a scoped metadata adapter allowed original Qt plugin initialization and helper execution. The owner-only Unix stream pre-bind mode fix passed the pathname socket regression. Normal launch then failed with disk I/O error and writable MAP_SHARED file mapping; the upstream SQL-disabled diagnostic launch subsequently failed with clone ENOSYS. Graphical browser rendering is not qualified. Private test source checkpoint: `solar/ladybird-vm` at `265d5fcf308bd7704d084a4ea0d19c7616095eef`. The additional compatibility changes are not part of this APKG. Public catalogue signing and remote Software Center distribution remain pending. Do not interpret a successful host pack as a working browser.
