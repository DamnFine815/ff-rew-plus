# Integration at the real-player launch boundary

FF/REW+ must complete its transaction before the original player or its dynamic loader executes its first user instruction. It is not a late patcher or a background playback worker.

## Execution and ownership

Use the native carrier at the actual original-player exec, or consume the [C word table](../include/ffrew_ru65_patch.h) in an existing native pre-execution owner. Preserve any outer boot owner's setup, predecessor chain, fail-safes, reboot policy and return-code classification. If an overlay performs monitor, configuration or networking setup, retain those steps and place the transaction at its eventual real-player call. Do not silently replace an alternative player path with the fixed original target.

`ff_rew_plus run` launches the original player and waits for its lifetime, returning the player's exit status. It does not attach to an existing player. Do not call it through a background extras loop or an output-capturing wrapper that blocks subsequent startup work. A normal exit is not proof that the patch was applied: use the ARMED transaction message or the read-only status after initialization. Guard rejection deliberately launches the ordinary player.

The frozen carrier targets `/usr/local/bin/bdpprog.1` without forwarding arguments; a different loader must explicitly implement its desired path, arguments, environment and process-selection interfaces.

## Transaction contract

1. Validate every original guard before the first write (445 aligned words).
2. Keep the original child stopped before execution; patch only the known changed words. Entries where original equals patched are read-only guards.
3. Use aligned writes with appropriate instruction-cache coherence, per-word readback and full final verification before execution.
4. On failure, roll back completely or replace the unstarted child with a clean original player. Never resume a partial or unknown state.
5. Preserve the original player's exit semantics. Do not claim the patch is loaded merely because a normal player started.

See [architecture](ARCHITECTURE.md), [patches](PATCHES.md) and [porting](PORTING.md) for exact target assumptions.

## Shutdown, options and migration

The native parent waits for the player's lifetime. To avoid retaining a persistent mount at shutdown, use a verified runtime copy in `/tmp` and `/` as cwd, or integrate into an owner that releases the mount. Do not retain an open log, script descriptor or cwd on the persistent mount. [Example launch function](../examples/integration/run-real-player.example.sh) illustrates this boundary, not an installer.

A host's enable/disable option must be decided before player launch, consistently across predecessors and fail-safe paths. There is no live undo; disable by rebooting without the early patch. Do not rewrite native rate records as an option switch.

Migrate older installations deliberately: remove only the obsolete FF/REW+ worker invocation and preserve unrelated autostart jobs. Do not start two patch owners. The repository does not provide an autostart.sh. Known companion address separation was checked for the reviewed layouts only; revalidate any other patch owner and every changed original guard for future builds.
