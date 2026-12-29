/* 今日のタロット — ブラウザ1枚引きミニ体験（静的JS完結・外部送信なし） */
(function () {
  "use strict";
  var dataEl = document.getElementById("trial-cards-data");
  var appEl = document.getElementById("trial-app");
  if (!dataEl || !appEl) return;

  var payload = JSON.parse(dataEl.textContent);
  var cards = payload.cards || [];
  var themes = payload.themes || {};
  var prompts = payload.prompts || {};

  var themeButtons = Array.prototype.slice.call(document.querySelectorAll(".trial-theme-btn"));
  var selectedLabel = document.getElementById("trial-selected-label");
  var deckView = document.getElementById("trial-deck-view");
  var resultView = document.getElementById("trial-result");
  var drawBtn = document.getElementById("trial-draw-btn");
  var resetBtn = document.getElementById("trial-reset-btn");
  var statusEl = document.getElementById("trial-status");

  var cardPic = document.getElementById("trial-card-pic");
  var cardImg = document.getElementById("trial-card-img");
  var posTag = document.getElementById("trial-pos-tag");
  var themeBadge = document.getElementById("trial-theme-badge");
  var cardName = document.getElementById("trial-card-name");
  var cardEn = document.getElementById("trial-card-en");
  var keywordsEl = document.getElementById("trial-keywords");
  var meaningEl = document.getElementById("trial-meaning");
  var adviceEl = document.getElementById("trial-advice");
  var promptEl = document.getElementById("trial-prompt-text");
  var detailLink = document.getElementById("trial-detail-link");

  var currentTheme = "love";
  var isDrawing = false;
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function randomInt(max) {
    if (window.crypto && window.crypto.getRandomValues) {
      var arr = new Uint32Array(1);
      var limit = Math.floor(0xffffffff / max) * max;
      var val;
      do {
        window.crypto.getRandomValues(arr);
        val = arr[0];
      } while (val >= limit);
      return val % max;
    }
    return Math.floor(Math.random() * max);
  }

  function selectTheme(key) {
    if (!themes[key]) return;
    currentTheme = key;
    themeButtons.forEach(function (btn) {
      var active = btn.getAttribute("data-theme") === key;
      btn.classList.toggle("is-selected", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    if (selectedLabel) selectedLabel.textContent = themes[key].label;
  }

  themeButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (isDrawing) return;
      selectTheme(btn.getAttribute("data-theme"));
      if (!resultView.hidden) {
        resetDeck();
      }
    });
  });

  function renderResult() {
    if (!cards.length) return;
    var card = cards[randomInt(cards.length)];
    var isReversed = randomInt(2) === 1;
    var posKey = isReversed ? "reversed" : "upright";
    var posData = card[posKey];
    var themeInfo = themes[currentTheme] || { label: "" };
    var promptPair = prompts[currentTheme] || { upright: "", reversed: "" };

    cardImg.src = "images/cards/" + card.image;
    cardImg.alt = "タロットカード「" + card.name + "」（" + (isReversed ? "逆位置" : "正位置") + "）";
    cardPic.classList.toggle("is-reversed", isReversed);

    posTag.textContent = isReversed ? "逆位置" : "正位置";
    posTag.classList.toggle("rev", isReversed);
    themeBadge.textContent = themeInfo.label;

    cardName.textContent = card.name;
    cardEn.textContent = card.nameEn;
    keywordsEl.textContent = (posData.keywords || []).join("・");
    meaningEl.textContent = (posData.meanings && posData.meanings[currentTheme]) || "";
    adviceEl.textContent = (posData.advice && posData.advice[currentTheme]) || "";
    promptEl.textContent = promptPair[posKey] || "";

    detailLink.href = "cards/" + card.id + ".html#" + posKey;
    detailLink.textContent = "「" + card.name + "」の詳細ページを読む";

    deckView.hidden = true;
    resultView.hidden = false;
    isDrawing = false;
    drawBtn.disabled = false;
    deckView.classList.remove("is-shuffling");
    resultView.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "nearest" });
  }

  function resetDeck() {
    resultView.hidden = true;
    deckView.hidden = false;
    deckView.classList.remove("is-shuffling");
    if (statusEl && themes[currentTheme]) {
      statusEl.textContent = "選択中のテーマ：";
      var strong = document.createElement("strong");
      strong.id = "trial-selected-label";
      strong.textContent = themes[currentTheme].label;
      statusEl.appendChild(strong);
      selectedLabel = strong;
    }
  }

  drawBtn.addEventListener("click", function () {
    if (isDrawing) return;
    isDrawing = true;
    drawBtn.disabled = true;
    if (reduceMotion) {
      renderResult();
      return;
    }
    deckView.classList.add("is-shuffling");
    if (statusEl) statusEl.textContent = "カードを混ぜています…";
    window.setTimeout(renderResult, 520);
  });

  if (resetBtn) {
    resetBtn.addEventListener("click", resetDeck);
  }
})();
