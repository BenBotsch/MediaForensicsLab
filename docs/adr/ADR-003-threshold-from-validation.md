# ADR-003 Threshold from validation data

Status: accepted

Date: 2026-12-31

## Context

A threshold chosen on the test set hides the false positive rate that users would see.

## Decision

The target false positive rate is fixed on validation data. The test report states the rate that was actually reached with its interval.

## Consequences

The reached rate may differ from the target. Rare false alarms need large independent negative sets.

## Origin

The decision was derived from the guide. The maintainer accepted it on 2026-12-31.
