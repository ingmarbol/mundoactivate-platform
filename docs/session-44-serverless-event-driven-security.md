# Session 44 - Serverless y Event-Driven Security en AWS y Azure

## Objective

Validate a secure event-driven baseline for EventBridge/Lambda and Event
Grid/Azure Functions with secretless identity, idempotency, retries, DLQ,
approval-gated replay, observability and cost guardrails.

## Test

```bash
python3 serverless/validate_event_baseline.py \
  serverless/component-catalog.yaml \
  serverless/event-policy.yaml \
  serverless/test-events.jsonl
```

Expected result: `RESULT: SERVERLESS EVENT-DRIVEN BASELINE VALID`.

## Negative test

On a temporary policy copy set `event_ttl_minutes` to `2880`. Validation must
fail because the event lifetime exceeds the 24-hour policy.

## Evidence

- Positive and negative validator output.
- Event contract and architecture flow.
- IAM role / Managed Identity evidence without sensitive identifiers.
- One processed event, duplicate suppression and poison-event DLQ evidence.
- Trace correlation, retry/DLQ alarms and replay approval record.
- Concurrency and cost-budget configuration.

## Security and cost

Events use synthetic identifiers and contain no credentials. Estimate requests,
execution duration, memory, provisioned concurrency, event delivery, logs,
traces, storage and replay before production deployment.

## Cleanup

Delete only temporary negative-test copies and synthetic events. Preserve event
contracts, validation results, replay decisions and audit evidence. Remove
ephemeral topics, queues and functions to stop charges after the laboratory.
