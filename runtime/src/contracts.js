const ID_PATTERN = /^[a-z][a-z0-9-]{1,47}$/;
const ALLOWED_WORKER_STATUSES = new Set(["proposed", "approved", "paused", "revoked"]);
const MAX_CAPABILITIES = 24;
const MAX_DESCRIPTION_LENGTH = 500;

function requireString(value, field, max = 120) {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > max) {
    throw new TypeError(`${field} must be a non-empty string of at most ${max} characters`);
  }
  return value.trim();
}

export function defineWorker(input) {
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    throw new TypeError("worker must be an object");
  }

  const id = requireString(input.id, "worker.id", 48);
  if (!ID_PATTERN.test(id)) throw new TypeError("worker.id must be a lowercase slug");

  const role = requireString(input.role, "worker.role", 80);
  const description = requireString(input.description, "worker.description", MAX_DESCRIPTION_LENGTH);
  const status = input.status ?? "proposed";
  if (!ALLOWED_WORKER_STATUSES.has(status)) throw new TypeError("worker.status is invalid");

  const capabilities = input.capabilities ?? [];
  if (!Array.isArray(capabilities) || capabilities.length > MAX_CAPABILITIES) {
    throw new TypeError(`worker.capabilities must be an array of at most ${MAX_CAPABILITIES} items`);
  }
  const normalizedCapabilities = [...new Set(capabilities.map((item) =>
    requireString(item, "worker capability", 64)
  ))];

  return Object.freeze({
    id,
    role,
    description,
    status,
    capabilities: Object.freeze(normalizedCapabilities)
  });
}

export function defineTask(input) {
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    throw new TypeError("task must be an object");
  }
  const id = requireString(input.id, "task.id", 48);
  if (!ID_PATTERN.test(id)) throw new TypeError("task.id must be a lowercase slug");

  const assignedTo = requireString(input.assignedTo, "task.assignedTo", 48);
  if (!ID_PATTERN.test(assignedTo)) throw new TypeError("task.assignedTo must be a lowercase slug");

  const objective = requireString(input.objective, "task.objective", MAX_DESCRIPTION_LENGTH);
  const requestedCapabilities = input.requestedCapabilities ?? [];
  if (!Array.isArray(requestedCapabilities) || requestedCapabilities.length > MAX_CAPABILITIES) {
    throw new TypeError("task.requestedCapabilities must be a bounded array");
  }

  return Object.freeze({
    id,
    assignedTo,
    objective,
    requestedCapabilities: Object.freeze([...new Set(requestedCapabilities.map((item) =>
      requireString(item, "requested capability", 64)
    ))])
  });
}

export function authorizeTask(worker, task) {
  if (!worker || !task || worker.id !== task.assignedTo) return false;
  if (worker.status !== "approved") return false;
  const allowed = new Set(worker.capabilities);
  return task.requestedCapabilities.every((capability) => allowed.has(capability));
}
