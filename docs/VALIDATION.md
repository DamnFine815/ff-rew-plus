# Evidence and reproducibility

The 2.0.0 source snapshot was verified on 2026-11-28. The same 16,996-byte payload was freshly rebuilt using libLLVM 19, matching
SHA-256 `53a490cf365419d392ad7e077aad3e9ac6a31704b8697cc2058fef20a42e6667`.
This is a packaging/build portability change, not a new runtime patch version.

The host suite runs the real assembled ARM/Thumb bytes with Linux system calls
and malloc/memcpy modeled at explicit boundaries. It checks:

1. complete commit before detach;
2. rejection of every one of 445 wrong original words without writes;
3. rollback for failure at every changed-word write position;
4. corrupt readback never exposing a partial patch;
5. clean restart after rollback failure;
6. denied options and fork/child fallback;
7. read-only status for original, initializing, wrong-profile and active states;
8. four display routes × twelve languages × five stages (240 cases);
9. both creator entries, allocation success/failure, preserved registers and
   copy-helper length fallbacks with neighboring-byte preservation;
10. original rate records and absence of runtime GUI-data writes;
11. separation from reviewed companion-patch addresses;
12. narrow/idempotent example launch migration, exit propagation, malformed
    input rejection and an example ZIP with no autostart file.

The optional original-player audit adds full-file provenance, source-word and
ELF relocation checks using a locally supplied original. The private historical
archive preserves the earlier original-image audits, P89 capture, shell-loader
checks and speed-inventory report rather than presenting them as new device runs.

The bounded interpreter is not the OPPO CPU, its Linux kernel, decoder or cache.
Owner final acceptance, device captures, static source checks and host execution
are recorded separately so a future maintainer can identify the basis of a claim.
