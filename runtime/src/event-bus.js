const DEFAULT_MAX_LISTENERS = 32;
const DEFAULT_MAX_HISTORY = 200;
const EVENT_NAME = /^[a-z][a-z0-9.-]{1,63}$/;

export function createEventBus({ maxListeners = DEFAULT_MAX_LISTENERS, maxHistory = DEFAULT_MAX_HISTORY } = {}) {
  if (!Number.isInteger(maxListeners) || maxListeners < 1) throw new TypeError("maxListeners must be a positive integer");
  if (!Number.isInteger(maxHistory) || maxHistory < 0) throw new TypeError("maxHistory must be a non-negative integer");

  const listeners = new Map();
  const history = [];

  function subscribe(type, handler) {
    if (typeof type !== "string" || !EVENT_NAME.test(type)) throw new TypeError("event type is invalid");
    if (typeof handler !== "function") throw new TypeError("handler must be a function");
    const current = listeners.get(type) ?? new Set();
    if (current.size >= maxListeners) throw new Error(`listener limit reached for ${type}`);
    current.add(handler);
    listeners.set(type, current);

    let active = true;
    return () => {
      if (!active) return;
      active = false;
      current.delete(handler);
      if (current.size === 0) listeners.delete(type);
    };
  }

  function publish(type, payload = {}) {
    if (typeof type !== "string" || !EVENT_NAME.test(type)) throw new TypeError("event type is invalid");
    if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
      throw new TypeError("event payload must be an object");
    }

    const event = Object.freeze({
      id: `evt-${history.length + 1}`,
      type,
      occurredAt: new Date().toISOString(),
      payload: Object.freeze(structuredClone(payload))
    });

    if (maxHistory > 0) {
      history.push(event);
      if (history.length > maxHistory) history.shift();
    }

    const errors = [];
    for (const handler of [...(listeners.get(type) ?? [])]) {
      try {
        handler(event);
      } catch (error) {
        errors.push(error);
      }
    }
    return Object.freeze({ event, delivered: (listeners.get(type)?.size ?? 0), errors: Object.freeze(errors) });
  }

  return Object.freeze({
    subscribe,
    publish,
    getHistory: () => Object.freeze([...history])
  });
}
