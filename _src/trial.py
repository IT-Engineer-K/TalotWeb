# ブラウザ1枚引きミニ体験ページ（B-1a：アプリ改修ゼロ・静的HTML+JS完結）
import json
from common import APP, BASE_URL, ICONS, PLAY_URL, esc, fill, page

TRIAL_THEMES = [
    ("love", "恋愛（あの人の気持ち）", "あの人との関係や、今の恋の向き合い方を見ます。"),
    ("relationships", "人間関係（職場・家族）", "身近な人や職場での関わりを、落ち着いて整理します。"),
    ("work", "仕事（これから・進め方）", "今の仕事や学び、次の一歩のヒントを受け取ります。"),
    ("today", "今日のヒント（1日の流れ）", "今日をどう過ごすか、心の持ち方を1枚で確かめます。"),
]

REFLECTION_PROMPTS = {
    "love": {
        "upright": "相手との関係で、いま無理をせず素直に伝えられそうなことは何ですか？",
        "reversed": "相手の反応を気にする前に、いま自分の心を落ち着けるためにできることは何ですか？",
    },
    "relationships": {
        "upright": "この関わりの中で、まず自分が少し歩み寄れる小さなことは何ですか？",
        "reversed": "相手との距離を保つために、今日はあえて背負わずに手放せることは何ですか？",
    },
    "work": {
        "upright": "目の前のことで、今日いちばん最初に手を伸ばせそうな小さな一歩は何ですか？",
        "reversed": "焦りをほどいて、今のやり方をひとつだけ見直すとしたらどこですか？",
    },
    "today": {
        "upright": "今日という一日の中で、少し大切に味わってみたい時間や気持ちは何ですか？",
        "reversed": "今日を穏やかに終えるために、予定や気負いをひとつ軽くできるところはありますか？",
    },
}


def compact_cards(cards):
    out = []
    for c in cards:
        item = {
            "id": c["id"],
            "name": c["name"],
            "nameEn": c["nameEn"],
            "image": c["image"],
        }
        for pos in ("upright", "reversed"):
            d = c[pos]
            item[pos] = {
                "keywords": d["keywords"],
                "meanings": {k: fill(d["meanings"][k]) for k, _, _ in TRIAL_THEMES},
                "advice": {k: fill(d["advice"][k]) for k, _, _ in TRIAL_THEMES},
            }
        out.append(item)
    return out


