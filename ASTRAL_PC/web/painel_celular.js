/* PAINEL "USAR NO CELULAR" · peça comum (06/12/2026). Desenha, dentro de um elemento, o estado do acesso do celular (QR, endereço, PIN).
   Uso na tela do programa:   <script src="painel_celular.js"></script>   (copie este arquivo para web\ do programa)
       montarPainelCelular(document.getElementById('caixaCelular'), () => api('celular_info'));
   A função recebida deve devolver o objeto de painel.info(). No celular (ação "só no PC") o painel simplesmente não aparece: passe um try/catch. */
(function () {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  window.montarPainelCelular = async function (caixa, buscar, revogar) {
    if (!caixa) return;
    let r;
    try { r = await buscar(); } catch (e) { caixa.innerHTML = '<p class="aviso">Não consegui ler o estado do acesso do celular: ' + esc(e.message || e) + '</p>'; return; }
    const outros = (r.enderecos || []).slice(1);
    caixa.innerHTML = `<h3>Usar no celular</h3>
      <p>O programa funciona no navegador do celular, melhor <b>deitado</b>. Os dados e as contas ficam no PC; o celular só mostra e toca. O PC precisa estar ligado. Use a rede local ou uma VPN privada configurada.</p>
      ${r.ligado ? `<div class="celular-qr" style="display:flex;gap:1rem;flex-wrap:wrap;align-items:flex-start">${r.qr_svg ? `<div id="qrCel" style="background:#fff;padding:.4rem;border-radius:.4rem;max-width:11rem">${r.qr_svg}</div>` : ''}<div style="flex:1;min-width:240px"><p><b>Acesso do celular: ligado.</b> Aponte a câmera do celular para o QR (ou digite o endereço) e, quando pedir, digite o PIN:</p>
        ${r.pin ? `<p class="celular-pin">PIN: <b>${esc(r.pin)}</b> <span class="sub">(PIN válido por 15 minutos; sessão de até 12 horas)</span></p>` : ''}
        ${(r.enderecos || []).length ? `<p class="celular-url">${esc(r.enderecos[0])}</p>${outros.length ? `<details><summary class="sub">Outros endereços deste PC (só se o primeiro não abrir)</summary>${outros.map(u => `<p class="celular-url">${esc(u)}</p>`).join('')}</details>` : ''}` : '<p class="vazio">Não achei o endereço do PC na rede. Confira o Wi-Fi.</p>'}
        </div></div>`
        : `<p><b>Acesso do celular: desligado.</b> ${esc(r.como_ligar)}</p>`}
      ${r.ligado && revogar ? `<button type="button" data-revogar-cel>Desconectar todos os celulares</button>` : ""}
      <ul>${(r.avisos || []).map(a => `<li>${esc(a)}</li>`).join('')}</ul>`;
    const b=caixa.querySelector("[data-revogar-cel]");
    if(b) b.onclick=async()=>{if(!confirm("Encerrar todas as sessões vinculadas?"))return; try{await revogar(); b.textContent="Sessões encerradas";}catch(e){b.textContent="Falha: "+e.message;}};
  };
})();
