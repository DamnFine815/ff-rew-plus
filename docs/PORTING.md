# Modifying or porting the component

`src/patches.py` is the readable patch derivation. It assembles the shared
creator/copy helper, encodes the twelve Thumb calls, adjusts the P89 dispatch
templates for direct ordinal slots, and merges changes into aligned words.
`data/p89_reference.json` holds the prior native/display contract;
`data/original_excerpt.json` provides the selected source bytes. The native
process/transaction implementation is `src/launcher.S`.

The C header is an export, not the primary source. Regenerate it after a change.
Rows with `original == patched` are read-only guards; do not write them simply
because they appear in the same table. Do not skip the original-rate guards.

## Changing the five stages

The current codes are immediate constants in both the `copy_five` and creator
assembly in `src/patches.py`, and in `final_five` in the native status path.
They also determine which native dispatcher branches and OSD slots are used.
Change these together; updating just one vector creates an inconsistent patch.
Keep count 5 and 20-byte allocation/copy length unless every producer, consumer,
loop, status check and display contract is deliberately redesigned.

Selecting another existing native code is distinct from retuning a video-rate
record. The latter was an abandoned experiment and is outside this design.
Code 16's FF192/REW128 asymmetry is native, not a bug to normalize to 128/128.

## Another regional/player layout

Provide a legitimate local original image and identify its ELF mappings, fast
profile producers/copy sites and all four display routes. Revalidate creator
equivalence, error return, allocation size, saved registers, Thumb state and
branch ranges. Check incoming branches/literal references before reusing the
vacated creator body. Check dynamic relocations against every changed span.

The runtime VA of a patch is not a file offset; the original file's PT_LOAD
segments define that conversion. A same-size image or similar function name
does not establish a matching layout. The current source SHA/word guards must
not be relabeled as support for EU/AU/CN/CXUHD without that work.

`tools/extract_excerpt.py` extracts explicitly reviewed VA ranges from a local
ARM ELF into the fixture schema. `data/excerpt_ranges.json` records the current
ranges. Update source identity, patch sites and reference assumptions together;
extracting bytes alone does not complete a port.

## Carrier integration changes

The existing fixed player path, no-argument argv and /proc root are explicit
interfaces. A reusable native owner can change those while preserving the
pre-exec stop, full transaction, cache coherence, clean fallback and true player
return status. A normal late RAM writer is not behaviorally equivalent.

Keep integrated enable/disable policy in one boot owner. The reference binary
has no live-restore command and reads no external options file. Use a
runtime-copy/shutdown pattern rather than retaining the persistent mount in a
new waiting helper. See INTEGRATION.md for both overlay and non-overlay cases.
