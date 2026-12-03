window.Anim = (() => {
  const ada = () => typeof window.gsap !== "undefined";
  const kurangiGerak = () =>
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const aktif = () => ada() && !kurangiGerak();
  let tl = null;

  function stop() {
    if (tl) { tl.kill(); tl = null; }
  }

  function masuk() {
    if (!aktif()) return;
    const beam = document.querySelector("header + .beam");
    const t = gsap.timeline({ defaults: { ease: "power2.out" } });
    t.from("header h1", { y: 14, opacity: 0, duration: 0.6, clearProps: "all" })
      .from("header .lead", { y: 14, opacity: 0, duration: 0.6, clearProps: "all" }, "-=0.45");
    if (beam) {
      t.from(beam, { clipPath: "inset(0 100% 0 0)", duration: 0.8, ease: "power2.inOut", clearProps: "all" }, "-=0.5");
    }
    t.from(".panel", { y: 18, opacity: 0, duration: 0.6, stagger: 0.1, clearProps: "all" }, "-=0.5");
  }

  function memuat(root) {
    stop();
    const j = root.querySelector(".jarum");
    if (!aktif() || !j) return;
    tl = gsap.timeline({ defaults: { ease: "sine.inOut" } });
    tl.to(j, { left: "62%", duration: 0.35 })
      .to(j, { left: "40%", duration: 0.5 })
      .to(j, { left: "55%", duration: 0.45 })
      .to(j, { left: "47%", duration: 0.4 })
      .to(j, { left: "50%", duration: 0.35, ease: "sine.out" });
  }

  function hasil(root, fmt) {
    stop();
    if (!aktif()) return;
    const q = (s) => root.querySelectorAll(s);
    const ada$ = (s) => root.querySelector(s);
    tl = gsap.timeline({ defaults: { ease: "power2.out" } });

    tl.from(q(".vonis"), { y: 10, opacity: 0, duration: 0.45, clearProps: "all" });

    const jarum = ada$(".jarum");
    if (jarum) {
      tl.fromTo(jarum, { left: "50%" }, { left: jarum.dataset.pos + "%", duration: 0.95, ease: "back.out(1.3)" }, "<0.1");
    }

    q(".isi").forEach((el, i) => {
      const nilai = el.closest(".baris").querySelector(".nilai");
      const v = Number(nilai.dataset.v);
      const o = { v: 0 };
      nilai.textContent = fmt(0) + "%";
      tl.fromTo(el, { width: "0%" }, { width: el.dataset.w + "%", duration: 0.8 }, i === 0 ? "<0.15" : "<0.1");
      tl.to(o, {
        v, duration: 0.8,
        onUpdate: () => { nilai.textContent = fmt(o.v) + "%"; },
        onComplete: () => { nilai.textContent = fmt(v) + "%"; },
      }, "<");
    });

    if (ada$(".kata")) {
      tl.from(q(".kata"), { y: 8, opacity: 0, duration: 0.4, clearProps: "all" }, "-=0.3");
    }
    if (ada$(".bahasa")) {
      tl.from(q(".bahasa"), { y: 8, opacity: 0, duration: 0.4, clearProps: "all" }, "-=0.2");
      q(".trek-bhs div").forEach((el, i) => {
        tl.fromTo(el, { width: "0%" }, { width: el.dataset.w + "%", duration: 0.6 }, i === 0 ? "<0.1" : "<");
      });
      const toks = q(".tok");
      if (toks.length) {
        const tiap = Math.min(0.03, 0.6 / toks.length);
        tl.from(toks, { y: 4, opacity: 0, duration: 0.25, stagger: tiap, clearProps: "all" }, "-=0.3");
      }
    }
  }

  return { masuk, memuat, hasil, stop };
})();
