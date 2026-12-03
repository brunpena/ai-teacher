// Service worker do PWA.
//
// Estratégia:
// - Arquivos do build e da pasta `static/` são pré-cacheados e servidos do cache
//   (são imutáveis por versão, então é seguro).
// - Navegações (páginas) vão sempre para a rede. Sem conexão, mostra `/offline.html`.
//   As páginas não são guardadas em cache porque têm dados do usuário logado.
// - Chamadas de API (`/api/...`), streaming (SSE) e qualquer método que não seja GET
//   nunca passam pelo cache.
import { self } from '$app/service-worker';
import { immutable, assets } from '$app/manifest';
import { version } from '$app/env';

const CACHE = `cache-${version}`;
const OFFLINE_URL = '/offline.html';

const PRECACHE = [...immutable, ...assets].map(({ path }) => `/${path.replace(/^\//, '')}`);
const PRECACHE_SET = new Set(PRECACHE);

self.addEventListener('install', (event) => {
	event.waitUntil(
		(async () => {
			const cache = await caches.open(CACHE);
			await cache.addAll(PRECACHE);
		})()
	);
});

self.addEventListener('activate', (event) => {
	event.waitUntil(
		(async () => {
			for (const key of await caches.keys()) {
				if (key !== CACHE) await caches.delete(key);
			}
			await self.clients.claim();
		})()
	);
});

self.addEventListener('fetch', (event) => {
	const { request } = event;
	if (request.method !== 'GET') return;

	const url = new URL(request.url);
	if (url.origin !== self.location.origin) return;
	if (url.pathname.startsWith('/api/')) return;
	if (request.headers.get('accept')?.includes('text/event-stream')) return;

	if (request.mode === 'navigate') {
		event.respondWith(
			(async () => {
				try {
					return await fetch(request);
				} catch {
					const offline = await caches.match(OFFLINE_URL);
					return offline ?? Response.error();
				}
			})()
		);
		return;
	}

	if (PRECACHE_SET.has(url.pathname)) {
		event.respondWith(
			(async () => {
				const cached = await caches.match(url.pathname);
				return cached ?? fetch(request);
			})()
		);
	}
});

// Permite que a página peça para a nova versão assumir na hora.
self.addEventListener('message', (event) => {
	if (event.data === 'SKIP_WAITING') void self.skipWaiting();
});