def build(cards):
    payload = {
        "themes": {k: {"label": label, "lead": lead} for k, label, lead in TRIAL_THEMES},
        "prompts": REFLECTION_PROMPTS,
        "cards": compact_cards(cards),
    }
    theme_buttons = "".join(
        f'<button type="button" class="trial-theme-btn{" is-selected" if idx == 0 else ""}" '
        f'data-theme="{k}" aria-pressed="{"true" if idx == 0 else "false"}">'
        f'<strong>{esc(label)}</strong><span>{esc(lead)}</span></button>'
        for idx, (k, label, lead) in enumerate(TRIAL_THEMES)
    )
    body = f'''
<section style="padding-top:30px">
  <div class="narrow">
    <p class="eyebrow">WEB ミニ体験</p>
    <h1 class="sec-title" style="font-size:34px">ブラウザで、今日の1枚を引いてみる</h1>
    <p class="sec-lead">いま気になっていることをひとつ選んで、カードを1枚だけ引いてみませんか。タロットを知らなくても、やさしい言葉とひとつの問いかけで気持ちを整理できます。</p>

    <div class="panel trial-box" id="trial-app" data-play-url="{PLAY_URL}">
      <div class="trial-step">
        <p class="eyebrow" style="margin:0 0 6px">STEP 1</p>
        <h2 style="font-size:20px;margin:0 0 12px">いま一番近いテーマを選ぶ</h2>
        <div class="trial-themes" role="group" aria-label="占うテーマ">{theme_buttons}</div>
      </div>

      <div class="trial-step" style="margin-top:26px">
        <p class="eyebrow" style="margin:0 0 6px">STEP 2</p>
        <h2 style="font-size:20px;margin:0 0 12px">深呼吸をして、1枚引く</h2>
        <div class="trial-stage" id="trial-stage">
          <div class="trial-deck-view" id="trial-deck-view">
            <div class="trial-card-back" aria-hidden="true">
              <div class="trial-back-inner">
                <div class="trial-back-moon" data-moon-now></div>
                <span>{APP}</span>
              </div>
            </div>
            <p class="muted small" id="trial-status" aria-live="polite" style="margin:14px 0 0">選択中のテーマ：<strong id="trial-selected-label">恋愛（あの人の気持ち）</strong></p>
            <div class="btn-row" style="justify-content:center;margin-top:16px">
              <button type="button" class="btn btn-primary" id="trial-draw-btn">{ICONS["star"]}カードを1枚引く</button>
            </div>
          </div>

          <div class="trial-result" id="trial-result" hidden aria-live="polite">
            <div class="trial-result-grid">
              <div class="trial-card-pic" id="trial-card-pic">
                <img id="trial-card-img" src="images/cards/major_17.webp" alt="" width="360" height="630">
              </div>
              <div class="trial-card-text">
                <p class="trial-meta-line"><span class="pos-tag" id="trial-pos-tag">正位置</span><span class="muted small" id="trial-theme-badge"></span></p>
                <h3 id="trial-card-name" style="font-size:26px;margin:8px 0 2px"></h3>
                <p class="muted small" id="trial-card-en" style="margin:0 0 10px;letter-spacing:.06em"></p>
                <p class="small" style="margin:0 0 14px"><strong class="gold">キーワード：</strong><span id="trial-keywords"></span></p>
                <div class="trial-reading">
                  <p class="eyebrow" style="margin:0 0 4px">1枚目の要点</p>
                  <p id="trial-meaning" style="margin:0 0 10px"></p>
                  <p class="muted small" id="trial-advice" style="margin:0"></p>
                </div>
              </div>
            </div>

            <div class="trial-prompt">
              <p class="eyebrow" style="margin:0 0 4px">立ち止まる問いかけ</p>
              <p id="trial-prompt-text" style="margin:0;font-family:var(--serif);font-size:19px"></p>
            </div>

            <div class="trial-cta-box">
              <p style="margin:0 0 6px;font-family:var(--serif);font-size:20px">この先の流れとアドバイスまで「3枚」で深く読む</p>
              <p class="muted small" style="margin:0 0 16px">アプリ「{APP}」では、質問への答えに合わせて今の状況・これからの流れ・アドバイスを対話のように読めます（無料・使い始めて7日間は広告なし・会員登録不要）。</p>
              <div class="btn-row" style="justify-content:center">
                <a class="btn btn-primary" href="{PLAY_URL}" target="_blank" rel="noopener">{ICONS["play"]}アプリで続きを読む（Google Play）</a>
                <a class="btn btn-ghost" id="trial-detail-link" href="cards/index.html">このカードの詳細ページを読む</a>
              </div>
            </div>

            <div class="center" style="margin-top:18px">
              <button type="button" class="trial-reset-btn" id="trial-reset-btn">別のテーマで引き直す</button>
              <p class="muted small" style="margin:8px 0 0">同じ問いを何度も引き直すより、まずはこの1枚を手がかりにしてみてください。</p>
            </div>
          </div>
        </div>
      </div>

      <p class="muted small center" style="margin:22px 0 0">選んだテーマや引いたカードはブラウザの中だけで処理し、外部へ送信しません。</p>
    </div>

    <div class="panel" style="margin-top:22px">
      <p class="muted small" style="margin:0">占いの結果は、日々の参考としてお楽しみください。健康・お金・法律などの大切な判断は、専門家にご相談ください。</p>
    </div>
  </div>
</section>
<script type="application/json" id="trial-cards-data">{json.dumps(payload, ensure_ascii=False)}</script>
<script src="assets/trial.js" defer></script>
'''
    ld = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": f"{APP} ブラウザ1枚引き体験",
        "applicationCategory": "LifestyleApplication",
        "operatingSystem": "All",
        "inLanguage": "ja",
        "url": BASE_URL + "trial.html",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
        "description": "登録不要・無料で試せるタロット1枚引きミニ体験。恋愛・人間関係・仕事・今日のヒントから選んで、今の気持ちを整える1枚を引けます。",
    }
    page(
        "trial.html",
        "ブラウザで1枚引き無料体験",
        "会員登録なし・無料で試せるタロット1枚引きミニ体験。恋愛・人間関係・仕事・今日のヒントから選び、1枚目の要点と内省の問いかけを受け取れます。",
        body,
        crumbs=[(None, "1枚引き体験")],
        jsonld=[ld],
        sticky=False,
    )
