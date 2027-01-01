# MLPTR

Achernar's application package repository. This is a public distribution catalog for the Achernar project, containing only the package collection. Each component retains its own license and notices.

## Available packages

- `store/v1/`: signed native WC 1, WC 2, and Quick Start guide; versions coexist.
- [Solitaire](store/experimental/solitaire-1/README.md): opt-in native APKG.
- [CPython 3.13.5](store/experimental/cpython-3.13.5/README.md): verified offline Linux runtime in 27 binary parts, with a reproducible 40,222,358-byte APKG conversion for Achernar's large-package Software Center.
- [qBittorrent 5.1.0](store/experimental/qbittorrent-5.1.0/README.md): experimental package recipe and authenticated manifest; the separate large runtime binary is not present here.

- [Ladybird 2026.53.1](store/experimental/ladybird-2026.53.1/README.md): experimental, reproducible upstream APKG recipe; native install and cold Applications launch verified; GUI compatibility and binary publication pending.

## Trust and installation

The Ed25519 release signatures bind package hashes, sizes, and dependency records. These are public development release keys, not implicit production trust roots. Independently pin the expected key before using the signed material. For the native v1 release the public-key DER SHA-256 is `b18e3aac2cab4e825bb0f00a6b9d7faea670a9b8e140bbe6822aa7225daf5c62`.

Use Achernar's `scripts/mlptr_store.py verify` with the explicitly trusted key and hash. Large APKG installation is currently verified using a local archive; publication alone does not enable automatic network installation. See individual package documentation for reproduction, qualified workflows, and limitations.

This repository has a deliberately clean public history, separate from private project material.
