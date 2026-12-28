// Local server that behaves like S3 + CloudFront. For local use only.
//   node static-server.mjs <port> <folder> [more folders]
// The first folder that has the file wins. Paths without a file extension get index.html.
// Other origins may read the files (CORS), so that the shell can load apps from other ports.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml',
  '.txt': 'text/plain; charset=utf-8', '.png': 'image/png', '.ico': 'image/x-icon', '.woff2': 'font/woff2',
};

export function createStaticServer(...roots) {
  return createServer(async (req, res) => {
    let path;
    try {
      path = normalize(decodeURIComponent(new URL(req.url, 'http://localhost').pathname));
    } catch {
      return res.writeHead(400).end('Bad request');
    }
    if (!extname(path)) path = '/index.html';
    for (const root of roots) {
      try {
        const body = await readFile(join(root, path));
        return res.writeHead(200, {
          'content-type': TYPES[extname(path)] ?? 'application/octet-stream', 'cache-control': 'no-store', 'access-control-allow-origin': '*',
        }).end(body);
      } catch { /* try the next folder */ }
    }
    res.writeHead(404, { 'content-type': 'text/plain' }).end('Not found');
  });
}

export function serve(name, port, ...roots) {
  createStaticServer(...roots)
    .on('error', (e) => {
      console.error(e.code === 'EADDRINUSE' ? `Port ${port} is busy. Stop the server that uses it (Ctrl+C) and try again.` : e);
      process.exit(1);
    })
    .listen(port, '127.0.0.1', () => console.log(`${name}: http://localhost:${port}`));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [port, ...roots] = process.argv.slice(2);
  serve('Running', Number(process.env.PORT ?? port), ...roots.map((r) => resolve(r)));
}
