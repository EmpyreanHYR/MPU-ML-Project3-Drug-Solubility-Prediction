/* Serves the SOLAR Studio tab shell from /studio/ without taking over "/".
 *
 * Studio is a single-page app that keys its state on location.pathname and
 * fetches its API with absolute paths, so it works unchanged when opened at
 * /studio/. Its HTML references /static/*, which the server already serves.
 * This worker only answers the /studio/ document itself, and only for tabs it
 * controls, so requests for "/" and the API never reach it.
 */
'use strict';

const SCOPE = '/studio/';
const SHELL = '/static/index.html';
const CACHE = 'solar-studio-shell-v2';

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.add(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(self.clients.claim());
});

async function shell() {
  // The cache only backs up the offline case; check the server first so a
  // Studio edit shows up on the next reload instead of a stale old shell.
  try {
    const response = await fetch(SHELL, {cache: 'no-store'});
    if (response.ok) {
      const text = await response.text();
      const cache = await caches.open(CACHE);
      await cache.put(SHELL, new Response(text, {headers: {'Content-Type': 'text/html; charset=utf-8'}}));
      return new Response(text, {
        headers: {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'},
      });
    }
  } catch (error) {
    // Fall through to the cached shell.
  }
  const cached = await caches.match(SHELL);
  if (cached) return cached;
  return new Response('SOLAR Studio is unavailable right now. <a href="/portal/">返回项目入口</a>', {
    status: 503,
    headers: {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'},
  });
}

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || request.mode !== 'navigate') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin || url.searchParams.has('app')) return;
  if (url.pathname === SCOPE || url.pathname === SCOPE.slice(0, -1)) {
    event.respondWith(shell());
  }
});
