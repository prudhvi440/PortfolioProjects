/* global workbox */

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

workbox.precaching.precacheAndRoute(self.__WB_MANIFEST || []);

workbox.routing.registerRoute(
  ({ url }) => url.pathname.startsWith("/dashboard"),
  new workbox.strategies.NetworkFirst({
    cacheName: "smartfarm-dashboard",
    networkTimeoutSeconds: 3,
  })
);

workbox.routing.registerRoute(
  ({ url }) => url.pathname.startsWith("/control"),
  new workbox.strategies.NetworkFirst({
    cacheName: "smartfarm-control",
    networkTimeoutSeconds: 3,
  })
);

workbox.routing.registerRoute(
  ({ request }) => request.destination === "image",
  new workbox.strategies.StaleWhileRevalidate({
    cacheName: "smartfarm-images",
  })
);
