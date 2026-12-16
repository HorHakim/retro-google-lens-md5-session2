(() => {
  const $ = (id) => document.getElementById(id);
  const fileInput = $("file"), pickBtn = $("pick"), analyzeBtn = $("analyze");
  const previewWrap = $("preview-wrap"), preview = $("preview");
  const loader = $("loader"), errorBox = $("error");
  const capture = $("capture"), result = $("result");
  let selected = null, previewUrl = null;

  const showError = (msg) => { errorBox.textContent = msg; errorBox.hidden = false; };
  const clearError = () => { errorBox.hidden = true; errorBox.textContent = ""; };

  pickBtn.addEventListener("click", () => fileInput.click());

  fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (!file) return;
    clearError();
    selected = file;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(file);
    preview.src = previewUrl;
    previewWrap.hidden = false;
    analyzeBtn.hidden = false;
    pickBtn.textContent = "Reprendre une photo";
    pickBtn.classList.remove("primary");
  });

  // HEIC n'est pas affichable par tous les navigateurs : on masque l'aperçu cassé.
  preview.addEventListener("error", () => { previewWrap.hidden = true; });

  analyzeBtn.addEventListener("click", async () => {
    if (!selected) return;
    clearError();
    analyzeBtn.disabled = pickBtn.disabled = true;
    loader.hidden = false;
    try {
      const body = new FormData();
      body.append("image", selected);
      const resp = await fetch("/api/analyze", { method: "POST", body });
      let data = null;
      try { data = await resp.json(); } catch (_) { /* réponse non JSON */ }
      if (!resp.ok) throw new Error((data && data.detail) || "Une erreur est survenue. Veuillez réessayer.");
      showResult(data);
    } catch (err) {
      showError(err instanceof TypeError
        ? "Impossible de joindre le serveur. Vérifiez votre connexion."
        : err.message);
    } finally {
      analyzeBtn.disabled = pickBtn.disabled = false;
      loader.hidden = true;
    }
  });

  function showResult({ description, confiance, url }) {
    const c = Math.min(1, Math.max(0, Number(confiance) || 0));
    const pct = Math.round(c * 100);
    $("description").textContent = description;
    $("confidence-pct").textContent = pct + " %";
    const fill = $("bar-fill");
    fill.className = "bar-fill" + (c >= 0.7 ? "" : c >= 0.4 ? " mid" : " low");
    fill.style.width = pct + "%";
    $("bar").setAttribute("aria-valuenow", pct);
    $("google").href = url;
    capture.hidden = true;
    result.hidden = false;
  }

  $("reset").addEventListener("click", () => {
    selected = null;
    fileInput.value = "";
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null;
    preview.removeAttribute("src");
    previewWrap.hidden = true;
    analyzeBtn.hidden = true;
    pickBtn.textContent = "Prendre une photo";
    pickBtn.classList.add("primary");
    $("bar-fill").style.width = "0";
    result.hidden = true;
    capture.hidden = false;
    clearError();
  });
})();
