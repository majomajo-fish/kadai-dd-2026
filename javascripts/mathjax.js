window.MathJax = {
  loader: { load: ["[tex]/boldsymbol"] },
  tex: { packages: { "[+]": ["boldsymbol"] }, inlineMath: [["\\(", "\\)"]], displayMath: [["\\[", "\\]"]], processEscapes: true, processEnvironments: true },
  options: { ignoreHtmlClass: ".*|", processHtmlClass: "arithmatex" },
  startup: { typeset: false }   // 組版の前に TeX の元の文字列を保存するため、組版は下で行う
};

// 数式をクリックすると TeX ソースをクリップボードにコピーする
function saveTex() {
  document.querySelectorAll(".arithmatex").forEach(el => {
    if (el.dataset.tex === undefined) el.dataset.tex = el.textContent.trim();   // 例: \(\Delta B\) や \[ ... \]
  });
}

function enableTexCopy() {
  document.querySelectorAll(".arithmatex").forEach(el => {
    if (el.dataset.texCopy) return;
    el.dataset.texCopy = "1";
    el.classList.add("tex-copy");
    el.title = "クリックで TeX をコピー";
    el.addEventListener("click", () => copyText(el.dataset.tex));
  });
}

function copyText(text) {
  const done = () => showToast("TeX をコピーしました");
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done, () => fallbackCopy(text, done));
  } else {
    fallbackCopy(text, done);
  }
}

function fallbackCopy(text, done) {
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.cssText = "position:fixed;top:-1000px";
  document.body.appendChild(ta);
  ta.select();
  try { document.execCommand("copy"); done(); } catch (e) { showToast("コピーに失敗しました"); }
  ta.remove();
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

const style = document.createElement("style");
style.textContent = ".tex-copy{cursor:copy;border-radius:3px}.tex-copy:hover{outline:1px dashed #3f51b5;background:rgba(63,81,181,.06)}";
document.head.appendChild(style);

function whenMathJaxReady() {   // MathJax の本体が読み込まれるまで待つ
  return new Promise(resolve => {
    const check = () => (window.MathJax && MathJax.startup && MathJax.startup.promise) ? resolve(MathJax.startup.promise) : setTimeout(check, 50);
    check();
  });
}

document$.subscribe(() => {
  saveTex();
  whenMathJaxReady()
    .then(() => { MathJax.typesetClear(); return MathJax.typesetPromise(); })
    .then(enableTexCopy);
});
