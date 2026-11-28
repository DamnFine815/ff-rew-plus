#!/bin/sh
# Integration boundary example, not a replacement for an existing boot wrapper.
# Call only where the genuine original player would be exec'd, after any
# overlay predecessor has done its setup. Outer boot owner keeps its fail-safes.
# Proposed flag, NOT an interface already consumed by the frozen binary:
# FFREW_BOOT=on. An upstream disabled/fail-safe boot must leave it off.
PLAYER=/usr/local/bin/bdpprog.1
SOURCE=${FFREW_SOURCE:-/mnt/ubi_boot/ff_rew_plus/ff_rew_plus}
RUNTIME=/tmp/ff_rew_plus
cd / || exit 1
if [ "${FFREW_BOOT:-off}" = on ] && [ "$#" -eq 0 ] && [ -x "$SOURCE" ]; then
    # The final carrier has a fixed player path and no argument forwarding.
    # Install/verify the intended binary upstream; use a runtime copy so the
    # resident parent executable does not keep ubi_boot mounted at power-off.
    if cp "$SOURCE" "$RUNTIME.new.$$" && chmod 755 "$RUNTIME.new.$$" && mv -f "$RUNTIME.new.$$" "$RUNTIME"; then
        exec "$RUNTIME" run
    fi
    rm -f "$RUNTIME.new.$$"
fi
exec "$PLAYER" "$@"
