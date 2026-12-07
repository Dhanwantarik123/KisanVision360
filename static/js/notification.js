/* KisanVision360 notification badge refresh. No dummy alerts are created. */
(function () {
  "use strict";
  async function refreshCount() {
    try {
      const response = await fetch("/api/notifications/count", {credentials:"same-origin", headers:{"X-Requested-With":"XMLHttpRequest"}});
      if (!response.ok) return;
      const data = await response.json();
      if (!data.success) return;
      const count = Number(data.unread_count ?? data.count ?? 0);
      document.querySelectorAll("[data-notification-count], #notificationBadge, .notification-badge").forEach(function (el) {
        el.textContent = count > 99 ? "99+" : String(count);
        el.hidden = count <= 0;
        el.setAttribute("aria-label", count + " unread notifications");
      });
    } catch (error) { console.debug("Notification count refresh skipped", error); }
  }
  document.addEventListener("DOMContentLoaded", function () {
    refreshCount();
    window.setInterval(refreshCount, 30000);
  });
  window.KisanVisionNotifications = {refreshCount:refreshCount};
})();
