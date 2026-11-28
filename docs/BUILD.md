# Building and reproducing 2.0.0

## Requirements

Use Python 3.10 or newer and a shared LLVM library containing the ARM backend.
Linux with libLLVM 19 has freshly reproduced the frozen executable; the
original build used LLVM 20. Bash is used by the host test of the example
overlay launch function. The remaining tests use Python's standard library.

`src/assembler.py` searches libLLVM 22 down to 17. A library being found is
not a promise that every version is compatible: the frozen output hash is
checked after building. Set `FFREW_LLVM_LIB` to a particular shared library
when discovery is unsuitable. On macOS this can be the Homebrew LLVM dylib;
on Windows use an appropriate Linux/WSL build environment. No LLVM binaries
are included in this source package.

## Commands

From the source directory:

```sh
python3 tools/build.py
python3 tools/check.py
python3 tools/export_c.py
```

`build.py` creates `build/ff_rew_plus`, `build/launcher.generated.S` and
`build/contract.json`. The contract records every byte patch, all 445 aligned
word guards, helper call sites and linked native symbols. `export_c.py` turns
that contract into `include/ffrew_ru65_patch.h` for another native loader.

The normal build refuses an output different from the frozen 2.0.0 SHA-256.
For an intentional source modification, use `--allow-modified`, inspect the
new contract and adapt the checks and display mapping together. The option
does not turn a changed executable into the frozen final version.

The input `data/original_excerpt.json` contains only selected original bytes,
their chunk hashes and the identity of the original ELF. It is not a substitute
for a complete firmware file during a regional port or new reverse engineering.

## Optional original-player audit

```sh
python3 tools/audit_player.py /path/to/bdpprog.1
```

This reads a local file, checks its full source SHA-256, resolves virtual
addresses through PT_LOAD, verifies the original words and checks relocation
separation. It never connects to a player or writes the input.

## Optional standalone reference

```sh
python3 tools/build_example.py --init /path/to/current/overlay/init.sh --out build/standalone-reference.zip
```

The caller supplies a compatible current overlay init file. Unknown launch
functions are rejected. The example ZIP contains exactly the native executable
and the adapted `jb_overlay/etc/init.sh`. It contains no `autostart.sh`.
This host packaging tool is retained for reproducibility and testing; no installable ZIP is distributed here.
