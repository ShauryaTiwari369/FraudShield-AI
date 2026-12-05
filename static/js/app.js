document.addEventListener("DOMContentLoaded", () => {
    if (window.lucide) {
        window.lucide.createIcons();
    }

    const appShell = document.getElementById("appShell");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebarCloseMobile = document.getElementById("sidebarCloseMobile");
    const sidebarBackdrop = document.getElementById("sidebarBackdrop");
    const themeToggle = document.getElementById("themeToggle");

    // Sidebar collapse / mobile drawer
    if (localStorage.getItem("fs_sidebar_collapsed") === "true" && window.innerWidth > 768) {
        appShell?.classList.add("sidebar-collapsed");
    }

    sidebarToggle?.addEventListener("click", () => {
        if (window.innerWidth <= 768) {
            appShell.classList.toggle("mobile-open");
        } else {
            appShell.classList.toggle("sidebar-collapsed");
            localStorage.setItem("fs_sidebar_collapsed", appShell.classList.contains("sidebar-collapsed"));
        }
    });

    const closeMobile = () => appShell?.classList.remove("mobile-open");
    sidebarCloseMobile?.addEventListener("click", closeMobile);
    sidebarBackdrop?.addEventListener("click", closeMobile);

    // Theme toggle
    themeToggle?.addEventListener("click", () => {
        const current = document.documentElement.getAttribute("data-theme") || "light";
        const next = current === "light" ? "dark" : "light";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem("fs_theme", next);
        window.dispatchEvent(new CustomEvent("fs:theme-changed", { detail: next }));
    });

    // Dropdowns
    const setupDropdown = (btnId, menuId) => {
        const btn = document.getElementById(btnId);
        const menu = document.getElementById(menuId);
        if (!btn || !menu) return;
        btn.addEventListener("click", (e) => {
            e.stopPropagation();
            document.querySelectorAll(".dropdown-menu.open").forEach((m) => {
                if (m !== menu) m.classList.remove("open");
            });
            menu.classList.toggle("open");
        });
    };
    setupDropdown("notifToggle", "notifMenu");
    setupDropdown("profileToggle", "profileMenu");

    document.addEventListener("click", () => {
        document.querySelectorAll(".dropdown-menu.open").forEach((m) => m.classList.remove("open"));
    });

    // Global search navigation
    const globalSearch = document.getElementById("globalSearchInput");
    globalSearch?.addEventListener("keydown", (e) => {
        if (e.key !== "Enter") return;
        const q = globalSearch.value.trim().toLowerCase();
        if (!q) return;
        const routeMap = [
            { keys: ["overview", "home"], url: "/" },
            { keys: ["detect", "check", "analyze", "predict"], url: "/detect" },
            { keys: ["history", "log", "transactions"], url: "/history" },
            { keys: ["analytics", "chart", "dashboard"], url: "/analytics" },
            { keys: ["risk"], url: "/risk-analysis" },
            { keys: ["model", "accuracy", "roc", "performance"], url: "/model-performance" },
            { keys: ["setting", "theme", "profile"], url: "/settings" },
            { keys: ["help", "support", "faq"], url: "/help" },
        ];
        const match = routeMap.find((r) => r.keys.some((k) => q.includes(k)));
        if (match) {
            window.location.href = match.url;
        } else {
            window.location.href = `/history?q=${encodeURIComponent(globalSearch.value.trim())}`;
        }
    });

    // Apply saved profile preferences
    window.applyProfilePreferences = () => {
        const name = localStorage.getItem("fs_profile_name") || "Fraud Analyst";
        const role = localStorage.getItem("fs_profile_role") || "Security Operations";
        const initials = name
            .split(/\s+/)
            .filter(Boolean)
            .slice(0, 2)
            .map((w) => w[0].toUpperCase())
            .join("") || "FA";

        document.querySelectorAll("[data-profile-name]").forEach((el) => (el.textContent = name));
        document.querySelectorAll("[data-profile-role]").forEach((el) => (el.textContent = role));
        document.querySelectorAll("[data-profile-initials]").forEach((el) => (el.textContent = initials));
    };
    window.applyProfilePreferences();
});

window.showToast = (message, type = "info") => {
    if (localStorage.getItem("fs_toasts_enabled") === "false") return;
    const container = document.getElementById("toastContainer");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3600);
};

window.showConfirmModal = (title, message, onConfirm) => {
    const modal = document.getElementById("confirmModal");
    if (!modal) return;
    document.getElementById("confirmTitle").textContent = title;
    document.getElementById("confirmMessage").textContent = message;
    modal.classList.add("open");

    const close = () => modal.classList.remove("open");
    document.getElementById("confirmClose").onclick = close;
    document.getElementById("confirmCancel").onclick = close;
    document.getElementById("confirmOk").onclick = () => {
        close();
        onConfirm();
    };
};


document.addEventListener("DOMContentLoaded", () => {
    const topbarRange = document.getElementById("topbarDateRange");
    topbarRange?.addEventListener("change", () => {
        const range = topbarRange.value;
        const ev = new CustomEvent("fs:range-changed", { detail: range, cancelable: true });
        const handled = !window.dispatchEvent(ev);
        if (!handled) {
            const url = new URL(window.location.href);
            url.searchParams.set("range", range);
            window.location.href = url.toString();
        }
    });
});
