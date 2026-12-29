# ブラウザ1枚引きミニ体験ページ（B-1a：アプリ改修ゼロ・静的HTML+JS完結）
import json
from common import APP, BASE_URL, ICONS, PLAY_URL, esc, fill, page

TRIAL_THEMES = [
    ("love", "恋愛（あの人の気持ち・連絡）", "あの人の気持ちや連絡を待つ時間、今の恋の距離感を落ち着いて見つめます。"),
    ("relationships", "人間関係（職場・誰にも言えない悩み）", "職場や身近な人との関わりで誰にも言えないモヤモヤを、1枚で整理します。"),
    ("work", "仕事（決断・進め方・二択の迷い）", "仕事の決断や進め方、二択で迷ったときの視点を静かに確かめます。"),
    ("today", "今日のヒント（モヤモヤ整理・1日の流れ）", "なんとなくモヤモヤする日や朝に、今日をどう過ごすかのヒントを受け取ります。"),
]

TRIAL_FAQ = [
    ("会員登録やメールアドレスなしで、ブラウザから今すぐ1枚引きできますか？",
     "はい、登録もログインも必要ありません。このページを開いたままブラウザ上で、78枚から1枚引き（ワンオラクル）を無料で試せます。"),
    ("恋愛（あの人の気持ち・連絡）や仕事の決断、二択の迷いも試せますか？",
     "はい。いま気になるテーマを4つから選び、1枚目の要点と「立ち止まる問いかけ」を受け取れます。具体的な二択（二者択一スプレッド）や48問の質問から3枚で整理したいときは、アプリ版をご利用いただけます。"),
    ("誰にも知られずに使いたいのですが、履歴や相談内容は外に送られますか？",
     "この体験ページで選んだテーマや引いたカードはブラウザの中だけで処理し、外部へ送信しません。アプリ版でも会員登録はなく、相手のお名前や占いの履歴はスマートフォンの端末内だけに保存されます。"),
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
    faq_items = "".join(
        f'<details><summary>{esc(q)}</summary><div class="a"><p>{esc(a)}</p></div></details>'
        for q, a in TRIAL_FAQ
    )
    body = f'''
<section style="padding-top:30px">
  <div class="narrow">
    <p class="eyebrow">WEB ミニ体験（登録不要・ブラウザ完結）</p>
    <h1 class="sec-title" style="font-size:34px">登録不要・ブラウザで今すぐ、今日の1枚引き</h1>
    <p class="sec-lead">会員登録やメールアドレスの入力なしで、78枚からワンオラクル（1枚引き）を無料で試せます。恋愛（あの人の気持ち・連絡）や仕事の決断、二択や誰にも言えないモヤモヤを、やさしい言葉とひとつの問いかけで整理してみませんか。</p>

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
            <p class="muted small" id="trial-status" aria-live="polite" style="margin:14px 0 0">選択中のテーマ：<strong id="trial-selected-label">恋愛（あの人の気持ち・連絡）</strong></p>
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
              <p style="margin:0 0 6px;font-family:var(--serif);font-size:20px">二択や今の悩みに合わせて「3枚」でさらに深く整理する</p>
              <p class="muted small" style="margin:0 0 16px">アプリ「{APP}」では、48問・131通りの質問への答えに合わせて1枚引き・スリーカード・二者択一から占い方を自動で選びます。誰にも見られず記録を残せる端末内保存（ログイン不要・相手の名前も外部送信なし・月齢アイコン付き・使い始めて7日間は広告なし）です。</p>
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

    <div class="faq" style="margin-top:34px">
      <p class="eyebrow">よくある質問</p>
      <h2 style="margin-top:0">1枚引き体験について</h2>
      {faq_items}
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
        "description": "会員登録・メール不要で今すぐ引けるタロット1枚引き（ワンオラクル）無料体験。恋愛（あの人の気持ち・連絡）・人間関係・仕事（決断・二択）・モヤモヤの整理に対応。",
    }
    faq_jsonld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in TRIAL_FAQ
        ],
    }
    page(
        "trial.html",
        "タロット1枚引き無料体験（登録不要・ブラウザですぐ引ける）",
        "会員登録・メール不要。ブラウザ上で78枚から今すぐ1枚引けるタロット無料体験（ワンオラクル）。恋愛（あの人の気持ち・連絡）・人間関係・仕事・二択やモヤモヤの整理に、1枚目の要点と内省の問いかけを返します。",
        body,
        crumbs=[(None, "1枚引き体験")],
        jsonld=[ld, faq_jsonld],
        sticky=False,
    )
