# Architecture and exact target contract

## Original player identity

The reverse-engineered input is 19,400,116 bytes, SHA-256
`14ddec6211280017bf611633706778760978a8a433f4bb1f388cc83c14654c18`.
Addresses in the patch, C header and documentation are **virtual addresses**,
not file offsets. All target instructions and data are little-endian.

The runtime launcher matches 445 original words, including the ELF header,
the changed instruction regions and protected native-rate records. It does
not calculate a full-file SHA-256 on the device. The full source hash is an
offline provenance and porting pin.

## Initialization instead of a late table transaction

The old shell implementation wrote GOLD profile tables, GUI aliases, native
dispatch code and final profile tables in sequence. Its per-write STOP guard
could suspend completion if playback started midway. A final ACTIVE status
did not prove the first disc saw the final profile. Starting that same worker
earlier did not remove the race.

FF/REW+ changes the functions that create/copy the fast profiles before any user
instruction of the newly exec'd player or its dynamic loader runs. It never
needs to find initialized heap pointers or capture the current GUI language.

## Native carrier transaction

`src/launcher.S` is a freestanding ARM executable. The run path forks. The child
uses PTRACE_TRACEME and execs `/usr/local/bin/bdpprog.1`. The parent waits for
the exec SIGTRAP, enables PTRACE_O_EXITKILL, and checks the complete source set.

The parent rechecks each changed word before POKETEXT, reads it back, and then
verifies the entire final set before detaching. This is a serial transaction
hidden before first execution, not one atomic hardware write. Standard
signals are masked in the short parent transaction and the old mask is restored.

Guard rejection detaches without writes. A failed write rolls the words back
before detach. An unknown or unrecoverable partial state kills the unstarted
child and execs a clean original player. EXITKILL covers unexpected tracer
termination after that option was successfully installed. Normal execution
then waits for the player and propagates its exit status.

No new memory allocation/code cave is injected into the player. Runtime writes
use private process memory; the original player file is not modified. The code
does not stop a running playback process, patch a kernel module, synthesize
remote keys or install a polling worker.

## Shared creator and bounded copy helper

| Address | Function in FF/REW+ |
|---|---|
| `0x0014E990` | Original FF creator entry; now branches to the shared creator |
| `0x0014E994` | `copy_five`, inside the vacated FF creator body |
| `0x0014E9BE` | Shared five-entry creator, formerly the equivalent REW creator |
| `0x0014EB0C` | Original default-profile initializer |
| `0x0014F154` | Original configuration copier; twelve fast-copy calls redirected |
| `0x00780D78` | Original malloc target |
| `0x0077B9D8` | Original memcpy target for the fallback path |

The two original creators are equivalent except for their relative malloc
calls. Sharing one frees sufficient existing instruction space for the helper.
The shared creator retains count 5, allocation size 20, success 0, allocation
failure -3 and its original preserved registers. It initializes
`[7,8,11,15,16]`. The failure path uses `subs r0,#3` on malloc's zero result.

`copy_five` replaces a 20-byte fast-profile copy with those same five words.
Other lengths tail-call original memcpy and retain its return convention.
Only twelve fast FF/REW call sites are redirected; slow/scan/other memcpy sites
remain original. The helper is not a global memcpy replacement.

## Live profile layout

`PROFILE_BASE = 0x01284280` (decimal 19415680), six descriptors, stride 32.
For descriptor i, FF pointer is +12, count byte +16, REW pointer +20, count byte
+24. Each configured fast profile contains five little-endian uint32 codes.
Do not confuse this base with `0x01284180`, an erroneous transcription in an
early analysis note. The implementation uses the correct decimal/hex address.

## OSD routing

Four Thumb paths are changed: FF_TEXT, REW_TEXT, FF_GUI and REW_GUI. The
dispatch structure originates in P89, but FF/REW+ addresses the original ordinal
slots directly instead of permuting runtime GUI pointers. The text table base
is `0x01A55CD4`; groups A/B use IDs 1018–1022 / 1024–1028, twelve languages.
The supplied bounded interpreter checks all 240 route/language/stage cases.
The code uses the player's own language loads; no language snapshot is retained.

The discarded 2×/4× display arms are repurposed. The supported OSD contract is
the selected five-code profile. Custom profiles of another size are preserved
by memcpy fallback but do not gain an independently verified OSD contract.

## Status and command boundary

`ff_rew_plus run` starts the player; no argument also selects run. The exact
native carrier always starts the fixed original path with no player arguments.
It is not a general executable wrapper. `ff_rew_plus status` performs a
read-only /proc scan and compares code plus twelve arrays and a stable header.

| State | Meaning |
|---|---|
| ARMED | Full static transaction verified before detach; initialization follows |
| ACTIVE | Status verified final static records and all twelve live arrays |
| INITIALIZING | Static patch matches, live profiles not yet completely matched |
| INACTIVE | Static final set does not match; not proof of pristine stock |
| NOT_READY | Unique supported executable/readable memory not established |
| SKIPPED | Early guard rejected; no writes in that rejected transaction |

The legacy shell `apply`/`boot` API is not the current command interface.
