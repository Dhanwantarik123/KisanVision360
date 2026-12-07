/* KisanVision360+ Web Push (FCM). Configure Firebase keys in .env before enabling. */
(async function () {
  const cfg = window.KV360_FIREBASE_CONFIG || {};
  const required = ["apiKey", "projectId", "messagingSenderId", "appId", "vapidKey"];
  if (required.some((key) => !cfg[key])) return;
  if (!("serviceWorker" in navigator) || !("Notification" in window)) return;

  const loadScript = (src) => new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = src; s.onload = resolve; s.onerror = reject;
    document.head.appendChild(s);
  });

  try {
    await loadScript("https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js");
    await loadScript("https://www.gstatic.com/firebasejs/10.14.1/firebase-messaging-compat.js");
    if (!firebase.apps.length) firebase.initializeApp({
      apiKey: cfg.apiKey, authDomain: cfg.authDomain, projectId: cfg.projectId,
      storageBucket: cfg.storageBucket, messagingSenderId: cfg.messagingSenderId,
      appId: cfg.appId
    });
    const registration = await navigator.serviceWorker.register("/firebase-messaging-sw.js");
    const messaging = firebase.messaging();
    window.KV360_ENABLE_PUSH = async function () {
      const permission = await Notification.requestPermission();
      if (permission !== "granted") return { success: false, message: "Notification permission was not granted." };
      const token = await messaging.getToken({ vapidKey: cfg.vapidKey, serviceWorkerRegistration: registration });
      if (!token) return { success: false, message: "FCM did not return a device token." };
      const response = await fetch("/api/push/register", {
        method: "POST", headers: { "Content-Type": "application/json" },
        credentials: "same-origin", body: JSON.stringify({ token, platform: "web" })
      });
      const result = await response.json();
      return result;
    };
    messaging.onMessage((payload) => {
      const title = payload.notification?.title || "KisanVision360+";
      const body = payload.notification?.body || "You have a new farm update.";
      window.dispatchEvent(new CustomEvent("kv360:push", { detail: { title, body, data: payload.data || {} } }));
    });
  } catch (error) {
    console.warn("KisanVision360+ push setup unavailable:", error);
  }
})();
