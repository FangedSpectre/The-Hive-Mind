# Queen's Hive Runtime Foundation

This directory is the first executable foundation for the Hive architecture.

## Modules

- `src/contracts.js` — validates worker identities, capabilities, and task envelopes.
- `src/event-bus.js` — bounded, in-process event delivery with immutable event records.
- `test/runtime.test.js` — dependency-free Node.js tests.

## Run tests

Use Node.js 20 or newer:

```sh
node --test runtime/test
```

## Safety boundary

This is a local runtime foundation, not an autonomous agent platform. It does not execute tools,
spawn workers, access credentials, persist memory, or deploy software. Capability declarations
are descriptive allow-lists; a future executor must enforce them independently at every action
boundary. Event delivery is in-process and non-durable. Production use requires persistence,
authentication, authorization, observability, threat modeling, and operator controls.
