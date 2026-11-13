# Glossary

Single-context domain vocabulary for Circuit Light. Terms below are the ones the
planning docs (specs, ADRs, tickets) use; do not drift to synonyms.

- **Circuit Light**: the single virtual `light` entity the integration exposes for one
  config entry. It wraps a power entity and a set of bulbs. Never called "wrapper
  light" or "master light".
- **Power entity**: the relay/switch (or light) that gates circuit power. One per
  Circuit Light. Availability and on/off of the Circuit Light derive from it.
- **Bulbs**: the `light` entities controlled together by a Circuit Light. One or more.
- **Commanded state**: what the user last asked the Circuit Light to be (on or off),
  remembered across power cuts. Not the same as what the bulbs are currently showing.
- **Derived state**: the Circuit Light's `is_on` / `available`, computed from the
  power entity's live state. Never stored, always read.
- **Power cut**: the power entity going off or becoming unavailable while bulbs are
  on; bulb states may drop to `unavailable`.
- **Power restore**: the power entity returning to on after a power cut. Bulb
  entities come back with whatever state the hardware kept, which may disagree with
  the last commanded state.
- **Re-assert**: sending the last commanded state to the bulbs after a power restore
  so bulbs agree with the user's last command.
- **Hide children**: the option that marks the power entity and bulbs hidden in the
  entity registry so only the Circuit Light is user-visible.
- **Snapshot**: the frozen reading of power state + per-bulb state/attributes pushed
  into the coordinator on every underlying state change. Entities read only the
  snapshot.
- **Effect**: a built-in animation (e.g. Christmas Lights) that drives the bulbs in a
  loop until cancelled by turn-off, a new effect, or an adjustment.
