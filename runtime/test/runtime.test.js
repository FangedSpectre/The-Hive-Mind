import test from "node:test";
import assert from "node:assert/strict";
import { defineWorker, defineTask, authorizeTask } from "../src/contracts.js";
import { createEventBus } from "../src/event-bus.js";

test("worker contract normalizes and freezes capability lists", () => {
  const worker = defineWorker({
    id: "oracle",
    role: "Research",
    description: "Collects and summarizes evidence.",
    status: "approved",
    capabilities: ["search", "search"]
  });
  assert.deepEqual(worker.capabilities, ["search"]);
  assert.equal(Object.isFrozen(worker), true);
  assert.equal(Object.isFrozen(worker.capabilities), true);
});

test("proposed workers cannot execute tasks", () => {
  const worker = defineWorker({
    id: "forge",
    role: "Builder",
    description: "Prepares code changes.",
    capabilities: ["write-proposal"]
  });
  const task = defineTask({
    id: "task-build",
    assignedTo: "forge",
    objective: "Prepare a patch.",
    requestedCapabilities: ["write-proposal"]
  });
  assert.equal(authorizeTask(worker, task), false);
});

test("approved worker is limited to explicitly declared capabilities", () => {
  const worker = defineWorker({
    id: "warden",
    role: "Verifier",
    description: "Checks proposed changes.",
    status: "approved",
    capabilities: ["read-diff"]
  });
  assert.equal(authorizeTask(worker, defineTask({
    id: "task-check",
    assignedTo: "warden",
    objective: "Review a patch.",
    requestedCapabilities: ["read-diff"]
  })), true);
  assert.equal(authorizeTask(worker, defineTask({
    id: "task-deploy",
    assignedTo: "warden",
    objective: "Deploy to production.",
    requestedCapabilities: ["deploy"]
  })), false);
});

test("contracts reject malformed identities and unbounded input", () => {
  assert.throws(() => defineWorker({
    id: "Not Valid",
    role: "Worker",
    description: "Invalid identity"
  }), /lowercase slug/);
});

test("event bus delivers immutable events and supports unsubscribe", () => {
  const bus = createEventBus();
  const received = [];
  const unsubscribe = bus.subscribe("task.created", (event) => received.push(event));
  bus.publish("task.created", { taskId: "task-one" });
  unsubscribe();
  bus.publish("task.created", { taskId: "task-two" });

  assert.equal(received.length, 1);
  assert.equal(received[0].payload.taskId, "task-one");
  assert.equal(Object.isFrozen(received[0]), true);
  assert.equal(Object.isFrozen(received[0].payload), true);
});

test("event bus bounds history and isolates handler failures", () => {
  const bus = createEventBus({ maxHistory: 1 });
  bus.subscribe("worker.paused", () => { throw new Error("listener failure"); });
  const first = bus.publish("worker.paused", { workerId: "oracle" });
  bus.publish("worker.paused", { workerId: "forge" });

  assert.equal(first.errors.length, 1);
  assert.equal(bus.getHistory().length, 1);
  assert.equal(bus.getHistory()[0].payload.workerId, "forge");
});
