# Standalone reference only

This source-only example retains the known native carrier launch behavior for reproduction and host testing. No standalone installation release is distributed here.

Run `tools/build_example.py` on a current compatible overlay init file. It
produces two files: `ff_rew_plus/ff_rew_plus` and the adapted
`jb_overlay/etc/init.sh`. There is no autostart.sh in the example. Keep the
existing user file; remove an old line such as
`sh /mnt/ubi_boot/ff_rew_plus/ff_rew_plus.sh boot >/dev/null 2>&1 &` when migrating.

The launch function uses the native `run` command, preserves normal return
status, and falls back to original player execution if the executable is absent
or cannot be executed (126/127). It retains the original monitor/configuration
and other init logic. A different alternative-player launch branch is not
implicitly covered by this example.

Native status is called directly:
`/mnt/ubi_boot/ff_rew_plus/ff_rew_plus status`.
Disabling the standalone hook for the next boot can be done by removing execute
permission from the native file and rebooting; the init fallback then applies.
For integration use the host boot owner's option and fail-safe policy instead, and
reconcile the /tmp runtime-copy lifecycle described in docs/INTEGRATION.md.
