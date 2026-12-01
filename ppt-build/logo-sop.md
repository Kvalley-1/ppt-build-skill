# Logo SOP

## Step 0: Decide Which Logos to Use (ask before encoding anything)

```
Logo decision:
- [ ] Q1: 這是自家公司的內部文件，或自家對外的公關／宣傳文件嗎？
       → 任一為是：只放自家公司 logo。前往「Your Logo Files」段。
- [ ] Q2: 這是要給客戶或合作夥伴的提案／簡報嗎？
       → 是：先問使用者「要放客戶／對象公司的 logo 嗎？我幫你找透明背景 PNG。」
              要 → 照下方「Client Logo」段處理，同一頁再放自家 logo
              不要 → 只放自家 logo
```

---

## Your Logo Files

本 skill 不附任何公司的 logo。先看 CLAUDE.md 有沒有記錄 logo 資料夾（例：「公司 logo 資料夾：<路徑>」）；沒有才問使用者 logo 檔放在哪個資料夾，不要猜路徑，並建議他把路徑記進 `~/.claude/CLAUDE.md`。建議準備這四種：

| File（建議命名） | Use when |
|------|----------|
| `logo-white.png` | Dark background slides |
| `logo-full.png` | Light background slides |
| `logo-mark.png` | Small corner mark (transparent bg) |
| `logo-mark-square.png` | Small square mark (white bg) |

Base path：CLAUDE.md 記錄或使用者提供的 logo 資料夾（下方指令以 `LOGO_DIR` 代稱）。

---

## Mandatory Steps (before writing any HTML)

```bash
LOGO_DIR="<你的 logo 資料夾>"   # 使用者提供的實際路徑
base64 -i "$LOGO_DIR/logo-white.png" -o /tmp/logo-white.b64
base64 -i "$LOGO_DIR/logo-full.png"  -o /tmp/logo-full.b64
```

Embed in HTML:
```html
<style>
  .brand-logo {
    background: url('data:image/png;base64,PASTE_B64_HERE') no-repeat center/contain;
    width: 8%; aspect-ratio: 3/1; position: absolute; /* aspect-ratio 依你 logo 實際長寬比調整 */
  }
</style>
<div class="brand-logo" style="top: 4%; right: 4%;"></div>
```

---

## Size Guidelines (16:9 canvas)

| Position | Width |
|----------|-------|
| Cover — main brand | 10–14% of slide width |
| Inner pages — corner mark | 5–7% |
| Sidebar mark | 8–10% of sidebar width |

---

## 內頁角落標：圖形標＋文字（選用做法）

內頁右下角的品牌標，可以用這組做法：透明底的圖形標（`logo-mark.png`）重新上色，後面接一段斜體文字（品牌名），整組用 CSS 掛在每一頁的 `.slide` 上，不用每頁手貼。

| 項目 | 數值 |
|---|---|
| 圖形標高度 | 44px（1280×720 畫布），圖形標頂端貼齊上緣，比文字高出一截 |
| 位置 | 右 42px、下 22px |
| 文字 | 斜體、粗體 700、28px、行高 54px、深色（用你的品牌主色） |
| 深色頁 | 文字改白色 |

實作（前提：`.slide` 是 `position: relative`）：

```python
def corner_mark_css(mark_path, word, mark_rgb, text_color):
    """mark_path：透明底圖形標 PNG；word：接在圖形標後面的文字；
    mark_rgb：圖形標重新上色的顏色 (R, G, B)；text_color：淺色頁的文字顏色"""
    import io, base64
    from PIL import Image as _I
    src = _I.open(mark_path).convert("RGBA")
    src = src.crop(src.getbbox()); w, h = src.size
    im = _I.new("RGBA", src.size, (*mark_rgb, 0)); im.putalpha(src.split()[3])
    im = im.resize((int(200 * w / h), 200), _I.LANCZOS)
    bio = io.BytesIO(); im.save(bio, "PNG"); b64 = base64.b64encode(bio.getvalue()).decode()
    kh = 44; kw = round(kh * w / h)
    return (f'<style>.slide::before{{content:"{word}";position:absolute;width:auto;height:{kh}px;right:42px;bottom:22px;padding-left:{kw-9}px;'
            f'background:url("data:image/png;base64,{b64}") left top/{kw}px {kh}px no-repeat;font-style:italic;font-weight:700;'
            f'font-size:28px;line-height:{kh+10}px;letter-spacing:.2px;color:{text_color};opacity:1}}.slide.dark::before{{color:#FFFFFF}}</style>')

# 用法（路徑、文字、顏色換成你自己的）：
# css = corner_mark_css(LOGO_DIR + "/logo-mark.png", "YourBrand", (0x1F, 0x3A, 0x5F), "#1F3A5F")
```

❌ 不用白底方塊版的小圖形標（`logo-mark-square.png`）當內頁角落標——太小、認不出是哪個品牌。

---

## Forbidden (major incident level)

- ❌ `[LOGO]`、`[公司 LOGO]` 或品牌縮寫文字當佔位
- ❌ Dashed border box placeholder
- ❌ CSS-drawn fake logo（例如色塊方框＋白色字母）
- ❌ AI-regenerated logo
- ❌ Relative path `<img src="../../assets/logo.png">`（PPT 端會裂圖，一律 base64）

## Only Acceptable "No Logo" Situation

- 使用者明確說「這版不放 logo」
- File not found → **告訴使用者並請他提供檔案**，never substitute placeholder

---

## Client Logo (agent proactively asks)

```
「需要放客戶 logo 嗎？我幫你找透明背景 PNG。」
```

Source priority:
1. Client official website footer / about page
2. Annual report PDF
3. Wikipedia
4. Google Images (last resort)

Quality check: transparent bg + sharp + ≥500px → save directly.
If opaque or blurry → remove.bg，或用 [prompts/chatgpt-logo-enhance.md](prompts/chatgpt-logo-enhance.md) 的 prompt 請使用者帶去 ChatGPT 修圖。

Store at：固定一個放客戶 logo 的資料夾，例如 `<你的素材資料夾>/clients/<客戶>/logo.png`（位置自訂，同一個客戶只存一處）。
