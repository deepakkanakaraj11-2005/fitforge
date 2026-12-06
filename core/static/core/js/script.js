/* FitForge client-side scripts
   Exp 1: rep counter | Exp 2: client-side validation (signup) | Exp 7: avatar checks */

/* ---------- Rep counter (home page) ---------- */
(function () {
  const out = document.getElementById("repCount");
  if (!out) return;
  let reps = 0;
  document.getElementById("addRep").addEventListener("click", () => { reps++; out.textContent = reps; });
  document.getElementById("resetRep").addEventListener("click", () => { reps = 0; out.textContent = reps; });
})();

/* ---------- Signup: password strength + instant checks (Exp 2) ---------- */
(function () {
  const form = document.getElementById("signupForm");
  if (!form) return;
  const pw = document.getElementById("id_password1");
  const pw2 = document.getElementById("id_password2");
  const email = document.getElementById("id_email");
  const bar = document.getElementById("meterBar");
  const text = document.getElementById("meterText");

  const levels = [
    ["0%", "#c62828", "Use 8+ characters with a capital, number and symbol."],
    ["20%", "#c62828", "Very weak"], ["40%", "#e4572e", "Weak"], ["60%", "#FFB22E", "Fair"],
    ["80%", "#2e8b57", "Strong"], ["100%", "#2e8b57", "Very strong"]
  ];

  function setError(input, msg) {
    const box = input.closest(".field").querySelector(".error");
    box.textContent = msg;
    input.closest(".field").classList.toggle("invalid", !!msg);
  }

  pw.addEventListener("input", () => {
    const v = pw.value;
    let score = 0;
    if (v.length >= 8) score++;
    if (/[A-Z]/.test(v)) score++;
    if (/[0-9]/.test(v)) score++;
    if (/[^A-Za-z0-9]/.test(v)) score++;
    if (v.length >= 12) score++;
    const lv = v ? levels[score] : levels[0];
    bar.style.width = lv[0]; bar.style.background = lv[1]; text.textContent = lv[2];
  });

  pw2.addEventListener("input", () => {
    setError(pw2, pw2.value && pw2.value !== pw.value ? "Passwords do not match." : "");
  });

  email.addEventListener("blur", () => {
    const ok = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email.value.trim());
    setError(email, email.value && !ok ? "Enter a valid email like name@example.com." : "");
  });

  form.addEventListener("submit", (e) => {
    if (pw.value !== pw2.value) { e.preventDefault(); setError(pw2, "Passwords do not match."); pw2.focus(); }
  });
})();

/* ---------- Avatar: preview + size/type check before upload (Exp 7) ---------- */
(function () {
  const input = document.getElementById("id_avatar");
  if (!input) return;
  const preview = document.getElementById("avatarPreview");
  const error = document.getElementById("avatarError");
  const MAX = 2 * 1024 * 1024;
  const OK = ["image/jpeg", "image/png", "image/webp"];

  input.addEventListener("change", () => {
    const f = input.files[0];
    error.textContent = "";
    preview.style.display = "none";
    if (!f) return;
    if (!OK.includes(f.type)) { error.textContent = "Choose a JPG, PNG or WebP image."; input.value = ""; return; }
    if (f.size > MAX) { error.textContent = "Image must be under 2 MB."; input.value = ""; return; }
    preview.src = URL.createObjectURL(f);
    preview.style.display = "block";
  });
})();
