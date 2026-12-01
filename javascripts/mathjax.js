window.MathJax = {
  loader: { load: ["[tex]/boldsymbol"] },
  tex: { packages: { "[+]": ["boldsymbol"] }, inlineMath: [["\\(", "\\)"]], displayMath: [["\\[", "\\]"]], processEscapes: true, processEnvironments: true },
  options: { ignoreHtmlClass: ".*|", processHtmlClass: "arithmatex" }
};

// 数式をクリックすると TeX ソースをクリップボードにコピーする
function enableTexCopy() {
  for (const item of MathJax.startup.document.math) {
    const el = item.typesetRoot;
    if (!el || el.dataset.texCopy) continue;
    el.dataset.texCopy = "1";
    el.style.cursor = "copy";
    el.title = "クリックで TeX をコピー";
    el.addEventListener("click", async () => {
      const tex = item.display ? `\\[\n${item.math.trim()}\n\\]` : `\\(${item.math.trim()}\\)`;
      try { await navigator.clipboard.writeText(tex); showToast("TeX をコピーしました"); }
      catch { showToast("コピーに失敗しました"); }
    });
  }
}

function showToast(msg) {
  let t = document.getElementById("tex-copy-toast");
  if (!t) {
    t = document.createElement("div");
    t.id = "tex-copy-toast";
    t.style.cssText = "position:fixed;bottom:1.5rem;left:50%;transform:translateX(-50%);background:#333;color:#fff;padding:.4rem .9rem;border-radius:4px;font-size:.8rem;z-index:1000;transition:opacity .3s";
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.style.opacity = "1";
  clearTimeout(t._timer);
  t._timer = setTimeout(() => { t.style.opacity = "0"; }, 1500);
}

document$.subscribe(() => { MathJax.typesetPromise().then(enableTexCopy) })
