# UC-GIF-ANIMATION · Export a timed animation

[Project scenarios](../README.md) · [bmforge-gif-animation](../../../.agents/skills/bmforge-gif-animation/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Confirm the project goal and record the decision before treating it as approved.

## Use case

A caller supplies ordered frames and receives a playable GIF. An incompatible frame size produces an explicit failure.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

The caller supplies images and timing. The encoder preserves frame order and accumulated playback duration.

## Design

Use the project GIFAnimation interface to snapshot frames and encode to bytes or a file. Keep image acquisition and publication outside the encoder.

**Pinned references only** — [`GIFAnimation.py`](../../../.agents/skills/bmforge-gif-animation/assets/GIFAnimation.py)

## Acceptance

Decode a small export and check frame order, durations and looping. Repeat with inconsistent frame dimensions.

**Evidence** — Not run. Link tests and record the revision and observed results.

## Artifacts

Link the frame producer, encoder, export call and round-trip checks.
