# ADR-002 Isolated decoder from the start

Status: accepted

Date: 2026-12-31

## Context

Media files are untrusted input, and decoders are a common target of malformed files.

## Decision

Decoding runs in a separate worker without network rights and with limits for CPU, memory, runtime, pixels and frames.

## Consequences

The first epic is larger than in the other labs. A damaged file ends in a controlled error.

## Origin

The decision was derived from the guide. The maintainer accepted it on 2026-12-31.
