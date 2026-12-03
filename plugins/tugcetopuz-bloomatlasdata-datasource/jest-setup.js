// Jest setup provided by Grafana scaffolding
import './.config/jest-setup';

// Use Node's immediate scheduler in Jest; avoid a persistent React MessagePort.
import { setImmediate, clearImmediate } from 'timers';
Object.assign(globalThis, { setImmediate, clearImmediate });
