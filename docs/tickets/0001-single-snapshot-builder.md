# 0001: One snapshot builder in the coordinator

Parent: docs/specs/0001-power-restore-reassert.md

[Docs home](../README.md) › Plans

> **Type:** Plan (ticket) · **Audience:** implementers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

**What to build:** The coordinator builds its snapshot in exactly one place. Today
the same state-reading code exists twice (initial/poll refresh and the
state-changed handler), so any re-assert work would have to be correct in two
copies. After this ticket, both paths call a single builder and the full test suite
is green. This is a prefactor: no behaviour change, demoable by "tests still pass
and the coordinator behaves identically".

**Blocked by:** None (can start immediately).

**Status:** done (2026-12-16, refactor on branch refactor/option-16-simplify)

## Acceptance criteria

- [x] The coordinator reads underlying states in one shared builder used by both
      the refresh path and the state-changed path.
- [x] No behaviour change: existing coordinator and light tests pass unmodified.
- [x] Snapshot contents and timing are identical (same data shape, same push on
      state change).

## See also

- [Spec 0001](../specs/0001-power-restore-reassert.md): the spec this ticket prepares for.
- [Ticket 0002](0002-reassert-after-power-restore.md): the re-assert slice unblocked by this one.
- [Architecture](../architecture.md): today's snapshot flow.

## Linked from

<!-- backlinks:start -->
- [0002: Re-assert the last command after a power restore](0002-reassert-after-power-restore.md)
- [Circuit Light docs](../README.md)
<!-- backlinks:end -->
