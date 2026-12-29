// Starts the shell and every app on its own port, like the subdomains in production.
import { fileURLToPath } from 'node:url';
import { serve } from './static-server.mjs';

const dir = (path) => fileURLToPath(new URL(`../${path}`, import.meta.url));
serve('Shell', 4000, dir('shell/local'), dir('shell/public'));
serve('Interval timer', 4001, dir('apps/interval-timer/public')); // also in shell/local/apps.json
serve('Aziz', 4002, dir('apps/aziz/public')); // also in shell/local/apps.json
