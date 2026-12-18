/* BuildTrack - Interactive Theme Switcher, Animated Counters, Table Search/Sort/CSV & Clickable Charts */

document.addEventListener("DOMContentLoaded", function () {
  // 1. Delete Confirmation Modal
  const deleteModal = document.getElementById("deleteConfirmModal");
  if (deleteModal) {
    deleteModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      deleteModal.querySelector("#deleteConfirmForm").setAttribute("action", btn.getAttribute("data-action"));
      deleteModal.querySelector("#deleteItemName").textContent = btn.getAttribute("data-name") || "this record";
    });
  }

  // 2. Dark / Light Theme Toggle
  const themeBtn = document.getElementById("themeToggleBtn");
  const themeIcon = document.getElementById("themeToggleIcon");
  const charts = [];

  function syncThemeUI() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    if (themeIcon) {
      themeIcon.className = isDark ? "bi bi-sun-fill text-warning" : "bi bi-moon-stars-fill";
    }
    const textColor = isDark ? "#cbd5e1" : "#334155";
    const gridColor = isDark ? "rgba(148,163,184,0.15)" : "rgba(15,23,42,0.08)";
    charts.forEach((ch) => {
      if (ch.options.plugins?.legend?.labels) ch.options.plugins.legend.labels.color = textColor;
      if (ch.options.scales) {
        Object.values(ch.options.scales).forEach((s) => {
          if (s.ticks) s.ticks.color = textColor;
          if (s.grid) s.grid.color = gridColor;
        });
      }
      ch.update();
    });
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("bt-theme", next);
      syncThemeUI();
    });
  }

  // 3. Animated KPI Count-Up
  document.querySelectorAll(".count-up").forEach((el) => {
    const target = parseInt(el.getAttribute("data-target") || "0", 10);
    if (target <= 0) { el.textContent = "0"; return; }
    let current = 0;
    const step = Math.max(1, Math.ceil(target / 24));
    const timer = setInterval(() => {
      current = Math.min(target, current + step);
      el.textContent = current;
      if (current >= target) clearInterval(timer);
    }, 22);
  });

  // 4. Auto-enhance every data table with Instant Search, Clickable Sort, & CSV Export
  document.querySelectorAll(".card > .table-responsive > table").forEach((table) => {
    const card = table.closest(".card");
    const tbody = table.querySelector("tbody");
    const headers = table.querySelectorAll("thead th");
    if (!tbody || headers.length === 0) return;

    // Add live toolbar above table
    const toolbar = document.createElement("div");
    toolbar.className = "table-toolbar";
    toolbar.innerHTML = `
      <div class="input-group input-group-sm" style="max-width: 280px;">
        <span class="input-group-text"><i class="bi bi-search"></i></span>
        <input type="text" class="form-control quick-filter" placeholder="Instant filter rows...">
      </div>
      <button type="button" class="btn btn-sm btn-outline-success export-csv-btn">
        <i class="bi bi-download me-1"></i>Export CSV
      </button>
    `;
    card.insertBefore(toolbar, card.firstChild);

    // Instant live filter
    const input = toolbar.querySelector(".quick-filter");
    input.addEventListener("input", () => {
      const q = input.value.toLowerCase();
      tbody.querySelectorAll("tr").forEach((row) => {
        row.style.display = row.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });

    // Clickable column sorting
    headers.forEach((th, idx) => {
      if (th.textContent.trim().toLowerCase() === "actions" || th.textContent.trim() === "") return;
      th.classList.add("sortable");
      let asc = true;
      th.addEventListener("click", () => {
        const rows = Array.from(tbody.querySelectorAll("tr")).filter((r) => !r.querySelector("td[colspan]"));
        if (rows.length === 0) return;
        rows.sort((a, b) => {
          const av = (a.children[idx]?.textContent || "").trim().replace(/[₹,%]/g, "");
          const bv = (b.children[idx]?.textContent || "").trim().replace(/[₹,%]/g, "");
          const an = parseFloat(av), bn = parseFloat(bv);
          if (!isNaN(an) && !isNaN(bn)) return asc ? an - bn : bn - an;
          return asc ? av.localeCompare(bv) : bv.localeCompare(av);
        });
        asc = !asc;
        rows.forEach((r) => tbody.appendChild(r));
      });
    });

    // 1-click CSV export
    toolbar.querySelector(".export-csv-btn").addEventListener("click", () => {
      const lastHeader = headers[headers.length - 1]?.textContent.trim().toLowerCase() || "";
      const dropLast = lastHeader === "actions" || lastHeader === "";
      const headerArr = Array.from(headers);
      const exportHeaders = dropLast ? headerArr.slice(0, -1) : headerArr;

      const csvRows = [];
      const headCols = exportHeaders.map((h) => `"${h.textContent.trim().replace(/"/g, '""')}"`);
      csvRows.push(headCols.join(","));
      tbody.querySelectorAll("tr").forEach((tr) => {
        if (tr.style.display === "none" || tr.querySelector("td[colspan]")) return;
        const cells = Array.from(tr.children);
        const exportCells = dropLast ? cells.slice(0, -1) : cells;
        const cols = exportCells.map((td) => `"${td.textContent.trim().replace(/\s+/g, " ").replace(/"/g, '""')}"`);
        csvRows.push(cols.join(","));
      });
      const blob = new Blob([csvRows.join("\n")], { type: "text/csv;charset=utf-8;" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `${document.title.split("–")[0].trim().toLowerCase()}_export.csv`;
      a.click();
    });
  });

  // 5. Interactive Clickable Dashboard Charts
  const dataEl = document.getElementById("dashboard-chart-data");
  if (dataEl && typeof Chart !== "undefined") {
    const data = JSON.parse(dataEl.textContent);

    const statusEl = document.getElementById("statusChart");
    if (statusEl) {
      charts.push(new Chart(statusEl, {
        type: "doughnut",
        data: {
          labels: data.status_labels,
          datasets: [{ data: data.status_counts, backgroundColor: ["#2563eb", "#10b981", "#f59e0b", "#64748b", "#ef4444"], hoverOffset: 8 }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          onClick: (_e, items) => {
            if (items.length) window.location.href = `/projects/?status=${encodeURIComponent(data.status_labels[items[0].index])}`;
          },
          plugins: { legend: { position: "bottom", labels: {} } }
        }
      }));
    }

    const budgetEl = document.getElementById("budgetChart");
    if (budgetEl) {
      charts.push(new Chart(budgetEl, {
        type: "bar",
        data: {
          labels: data.budget_labels,
          datasets: [
            { label: "Budget (₹ Lakhs)", data: data.budget_values, backgroundColor: "rgba(37, 99, 235, 0.85)", borderRadius: 6 },
            { label: "Actual Spend (₹ Lakhs)", data: data.actual_values, backgroundColor: "rgba(245, 158, 11, 0.9)", borderRadius: 6 }
          ]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          onClick: (_e, items) => {
            if (items.length) window.location.href = `/projects/?q=${encodeURIComponent(data.budget_labels[items[0].index])}`;
          },
          scales: { y: { beginAtZero: true, ticks: {}, grid: {} }, x: { ticks: {}, grid: {} } },
          plugins: { legend: { labels: {} } }
        }
      }));
    }

    const matEl = document.getElementById("materialChart");
    if (matEl) {
      charts.push(new Chart(matEl, {
        type: "bar",
        data: {
          labels: data.material_labels,
          datasets: [{ label: "Material Cost (₹ Lakhs)", data: data.material_costs, backgroundColor: "rgba(16, 185, 129, 0.85)", borderRadius: 6 }]
        },
        options: {
          indexAxis: "y", responsive: true, maintainAspectRatio: false,
          scales: { x: { beginAtZero: true, ticks: {}, grid: {} }, y: { ticks: {}, grid: {} } },
          plugins: { legend: { labels: {} } }
        }
      }));
    }

    const workerEl = document.getElementById("workerChart");
    if (workerEl) {
      charts.push(new Chart(workerEl, {
        type: "bar",
        data: {
          labels: data.worker_labels,
          datasets: [{ label: "Assigned Workers", data: data.worker_counts, backgroundColor: "rgba(59, 130, 246, 0.85)", borderRadius: 6 }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, ticks: { stepSize: 1 }, grid: {} }, x: { ticks: {}, grid: {} } },
          plugins: { legend: { labels: {} } }
        }
      }));
    }

    const supEl = document.getElementById("supplierChart");
    if (supEl) {
      charts.push(new Chart(supEl, {
        type: "bar",
        data: {
          labels: data.supplier_labels,
          datasets: [{ label: "Total Purchases (₹ Lakhs)", data: data.supplier_totals, backgroundColor: "rgba(139, 92, 246, 0.85)", borderRadius: 6 }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, ticks: {}, grid: {} }, x: { ticks: {}, grid: {} } },
          plugins: { legend: { labels: {} } }
        }
      }));
    }
  }
// 6. Floating BuildTrack Chatbot
  const chatToggle = document.getElementById("chatToggleBtn");
  const chatWidget = document.getElementById("chatWidget");
  const chatClose = document.getElementById("chatCloseBtn");
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const chatMessages = document.getElementById("chatMessages");

  if (chatToggle && chatWidget) {
    const setChatOpen = (open) => {
      chatWidget.classList.toggle("d-none", !open);
      chatToggle.classList.toggle("is-open", open);
      chatToggle.setAttribute("aria-expanded", String(open));
      if (open && chatInput) chatInput.focus();
    };

    chatToggle.addEventListener("click", () => {
      setChatOpen(chatWidget.classList.contains("d-none"));
    });
    if (chatClose) {
      chatClose.addEventListener("click", () => setChatOpen(false));
    }

    const sendChat = async (text) => {
      if (!text.trim()) return;
      const userDiv = document.createElement("div");
      userDiv.className = "chat-bubble user";
      userDiv.textContent = text;
      chatMessages.appendChild(userDiv);
      chatInput.value = "";

      const typingDiv = document.createElement("div");
      typingDiv.className = "chat-bubble bot chat-typing";
      typingDiv.innerHTML = "<span></span><span></span><span></span>";
      chatMessages.appendChild(typingDiv);
      chatMessages.scrollTop = chatMessages.scrollHeight;

      try {
        const res = await fetch("/chatbot/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        typingDiv.remove();
        const botDiv = document.createElement("div");
        botDiv.className = "chat-bubble bot";
        botDiv.textContent = data.reply || "No response.";
        chatMessages.appendChild(botDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
      } catch (_err) {
        typingDiv.remove();
        const errDiv = document.createElement("div");
        errDiv.className = "chat-bubble bot";
        errDiv.textContent = "Could not reach server. Make sure Flask is running.";
        chatMessages.appendChild(errDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
      }
    };

    chatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      sendChat(chatInput.value);
    });

    document.querySelectorAll(".chat-chip").forEach((chip) => {
      chip.addEventListener("click", () => sendChat(chip.textContent));
    });
  }
  // 7. Intro Splash Animation Controller (plays once on app start)
  const introOverlay = document.getElementById("btIntroOverlay");
  const introSkip = document.getElementById("btIntroSkip");
  let introTimer = null;

  function hideIntro() {
    if (!introOverlay) return;
    clearTimeout(introTimer);
    introOverlay.classList.remove("is-active");
    introOverlay.classList.add("is-leaving");
    sessionStorage.setItem("bt-intro-seen", "1");
  }

  if (introOverlay) {
    if (!sessionStorage.getItem("bt-intro-seen")) {
      introOverlay.classList.add("is-active");
      introTimer = setTimeout(hideIntro, 2600);
    }
    if (introSkip) {
      introSkip.addEventListener("click", hideIntro);
    }
  }

  // Apply dynamic progress bar widths without inline Jinja inside style=""
  document.querySelectorAll("[data-progress]").forEach((bar) => {
    const pct = parseFloat(bar.getAttribute("data-progress") || "0");
    bar.style.width = `${Math.max(0, Math.min(100, pct))}%`;
  });

  // 8. Login Page Helpers (Show/Hide Password & Demo Fill)
  const togglePwdBtn = document.getElementById("togglePasswordBtn");
  const loginPwd = document.getElementById("loginPassword");
  if (togglePwdBtn && loginPwd) {
    togglePwdBtn.addEventListener("click", () => {
      const isHidden = loginPwd.type === "password";
      loginPwd.type = isHidden ? "text" : "password";
      const icon = togglePwdBtn.querySelector("i");
      if (icon) icon.className = isHidden ? "bi bi-eye-slash" : "bi bi-eye";
    });
  }

  const fillDemoBtn = document.getElementById("fillDemoBtn");
  const loginId = document.getElementById("loginIdentifier");
  if (fillDemoBtn && loginId && loginPwd) {
    fillDemoBtn.addEventListener("click", () => {
      loginId.value = "admin";
      loginPwd.value = "admin123";
      loginId.focus();
    });
  }

  // 9. Interactive Sidebar Profile Card & Modal Persistence
  const profileModalEl = document.getElementById("profileModal");
  const profileForm = document.getElementById("profileForm");
  const sidebarProfileCard = document.getElementById("sidebarProfileCard");
  const sidebarUserName = document.getElementById("sidebarUserName");
  const sidebarUserRole = document.getElementById("sidebarUserRole");
  const sidebarAvatar = document.getElementById("sidebarAvatar");
  const profileModalAvatar = document.getElementById("profileModalAvatar");
  const profileFullName = document.getElementById("profileFullName");
  const profileRole = document.getElementById("profileRole");
  const profileEmail = document.getElementById("profileEmail");
  const profilePhone = document.getElementById("profilePhone");
  const profileCity = document.getElementById("profileCity");
  const modalThemeToggleBtn = document.getElementById("modalThemeToggleBtn");

  function applyProfileToUI(profile) {
    const name = (profile.fullName || sidebarUserName?.getAttribute("data-default") || "BuildTrack Admin").trim();
    const role = (profile.role || sidebarUserRole?.getAttribute("data-default") || "Project Manager").trim();
    const initial = (name[0] || "B").toUpperCase();

    if (sidebarUserName) sidebarUserName.textContent = name;
    if (sidebarUserRole) sidebarUserRole.textContent = role;
    if (sidebarAvatar) sidebarAvatar.textContent = initial;
    if (profileModalAvatar) profileModalAvatar.textContent = initial;
    if (profileFullName) profileFullName.value = name;
    if (profileRole) profileRole.value = role;
    if (profileEmail) profileEmail.value = profile.email || "";
    if (profilePhone) profilePhone.value = profile.phone || "";
    if (profileCity) profileCity.value = profile.city || "";
  }

  if (profileModalEl) {
    try {
      const savedProfile = JSON.parse(localStorage.getItem("bt-profile") || "{}");
      if (savedProfile && typeof savedProfile === "object") {
        applyProfileToUI(savedProfile);
      }
    } catch (_err) {
      // Ignore malformed localStorage profile
    }

    if (sidebarProfileCard) {
      sidebarProfileCard.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          sidebarProfileCard.click();
        }
      });
    }

    if (modalThemeToggleBtn && themeBtn) {
      modalThemeToggleBtn.addEventListener("click", () => themeBtn.click());
    }

    if (profileForm) {
      profileForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const updated = {
          fullName: (profileFullName?.value || "").trim() || "BuildTrack Admin",
          role: (profileRole?.value || "").trim() || "Project Manager",
          email: (profileEmail?.value || "").trim(),
          phone: (profilePhone?.value || "").trim(),
          city: (profileCity?.value || "").trim()
        };
        localStorage.setItem("bt-profile", JSON.stringify(updated));
        applyProfileToUI(updated);
        if (typeof bootstrap !== "undefined") {
          const modalInstance = bootstrap.Modal.getInstance(profileModalEl);
          if (modalInstance) modalInstance.hide();
        }
      });
    }
  }

  syncThemeUI();
});

