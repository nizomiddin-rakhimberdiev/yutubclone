/* MiniTube — kichik, kutubxonasiz JavaScript */
(function () {
  "use strict";

  const body = document.body;
  const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
  const DESKTOP_WIDTH = 1280;

  /* ---------- Sidebar ---------- */
  const toggle = document.getElementById("sidebar-toggle");
  const overlay = document.getElementById("overlay");

  function storage(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) { /* private rejim — e'tiborsiz qoldiramiz */ }
    return null;
  }

  if (storage("sidebar-collapsed") === "1") body.classList.add("sidebar-collapsed");

  function useDrawer() {
    return body.classList.contains("watch-page") || window.innerWidth < DESKTOP_WIDTH;
  }

  function setDrawer(open) {
    body.classList.toggle("drawer-open", open);
    overlay.hidden = !open;
  }

  toggle.addEventListener("click", function () {
    if (useDrawer()) {
      setDrawer(!body.classList.contains("drawer-open"));
    } else {
      const collapsed = body.classList.toggle("sidebar-collapsed");
      storage("sidebar-collapsed", collapsed ? "1" : "0");
    }
  });
  overlay.addEventListener("click", function () { setDrawer(false); });
  window.addEventListener("resize", function () {
    if (!useDrawer()) setDrawer(false);
  });

  /* ---------- User dropdown ---------- */
  const menuBtn = document.getElementById("user-menu-toggle");
  const dropdown = document.getElementById("user-dropdown");
  if (menuBtn && dropdown) {
    menuBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      dropdown.hidden = !dropdown.hidden;
      menuBtn.setAttribute("aria-expanded", String(!dropdown.hidden));
    });
    document.addEventListener("click", function (e) {
      if (!dropdown.contains(e.target)) {
        dropdown.hidden = true;
        menuBtn.setAttribute("aria-expanded", "false");
      }
    });
  }

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    setDrawer(false);
    if (dropdown) dropdown.hidden = true;
  });

  /* ---------- Toast xabarlar ---------- */
  document.querySelectorAll(".toast").forEach(function (toast) {
    const close = function () {
      toast.classList.add("hide");
      setTimeout(function () { toast.remove(); }, 300);
    };
    toast.querySelector(".toast-close").addEventListener("click", close);
    setTimeout(close, 5000);
  });

  /* ---------- Tasdiqlash (o'chirish formalari) ---------- */
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!window.confirm(form.dataset.confirm)) e.preventDefault();
    });
  });

  /* ---------- Like (AJAX, sahifa yangilanmaydi) ---------- */
  const likeBtn = document.querySelector("[data-like-url]");
  if (likeBtn) {
    likeBtn.addEventListener("click", async function () {
      if (likeBtn.disabled) return;
      likeBtn.disabled = true;
      try {
        const response = await fetch(likeBtn.dataset.likeUrl, {
          method: "POST",
          headers: { "X-CSRFToken": csrfToken, "X-Requested-With": "XMLHttpRequest" },
          credentials: "same-origin",
        });
        const data = await response.json();
        if (response.status === 401 && data.login_url) {
          window.location.href = data.login_url;
          return;
        }
        if (!response.ok) throw new Error(data.error || "Xatolik");

        likeBtn.classList.toggle("liked", data.liked);
        likeBtn.setAttribute("aria-pressed", String(data.liked));
        likeBtn.querySelector(".like-count").textContent = data.likes_count;
        if (data.liked) {
          likeBtn.classList.remove("pop");
          void likeBtn.offsetWidth; // animatsiyani qayta ishga tushirish
          likeBtn.classList.add("pop");
        }
      } catch (err) {
        alert("Like bosishda xatolik yuz berdi. Qaytadan urinib ko'ring.");
      } finally {
        likeBtn.disabled = false;
      }
    });
  }

  /* ---------- Izoh formasi ---------- */
  const commentForm = document.querySelector(".comment-form");
  if (commentForm) {
    const textarea = commentForm.querySelector("textarea");
    const grow = function () {
      textarea.style.height = "auto";
      textarea.style.height = textarea.scrollHeight + "px";
    };
    textarea.addEventListener("focus", function () { commentForm.classList.add("active"); });
    textarea.addEventListener("input", grow);
    commentForm.addEventListener("reset", function () {
      commentForm.classList.remove("active");
      setTimeout(grow, 0);
    });
  }

  /* ---------- Video yuklash progress bar ---------- */
  const uploadForm = document.querySelector("form[data-upload-progress]");
  if (uploadForm && window.FormData && window.XMLHttpRequest) {
    uploadForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const progress = uploadForm.querySelector(".progress");
      const bar = progress.querySelector(".progress-bar span");
      const label = progress.querySelector(".progress-label");
      const submit = uploadForm.querySelector('button[type="submit"]');

      const xhr = new XMLHttpRequest();
      xhr.open("POST", uploadForm.action || window.location.href);
      xhr.upload.addEventListener("progress", function (ev) {
        if (!ev.lengthComputable) return;
        const percent = Math.round((ev.loaded / ev.total) * 100);
        bar.style.width = percent + "%";
        label.textContent = percent < 100 ? "Yuklanmoqda… " + percent + "%" : "Qayta ishlanmoqda…";
      });
      xhr.addEventListener("load", function () {
        const finalUrl = new URL(xhr.responseURL || window.location.href);
        if (finalUrl.pathname !== window.location.pathname) {
          window.location.href = finalUrl.href; // Muvaffaqiyat: video sahifasiga o'tamiz
        } else {
          // Forma xatolari bilan qaytdi — sahifani javob bilan almashtiramiz
          document.open();
          document.write(xhr.responseText);
          document.close();
        }
      });
      xhr.addEventListener("error", function () {
        progress.hidden = true;
        submit.disabled = false;
        alert("Yuklashda tarmoq xatoligi yuz berdi.");
      });

      progress.hidden = false;
      submit.disabled = true;
      xhr.send(new FormData(uploadForm));
    });
  }
})();
