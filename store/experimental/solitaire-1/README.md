# Solitaire 1 · experimental native Achernar package

This is an ABI2 x86-64 build of the genuine Homestead Solitaire application.
The guest's native GNU Make 4.4.1 and TinyCC 0.9.27 compiled the game and
raster sources and linked them to the separately built native GUI base.
Exact source revision, versions and SHA-256 digests are in `release.json`.
There are no game assets from another title.

This is a private, opt-in local APKG, not a row in the immutable Store v1
catalog. Confirm the lab key fingerprint independently before trusting
`release.json`. Verify the key pin and signature with OpenSSL, verify the
archive against the authenticated SHA-256, and stage the archive on the
Achernar disk. The lab key is not a production root.

In Achernar Terminal, run `pkg pin <verified sha256>`, then
`pkg install /cards.apkg` (or the actual staged path), then
`pkg run solitaire 1`. Press **D** to draw; **N** starts a fresh deal.
The archive is no longer needed once the installed version is verified.
