const root = document.documentElement;
const savedTheme = localStorage.getItem("theme");
if (savedTheme) root.dataset.theme = savedTheme;

document.querySelector("[data-theme-toggle]")?.addEventListener("click", () => {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  localStorage.setItem("theme", root.dataset.theme);
});

document.querySelectorAll("[data-count]").forEach((el) => {
  const target = Number(el.dataset.count || 0);
  const duration = 800;
  const start = performance.now();
  const tick = (now) => {
    const progress = Math.min((now - start) / duration, 1);
    el.textContent = Math.round(target * progress).toLocaleString("tr-TR");
    if (progress < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
});

function toast(message) {
  const stack = document.querySelector(".toast-stack") || document.body.appendChild(Object.assign(document.createElement("div"), { className: "toast-stack" }));
  const item = document.createElement("div");
  item.className = "app-toast";
  item.textContent = message;
  stack.appendChild(item);
  setTimeout(() => item.remove(), 3200);
}

async function yenileBolge(bolgeAdi) {
  if (!bolgeAdi) return;
  const mevcutBolge = document.querySelector(`[data-ajax-region="${bolgeAdi}"]`);
  mevcutBolge?.classList.add("is-loading");
  const response = await fetch(window.location.href, { headers: { "X-Requested-With": "XMLHttpRequest" } });
  const html = await response.text();
  const belge = new DOMParser().parseFromString(html, "text/html");
  const yeniBolge = belge.querySelector(`[data-ajax-region="${bolgeAdi}"]`);
  if (yeniBolge && mevcutBolge) mevcutBolge.replaceWith(yeniBolge);
  else mevcutBolge?.classList.remove("is-loading");
  kutlamaKontrolEt(belge);
}

function ajaxFormlariBagla(kok = document) {
  kok.querySelectorAll(".ajax-form").forEach((form) => {
    if (form.dataset.ajaxHazir === "evet") return;
    form.dataset.ajaxHazir = "evet";
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const button = form.querySelector("button");
      button.disabled = true;
      button.dataset.original = button.textContent;
      button.textContent = "Kaydediliyor...";
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      const data = await response.json();
      toast(data.message || (data.success ? "Kaydedildi." : "Hata oluştu."));
      if (data.success) {
        form.reset();
        await yenileBolge(form.dataset.refreshRegion || form.dataset.ajaxRegion);
        ajaxFormlariBagla();
        sifirTemizlemeBagla();
      }
      button.disabled = false;
      button.textContent = button.dataset.original;
    });
  });
}

ajaxFormlariBagla();

function sifirTemizlemeBagla(kok = document) {
  kok.querySelectorAll(".clear-zero").forEach((input) => {
    if (input.dataset.zeroReady === "evet") return;
    input.dataset.zeroReady = "evet";
    input.addEventListener("focus", () => {
      if (input.value === "0" || input.value === "0.0" || input.value === "0.00") input.value = "";
    });
    input.addEventListener("blur", () => {
      if (input.value.trim() === "") input.value = "0";
    });
  });
}

sifirTemizlemeBagla();

document.querySelectorAll("[data-auto-toast]").forEach((item) => {
  toast(item.dataset.autoToast);
});

function konfetiUret(alan) {
  if (!alan || alan.dataset.hazir === "evet") return;
  alan.dataset.hazir = "evet";
  const renkler = ["#22d3ee", "#4ade80", "#f472b6", "#facc15", "#a78bfa"];
  for (let i = 0; i < 42; i += 1) {
    const parca = document.createElement("span");
    parca.style.left = `${Math.random() * 100}%`;
    parca.style.background = renkler[i % renkler.length];
    parca.style.animationDelay = `${Math.random() * 1.5}s`;
    parca.style.animationDuration = `${2 + Math.random() * 1.8}s`;
    alan.appendChild(parca);
  }
}

function kutlamaGoster(kutlama) {
  const anahtar = kutlama.dataset.celebrationKey;
  if (!anahtar || localStorage.getItem(anahtar) === "kapandi") return;
  kutlama.hidden = false;
  konfetiUret(kutlama.querySelector(".confetti-field"));
  kutlama.querySelector("[data-celebration-close]")?.addEventListener("click", () => {
    localStorage.setItem(anahtar, "kapandi");
    kutlama.hidden = true;
  }, { once: true });
}

function kutlamaKontrolEt(belge = document) {
  const gelenKutlama = belge.querySelector("[data-celebration-ready]");
  if (!gelenKutlama) return;
  let mevcutKutlama = document.querySelector("[data-celebration-ready]");
  if (!mevcutKutlama && belge !== document) {
    mevcutKutlama = gelenKutlama.cloneNode(true);
    document.body.appendChild(mevcutKutlama);
  }
  if (mevcutKutlama) kutlamaGoster(mevcutKutlama);
}

kutlamaKontrolEt();
