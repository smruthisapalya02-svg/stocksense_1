/**
 * STOCKSENSE - GLOBAL JAVASCRIPT & UI CONTROLLERS
 */

document.addEventListener("DOMContentLoaded", () => {
  initClock();
  initMobileSidebar();
  initModalTriggers();
});

// ============================================================
// LIVE CLOCK WIDGET
// ============================================================
function initClock() {
  const clockEl = document.getElementById("liveClock");
  if (!clockEl) return;

  function update() {
    const now = new Date();
    const options = {
      weekday: "short",
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    };
    clockEl.textContent = now.toLocaleDateString("en-US", options);
  }

  update();
  setInterval(update, 1000);
}

// ============================================================
// MOBILE SIDEBAR TOGGLE
// ============================================================
function initMobileSidebar() {
  const toggleBtn = document.getElementById("mobileMenuBtn");
  const sidebar = document.querySelector(".app-sidebar");

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("show-mobile");
    });

    // Close on click outside
    document.addEventListener("click", (e) => {
      if (
        sidebar.classList.contains("show-mobile") &&
        !sidebar.contains(e.target) &&
        !toggleBtn.contains(e.target)
      ) {
        sidebar.classList.remove("show-mobile");
      }
    });
  }
}

// ============================================================
// TOAST NOTIFICATIONS HELPER
// ============================================================
function showToast(type, title, message, duration = 4000) {
  let container = document.getElementById("toastContainer");
  if (!container) {
    container = document.createElement("div");
    container.id = "toastContainer";
    container.className = "toast-container";
    document.body.appendChild(container);
  }

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;

  const iconMap = {
    success: "fa-circle-check",
    error: "fa-circle-xmark",
    warning: "fa-triangle-exclamation",
    info: "fa-circle-info",
  };

  const iconClass = iconMap[type] || "fa-bell";

  toast.innerHTML = `
    <div class="toast-icon"><i class="fa-solid ${iconClass}"></i></div>
    <div class="toast-content">
      <div class="toast-title">${title}</div>
      <div class="toast-message">${message}</div>
    </div>
  `;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateX(50px)";
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ============================================================
// MODAL CONTROLS
// ============================================================
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.add("show");
    document.body.style.overflow = "hidden";
  }
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.remove("show");
    document.body.style.overflow = "";
  }
}

function initModalTriggers() {
  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const modal = btn.closest(".modal-backdrop");
      if (modal) closeModal(modal.id);
    });
  });

  // Close when clicking modal backdrop outside dialog
  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) {
        closeModal(backdrop.id);
      }
    });
  });
}
