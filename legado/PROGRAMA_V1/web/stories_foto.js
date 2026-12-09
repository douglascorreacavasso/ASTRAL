/* ASTRAL · Stories como FOTO (07/12/2026, pedido do doug: "um botãozinho para baixar a foto e aí eu vou publicar a foto ... no status, já com o textinho").
   Cada cartão 9:16 do modo Stories vira um PNG 1080x1920 pronto para o status do WhatsApp (sem as bordas arredondadas, sem a barrinha de progresso
   e sem o "1/15", que o próprio WhatsApp já mostra). Feito aqui, na página de fora, porque a moldura do Stories não roda scripts.
   No celular que permite, o botão abre o "Compartilhar" do aparelho (dá para mandar direto para o WhatsApp); senão, baixa o arquivo. */
(function () {
  const L = 1080, A = 1920, W = 340, H = 604;
  const EXTRA_CSS = ".st{border-radius:0!important;border:0!important;box-shadow:none!important;margin:0!important}.st-prog,.st-n{display:none!important}";
  const escXml = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");

  function nomeBase(doc) {
    const n = (doc.querySelector(".st-capa .nome") || {}).textContent || "mapa";
    return "ASTRAL_story_" + n.trim().replace(/[^\wÀ-ú]+/g, "_").slice(0, 30);
  }

  function svgDoCartao(doc, sec) {
    const css = [...doc.querySelectorAll("style")].map(s => s.textContent).join("\n") + EXTRA_CSS;
    const clone = sec.cloneNode(true);
    clone.style.width = W + "px"; clone.style.height = H + "px";
    const xhtml = new XMLSerializer().serializeToString(clone);
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${L}" height="${A}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">` +
      `<foreignObject x="0" y="0" width="${W}" height="${H}"><div xmlns="http://www.w3.org/1999/xhtml" style="width:${W}px;height:${H}px">` +
      `<style>${escXml(css)}</style>${xhtml}</div></foreignObject></svg>`;
  }

  function png(doc, sec) {
    return new Promise((ok, falha) => {
      const img = new Image();
      img.onload = () => {
        const c = document.createElement("canvas"); c.width = L; c.height = A;
        const g = c.getContext("2d");
        g.fillStyle = "#161230"; g.fillRect(0, 0, L, A);
        g.drawImage(img, 0, 0, L, A);
        try { c.toBlob(b => b ? ok(b) : falha(new Error("o navegador não gerou a imagem")), "image/png"); } catch (e) { falha(e); }
      };
      img.onerror = () => falha(new Error("o navegador não conseguiu desenhar o cartão"));
      img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svgDoCartao(doc, sec));
    });
  }

  function baixar(blob, nome) {
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = nome;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }

  const toque = () => matchMedia("(pointer:coarse)").matches;
  async function entregar(arquivos) {          // arquivos = [{blob, nome}]
    const files = arquivos.map(x => new File([x.blob], x.nome, { type: "image/png" }));
    if (toque() && navigator.canShare && navigator.canShare({ files })) {
      try { await navigator.share({ files, title: "ASTRAL · Stories" }); return "compartilhado"; } catch (e) { if (e && e.name === "AbortError") return "cancelado"; }
    }
    for (const x of arquivos) { baixar(x.blob, x.nome); await new Promise(r => setTimeout(r, 450)); }
    return "baixado";
  }

  function barra(frame) {
    let doc; try { doc = frame.contentDocument; } catch (e) { return; }
    if (!doc || !doc.querySelector(".st-galeria")) return;
    const prev = frame.previousElementSibling;
    if (prev && prev.classList && prev.classList.contains("st-fotos")) prev.remove();
    const secs = [...doc.querySelectorAll("section.st")];
    if (!secs.length) return;
    const base = nomeBase(doc);
    const b = document.createElement("div"); b.className = "st-fotos";
    b.innerHTML = `<b>📷 Baixar como foto para o status do WhatsApp</b><span class="sub">cada cartão vira uma foto 1080×1920 com o texto; ${toque() ? "no celular abre o Compartilhar (escolha o WhatsApp ou Salvar)" : "os arquivos vão para a pasta Downloads"}</span>
      <div class="st-fotos-bt">${secs.map((_, i) => `<button class="mini" data-st="${i}" title="baixar o cartão ${i + 1}">${i + 1}</button>`).join("")}<button class="mini on" data-st="todas">Todas</button></div><span class="st-fotos-st sub"></span>`;
    frame.parentNode.insertBefore(b, frame);
    const st = b.querySelector(".st-fotos-st");
    b.addEventListener("click", async e => {
      const bt = e.target.closest("button[data-st]"); if (!bt) return;
      const quais = bt.dataset.st === "todas" ? secs.map((_, i) => i) : [Number(bt.dataset.st)];
      st.textContent = "preparando " + (quais.length > 1 ? quais.length + " fotos…" : "a foto…");
      try {
        const arqs = [];
        for (const i of quais) arqs.push({ blob: await png(doc, secs[i]), nome: `${base}_${String(i + 1).padStart(2, "0")}.png` });
        const r = await entregar(arqs);
        st.textContent = r === "cancelado" ? "" : (r === "compartilhado" ? "✔ pronto" : `✔ ${arqs.length} foto${arqs.length > 1 ? "s" : ""} na pasta Downloads`);
      } catch (err) { st.textContent = "Não deu para gerar a foto neste navegador (" + err.message + "). Tire um print do cartão."; }
    });
  }

  document.addEventListener("load", e => { if (e.target && e.target.matches && e.target.matches("iframe.modo-exib")) barra(e.target); }, true);
  new MutationObserver(() => document.querySelectorAll("iframe.modo-exib").forEach(f => { if (f.dataset.stf) return; f.dataset.stf = "1"; setTimeout(() => barra(f), 300); }))
    .observe(document.documentElement, { childList: true, subtree: true });
  window.astralStoriesPng = png;      // para os testes
})();
