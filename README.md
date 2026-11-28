# FF/REW+

**Faster fast-forward and rewind for the OPPO UDP-203.**

FF/REW+ 2.0.0 replaces the player's five stock 2×/4×/8×/16×/32× trick-play stages with faster native speed presets. The original rate records are retained and the on-screen display continues to show stages 1–5.

| OSD stage | Fast-forward | Rewind |
|---:|---:|---:|
| 1 | 16× | 16× |
| 2 | 32× | 32× |
| 3 | 64× | 64× |
| 4 | 120× | 120× |
| 5 | 192× | 128× |

## Features

- Native speed presets rather than modified video-rate records.
- Five-stage OSD mapping across all four display routes.
- Pre-execution patching, so the new profiles are present from player initialization instead of being applied by a late background worker.
- Complete original-word guards, readback verification, rollback and clean fallback to the original player.
- Read-only runtime status; no modification of the original player file.

**Target:** original OPPO UDP-203 with the RU 65-0131 player layout and matching jailbreak copies (ARM32/Thumb-2, Linux 3.10.26). Other firmware layouts require independent validation. Listed speeds are nominal native rates, not measured throughput; media and decoder behavior may vary.

## Source and documentation

- [Architecture](docs/ARCHITECTURE.md) · [Patch specification](docs/PATCHES.md) · [Native speed inventory](docs/SPEEDS.md)
- [Build and verification](docs/BUILD.md) · [Validation](docs/VALIDATION.md)
- [Integration guide](docs/INTEGRATION.md) · [Porting](docs/PORTING.md) · [C word table](include/ffrew_ru65_patch.h)
- [Development history](docs/HISTORY.md) · [Research](docs/research/NATIVE_SPEED_ANALYSIS_20261102.md) · [Provenance](NOTICE.md)

Build and run the host checks with Python 3.10+ and a shared LLVM library with the ARM backend:

```sh
python3 tools/check.py
python3 tools/export_c.py
```

No complete firmware image is needed. The generated 2.0.0 executable is 16,996 bytes, SHA-256 `53a490cf365419d392ad7e077aad3e9ac6a31704b8697cc2058fef20a42e6667`.

This is a source and documentation repository; no prebuilt binaries or standalone installation releases are provided.
