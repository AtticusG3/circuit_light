# 0001: One snapshot builder in the coordinator

Parent: docs/specs/0001-power-restore-reassert.md

**What to build:** The coordinator builds its snapshot in exactly one place. Today
the same state-reading code exists twice (initial/poll refresh and the
state-changed handler), so any re-assert work would have to be correct in two
copies. After this ticket, both paths call a single builder and the full test suite
is green. This is a prefactor: no behavior change, demoable by "tests still pass
and the coordinator behaves identically".

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

## Acceptance criteria

- [ ] The coordinator reads underlying states in one shared builder used by both
      the refresh path and the state-changed path.
- [ ] No behavior change: existing coordinator and light tests pass unmodified.
- [ ] Snapshot contents and timing are identical (same data shape, same push on
      state change).
