// Service worker for Mobile File Upload
// Handles: install/activate, Web Share Target, and exposing shared files to the page.

const SHARE_CACHE = "pending-share-v1";

self.addEventListener("install",  () => self.skipWaiting());
self.addEventListener("activate", e  => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);

  // ── Receive a share from the OS ───────────────────────────────────────────
  if (url.pathname === "/share-target" && event.request.method === "POST") {
    event.respondWith((async () => {
      const data  = await event.request.formData();
      const files = data.getAll("files").filter(f => f instanceof File);

      const cache = await caches.open(SHARE_CACHE);

      // Clear any previous pending share
      const oldKeys = await cache.keys();
      await Promise.all(oldKeys.map(k => cache.delete(k)));

      // Store each file as a cached response with metadata in headers
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        await cache.put(
          `/share-file-${i}`,
          new Response(file, {
            headers: {
              "Content-Type": file.type || "application/octet-stream",
              "X-File-Name":  encodeURIComponent(file.name),
            },
          })
        );
      }

      // Store count so the page knows how many to fetch
      await cache.put(
        "/share-meta",
        new Response(JSON.stringify({ count: files.length }), {
          headers: { "Content-Type": "application/json" },
        })
      );

      // Redirect to the app with a flag so the page picks up the files
      return Response.redirect("/?shared=1", 303);
    })());
    return;
  }

  // ── Serve cached share files to the page ──────────────────────────────────
  if (url.pathname === "/share-meta" || url.pathname.startsWith("/share-file-")) {
    event.respondWith(
      caches.open(SHARE_CACHE).then(c => c.match(url.pathname))
        .then(r => r ?? new Response("not found", { status: 404 }))
    );
    return;
  }
});
