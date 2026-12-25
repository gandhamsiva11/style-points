/**
 * STYLE POINTS — Compact Authentication Controller
 * -------------------------------------------------------------------------
 * Strict CSP compliant: zero inline scripts, zero inline styles, zero
 * innerHTML sinks (uses createElementNS for SVG icons).
 * Connects directly to the hardened Python REST API (/api/auth/*) with
 * automatic CSRF token handling and HttpOnly cookie sessions.
 */
(() => {
  "use strict";

  const STORAGE = Object.freeze({
    REMEMBER_EMAIL_KEY: "sp_remembered_email_v1"
  });

  const SVG_NS = "http://www.w3.org/2000/svg";

  function createSvgIcon(kind) {
    const svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "2");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");
    svg.setAttribute("aria-hidden", "true");

    const add = (tag, attrs) => {
      const node = document.createElementNS(SVG_NS, tag);
      Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));
      svg.appendChild(node);
    };

    if (kind === "eye") {
      add("path", { d: "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" });
      add("circle", { cx: "12", cy: "12", r: "3" });
    } else if (kind === "eyeOff") {
      add("path", { d: "M10.7 5.1A10.6 10.6 0 0 1 12 5c6.5 0 10 7 10 7a17.5 17.5 0 0 1-3.2 4.3" });
      add("path", { d: "M6.6 6.6A17.7 17.7 0 0 0 2 12s3.5 7 10 7a10.4 10.4 0 0 0 5.4-1.6" });
      add("path", { d: "M9.9 9.9a3 3 0 0 0 4.2 4.2" });
      add("line", { x1: "2", y1: "2", x2: "22", y2: "22" });
    }
    return svg;
  }

  /* ----------------------------------------------------------------------
   * AuthAPI: Cookie + CSRF-aware client for /api/auth/*
   * -------------------------------------------------------------------- */
  const AuthAPI = {
    csrfToken: "",

    async request(path, options = {}) {
      const method = options.method || "GET";
      const headers = {};
      if (options.body !== undefined) {
        headers["Content-Type"] = "application/json";
      }
      if (method !== "GET" && this.csrfToken) {
        headers["X-CSRF-Token"] = this.csrfToken;
      }

      const response = await fetch(path, {
        method,
        credentials: "same-origin",
        headers,
        body: options.body !== undefined ? JSON.stringify(options.body) : undefined
      });

      const data = await response.json().catch(() => ({}));
      if (typeof data.csrfToken === "string" && data.csrfToken) {
        this.csrfToken = data.csrfToken;
      }
      if (!response.ok) {
        throw new Error(data.error || `Request failed (${response.status})`);
      }
      return data;
    },

    me() {
      return this.request("/api/auth/me");
    },

    register(payload) {
      return this.request("/api/auth/register", { method: "POST", body: payload });
    },

    login(payload) {
      return this.request("/api/auth/login", { method: "POST", body: payload });
    },

    logout() {
      return this.request("/api/auth/logout", { method: "POST", body: {} });
    }
  };

  /* ----------------------------------------------------------------------
   * Validators
   * -------------------------------------------------------------------- */
  const Validators = {
    fullName(value) {
      const v = value.trim();
      if (!v) return "Required";
      if (v.length < 2 || v.length > 120) return "Use 2–120 characters";
      return "";
    },

    phone(value) {
      const v = value.trim();
      if (!v) return "Required";
      if (!/^\d{10}$/.test(v)) return "Must be 10 digits";
      return "";
    },

    email(value) {
      const v = value.trim();
      if (!v) return "Email address is required.";
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return "Enter a valid email address.";
      return "";
    },

    passwordStrength(value) {
      const checks = [
        value.length >= 8,
        /[A-Z]/.test(value) && /[a-z]/.test(value),
        /\d/.test(value),
        /[^A-Za-z0-9]/.test(value)
      ];
      const score = checks.filter(Boolean).length;
      if (!value) return { score: 0, label: "Password rule", tone: "" };
      if (score <= 1) return { score, label: "Weak", tone: "is-weak" };
      if (score <= 3) return { score, label: "Fair", tone: "is-fair" };
      return { score, label: "Strong", tone: "is-strong" };
    },

    password(value) {
      if (!value) return "Required";
      if (this.passwordStrength(value).score < 4) return "8+ chars, Aa, 0–9, symbol";
      return "";
    },

    confirmPassword(value, original) {
      if (!value) return "Required";
      if (value !== original) return "Does not match";
      return "";
    },

    terms(checked) {
      return checked ? "" : "You must accept the Terms & Conditions to create an account.";
    }
  };

  /* ----------------------------------------------------------------------
   * UI Helpers
   * -------------------------------------------------------------------- */
  const UI = {
    setFieldError(input, errorEl, message) {
      if (errorEl) errorEl.textContent = message;
      if (!input) return;
      input.classList.toggle("is-invalid", Boolean(message));
      input.classList.toggle("is-valid", !message && input.value.trim().length > 0);
      input.setAttribute("aria-invalid", message ? "true" : "false");
    },

    clearFieldStates(container) {
      if (!container) return;
      container.querySelectorAll("input").forEach((el) => {
        el.classList.remove("is-valid", "is-invalid");
        el.removeAttribute("aria-invalid");
      });
      container.querySelectorAll(".field-error").forEach((el) => {
        el.textContent = "";
      });
    },

    showAlert(el, type, message) {
      if (!el) return;
      el.className = `alert alert--${type}`;
      el.textContent = message;
      el.classList.remove("is-hidden");
    },

    hideAlert(el) {
      if (!el) return;
      el.className = "alert is-hidden";
      el.textContent = "";
    },

    setButtonBusy(btn, busy, busyLabel, idleLabel) {
      if (!btn) return;
      btn.disabled = busy;
      btn.textContent = busy ? busyLabel : idleLabel;
    },

    initPasswordToggles() {
      document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
        btn.replaceChildren(createSvgIcon("eye"));
        btn.addEventListener("click", () => {
          const input = document.getElementById(btn.dataset.togglePassword);
          if (!input) return;
          const showing = input.type === "text";
          input.type = showing ? "password" : "text";
          btn.replaceChildren(createSvgIcon(showing ? "eye" : "eyeOff"));
          btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
        });
      });
    },

    initTermsModal() {
      const modal = document.getElementById("termsModal");
      const openBtn = document.getElementById("openTermsBtn");
      const closeBtn = document.getElementById("closeTermsBtn");
      const acceptBtn = document.getElementById("acceptTermsBtn");
      const termsInput = document.getElementById("terms");
      const termsError = document.getElementById("termsError");

      if (!modal || !openBtn) return;

      const open = () => {
        modal.classList.remove("is-hidden");
        closeBtn?.focus();
      };

      const close = () => {
        modal.classList.add("is-hidden");
        openBtn.focus();
      };

      openBtn.addEventListener("click", open);
      closeBtn?.addEventListener("click", close);

      acceptBtn?.addEventListener("click", () => {
        if (termsInput) {
          termsInput.checked = true;
          termsInput.setAttribute("aria-invalid", "false");
          if (termsError) termsError.textContent = "";
        }
        close();
      });

      modal.addEventListener("click", (event) => {
        if (event.target === modal) close();
      });

      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !modal.classList.contains("is-hidden")) close();
      });
    },

    updateStrengthMeter(password) {
      const segments = document.querySelectorAll("#strengthSegments .strength-seg");
      const label = document.getElementById("strengthLabel");
      const info = Validators.passwordStrength(password);

      segments.forEach((seg, index) => {
        seg.className = "strength-seg";
        if (index < info.score && info.tone) {
          seg.classList.add(info.tone);
        }
      });

      if (label) {
        label.className = info.tone ? `strength-label ${info.tone}` : "strength-label";
        label.textContent = info.label;
      }
    }
  };

  function safeRemember(key, value) {
    try {
      if (value) {
        localStorage.setItem(key, value);
      } else {
        localStorage.removeItem(key);
      }
    } catch {
      // Ignore storage access errors in restricted privacy modes
    }
  }

  function safeReadRemember(key) {
    try {
      return localStorage.getItem(key) || "";
    } catch {
      return "";
    }
  }

  /* ----------------------------------------------------------------------
   * Sign Up Page Controller
   * -------------------------------------------------------------------- */
  async function initSignupPage() {
    const form = document.getElementById("signupForm");
    if (!form) return;

    const fields = {
      fullName: document.getElementById("fullName"),
      phone: document.getElementById("phone"),
      email: document.getElementById("email"),
      password: document.getElementById("password"),
      confirmPassword: document.getElementById("confirmPassword"),
      terms: document.getElementById("terms")
    };

    const errors = {
      fullName: document.getElementById("fullNameError"),
      phone: document.getElementById("phoneError"),
      email: document.getElementById("emailError"),
      password: document.getElementById("passwordError"),
      confirmPassword: document.getElementById("confirmPasswordError"),
      terms: document.getElementById("termsError")
    };

    const alertEl = document.getElementById("signupAlert");
    const submitBtn = document.getElementById("signupSubmitBtn");

    // Pre-fetch CSRF token so registration succeeds on first submit
    try {
      const me = await AuthAPI.me();
      if (me.user) {
        window.location.replace("/login");
        return;
      }
    } catch {
      // Defer feedback to submit if server is unreachable
    }

    const check = (key, msg) => {
      if (key === "terms") {
        errors.terms.textContent = msg;
        fields.terms.setAttribute("aria-invalid", msg ? "true" : "false");
      } else {
        UI.setFieldError(fields[key], errors[key], msg);
      }
      return !msg;
    };

    fields.fullName.addEventListener("input", () =>
      check("fullName", Validators.fullName(fields.fullName.value))
    );
    fields.phone.addEventListener("input", () => {
      fields.phone.value = fields.phone.value.replace(/\D/g, "").slice(0, 10);
      check("phone", Validators.phone(fields.phone.value));
    });
    fields.email.addEventListener("input", () =>
      check("email", Validators.email(fields.email.value))
    );
    fields.password.addEventListener("input", () => {
      UI.updateStrengthMeter(fields.password.value);
      check("password", Validators.password(fields.password.value));
      if (fields.confirmPassword.value) {
        check(
          "confirmPassword",
          Validators.confirmPassword(fields.confirmPassword.value, fields.password.value)
        );
      }
    });
    fields.confirmPassword.addEventListener("input", () =>
      check(
        "confirmPassword",
        Validators.confirmPassword(fields.confirmPassword.value, fields.password.value)
      )
    );
    fields.terms.addEventListener("change", () =>
      check("terms", Validators.terms(fields.terms.checked))
    );

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      UI.hideAlert(alertEl);

      const results = [
        check("fullName", Validators.fullName(fields.fullName.value)),
        check("phone", Validators.phone(fields.phone.value)),
        check("email", Validators.email(fields.email.value)),
        check("password", Validators.password(fields.password.value)),
        check(
          "confirmPassword",
          Validators.confirmPassword(fields.confirmPassword.value, fields.password.value)
        ),
        check("terms", Validators.terms(fields.terms.checked))
      ];

      if (results.some((ok) => !ok)) {
        UI.showAlert(alertEl, "error", "Please fix the highlighted fields before continuing.");
        return;
      }

      UI.setButtonBusy(submitBtn, true, "Creating account...", "Create Account");

      try {
        if (!AuthAPI.csrfToken) {
          await AuthAPI.me();
        }
        const email = fields.email.value.trim().toLowerCase();
        await AuthAPI.register({
          fullName: fields.fullName.value.trim(),
          email,
          phone: fields.phone.value.trim(),
          password: fields.password.value,
          acceptedTerms: true
        });
        safeRemember(STORAGE.REMEMBER_EMAIL_KEY, email);
        form.reset();
        UI.clearFieldStates(form);
        UI.updateStrengthMeter("");
        UI.showAlert(alertEl, "success", "Account created! Redirecting to your Style Points account...");
        setTimeout(() => {
          window.location.href = "/login";
        }, 700);
      } catch (err) {
        UI.showAlert(alertEl, "error", err.message || "Could not create account.");
        UI.setButtonBusy(submitBtn, false, "Creating account...", "Create Account");
      }
    });
  }

  /* ----------------------------------------------------------------------
   * Sign In Page Controller
   * -------------------------------------------------------------------- */
  async function initLoginPage() {
    const form = document.getElementById("loginForm");
    if (!form) return;

    const tabs = document.getElementById("loginTabs");
    const titleEl = document.getElementById("pageTitle");
    const subtitleEl = document.getElementById("pageSubtitle");
    const sessionPanel = document.getElementById("sessionPanel");
    const signOutBtn = document.getElementById("signOutBtn");

    const emailInput = document.getElementById("loginEmail");
    const passwordInput = document.getElementById("loginPassword");
    const rememberCheckbox = document.getElementById("rememberEmail");
    const emailError = document.getElementById("loginEmailError");
    const passwordError = document.getElementById("loginPasswordError");
    const alertEl = document.getElementById("loginAlert");
    const submitBtn = document.getElementById("loginSubmitBtn");

    const renderSignedIn = (user) => {
      form.classList.add("is-hidden");
      tabs.classList.add("is-hidden");
      sessionPanel.classList.remove("is-hidden");
      titleEl.textContent = "Account active";
      subtitleEl.textContent = "Signed in to Style Points";

      const initials = (user.fullName || user.email || "U").trim()[0].toUpperCase();
      document.getElementById("sessionAvatar").textContent = initials;
      document.getElementById("sessionName").textContent = user.fullName || "Member";
      document.getElementById("sessionEmail").textContent = user.email;
      document.getElementById("sessionId").textContent = `#${user.id}`;
      document.getElementById("sessionPhone").textContent = user.phone || "Not added";
      document.getElementById("sessionRole").textContent = String(user.role || "customer").toUpperCase();
    };

    const renderSignedOut = () => {
      sessionPanel.classList.add("is-hidden");
      form.classList.remove("is-hidden");
      tabs.classList.remove("is-hidden");
      titleEl.textContent = "Welcome back";
      subtitleEl.textContent = "Sign in to your Style Points account";
      UI.clearFieldStates(form);
      UI.hideAlert(alertEl);
    };

    const remembered = safeReadRemember(STORAGE.REMEMBER_EMAIL_KEY);
    if (remembered) {
      emailInput.value = remembered;
      rememberCheckbox.checked = true;
    }

    try {
      const me = await AuthAPI.me();
      if (me.user) {
        renderSignedIn(me.user);
      }
    } catch {
      // Allow form rendering even if offline
    }

    signOutBtn?.addEventListener("click", async () => {
      UI.setButtonBusy(signOutBtn, true, "Signing out...", "Sign Out");
      try {
        await AuthAPI.logout();
        passwordInput.value = "";
        renderSignedOut();
      } catch (err) {
        UI.showAlert(alertEl, "error", err.message || "Could not sign out.");
      } finally {
        UI.setButtonBusy(signOutBtn, false, "Signing out...", "Sign Out");
      }
    });

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      UI.hideAlert(alertEl);

      const emailMsg = Validators.email(emailInput.value);
      const pwMsg = passwordInput.value ? "" : "Enter your password.";

      UI.setFieldError(emailInput, emailError, emailMsg);
      UI.setFieldError(passwordInput, passwordError, pwMsg);

      if (emailMsg || pwMsg) return;

      UI.setButtonBusy(submitBtn, true, "Signing in...", "Sign In");

      try {
        if (!AuthAPI.csrfToken) {
          await AuthAPI.me();
        }
        const email = emailInput.value.trim().toLowerCase();
        const data = await AuthAPI.login({ email, password: passwordInput.value });
        safeRemember(STORAGE.REMEMBER_EMAIL_KEY, rememberCheckbox.checked ? email : "");
        passwordInput.value = "";
        UI.setButtonBusy(submitBtn, false, "Signing in...", "Sign In");
        renderSignedIn(data.user);
      } catch (err) {
        UI.showAlert(alertEl, "error", err.message || "Invalid email or password.");
        UI.setButtonBusy(submitBtn, false, "Signing in...", "Sign In");
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    UI.initPasswordToggles();
    UI.initTermsModal();
    initSignupPage();
    initLoginPage();
  });
})();
