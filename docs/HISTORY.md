# Development history and conclusions to preserve

The V-series, P-series and packaged semantic versions are separate namespaces.
For example, historical **V083** is not the later **P83** fault-capture round.
Old research work orders and NO-GO statements describe their historical state;
they are not instructions to restart that work after the final native implementation.

## Early development through V135 / P0–P73

The original goal was five faster stages, initially 8/16/32/64/128×, with
reliable PLAY/STOP and normal remote control. Stock profile codes were
3/5/6/7/8. Early implementations investigated PBMG/UOP routing, duplicated
converters/LUTs, native HBI mapping, GUI numbering and decoder completion.

V043 was a working lower-speed reference. V059 R2 became the GOLD baseline for
8/16/32× with OSD 1/2/3. Native code 11 / HBI13 provided a real 64× path, but
V004/V083 high-speed experiments had remote-control failures. The player and
SSH could stay alive; that alone did not prove correct playback-thread health.
The precise historical V083 fault chain was not captured and remains distinct
from later reproduced display/boot-loader problems.

V117–V122/P-series research separated the media-manager and BDMV navigation
queues, callbacks, decoder waits and completion events. Event 0x400 was not a
generation-qualified decoder completion. A supposed loop at 0x003B3D44 was
refuted. Original kernel slices and historical logs supported useful exclusions,
but not an invented complete V083 deadlock diagnosis.

P24–P51 expanded offline source/queue/wait analysis. P52–P73 investigated STOP
queue/VDP callbacks, state sensors, original reference bytes and generation
ownership. P62/P63 recovered and checked V083 raw logs and its original script.
P59 corrected table byte accounting: 48 changed bytes stock→GOLD, 12 stock→V004,
24 GOLD→V083, while each operation addresses twelve complete 20-byte arrays.
P71/P72 seek-loop alternatives were rejected as unproven substitutes. P73
was recovered as a completed package even though its chat conclusion was absent.

This is a consolidated technical history, not a complete archive of the earlier experiments.

## P74–P89: native speed and display closure

P74 studied alternative input routes and convergence of UI/IOM control.
P75 compared differential rate/index behavior. P76/P77 established target and
file identity. P78/P79 built lower-speed reference and wait/caller captures;
P80–P83 examined waits, playback-thread state and fault snapshots. These
rounds explain why an alive process and a speed shadow were insufficient proof.

P84 supplied the display correction used to make native FF64 usable. P85's
attempt to numerically retune rate records was abandoned. P86 combined GOLD
8/16/32 with native 64; P87 explored native 100; P88 established native 120.
P89 selected 16/32/64/120/192 FF and 16/32/64/120/128 REW, with five ordinal
OSD stages. Its native requests, both directions, PLAY/STOP and restore were
checked in the supplied capture package. Its source rate records stayed original.

The P89 device proof archive SHA-256 is
`dbaffa12d2d18f2a998d29bcaaa4bc179aabf0b713bede88c9b42f5a3e27a873`.
It is evidence of functional native selection/control, not precision throughput.

The independent November 2 inventory closed the whole known native video-table
family. Its lack of later P89 input explains its then-unverified-highest-stage
wording; it does not supersede the later P89 capture or final profile decision.

## Standalone shell versions

| Version | Material change / outcome |
|---|---|
| 1.0.0 | Initial single-file loader; missing standalone tools and unsafe direct stock→native ordering surfaced |
| 1.0.1 | Existing BusyBox applet fallback |
| 1.0.2 | Better real-player discovery; direct ordering still caused bad display/control behavior |
| 1.1.0 | Exact P89 GOLD→native sequence, 52 fields, guarded STOP writes |
| 1.1.1 | Resume only a verified final-prefix/GOLD-suffix table state; owner confirmed normal operation |
| 1.1.2 | Validate maps tokens before arithmetic; fix the observed fatal `0xp` conversion |
| 1.1.3 | Bulk maps/index/cache work reduced repeated shell scans; broadened idle readiness |
| 1.1.4 | Initialization defer/retry, short initial wait, P89 STOP predicate rather than one futex name |

One direct-ordering defect was reproduced: old code 5 could enter the middle
of a new ADD.W instruction, while old code 3 displayed stage 2. That is a
specific later loader bug; it is not retrospective proof of V083's old failure.

1.1.4 became ACTIVE and functioned, but the owner reported 1–2 minutes of
delay and a mixed first-disc experience. STOP/restart let the transaction
complete. The worker already started at the top of the supplied autostart
before WiFi and background NFS; those jobs did not explain the ordering flaw.

## Final native implementation

The final native implementation replaces the late heap/GUI transaction with pre-exec code changes. It
patches the default creators, twelve fast-copy calls, and direct ordinal
display routing. No GOLD intermediate profile or runtime GUI alias transaction
is required. The core carrier is a single freestanding native ARM executable.

The native implementation was finalized on 2026-11-28. This repository preserves the implementation and technical documentation. Keep existing autostart jobs and remove only obsolete FF/REW+ invocation lines when migrating.
