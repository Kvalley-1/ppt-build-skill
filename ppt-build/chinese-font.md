# Chinese Font Redesign Rules

English PPT templates are designed for Latin characters. Chinese requires different sizing.

## 🔴 如何在長任務中強制執行規則（不依賴記憶）

**根本解：把規則編進程式碼，不靠記憶遵守。**

### PPTX build script 必做

> PPTX 一律由 `tooling/html2pptx.py` 從 HTML 轉出，不手寫 build script（見 `workflow.md` Step 7）。下面這組常數是字級門檻的正本（qc.py 照這組數字檢查），HTML 階段就要符合；只有在改 qc.py 或轉檔器時才會用到這種寫法。

**Step 1：頂端聲明字體常數，全腳本只准引用常數，禁止寫裸數字**
```python
# ── FONT CONSTANTS (DO NOT CHANGE INLINE, CHANGE HERE ONLY) ──
FONT_COVER_TITLE  = 60   # pt
FONT_CHAPTER      = 52   # pt
FONT_SLIDE_TITLE  = 36   # pt  ← minimum 32pt
FONT_CONTENT      = 20   # pt  ← minimum 18pt
FONT_EYEBROW      = 10   # pt
FONT_TABLE_CELL   = 16   # pt  ← minimum 14pt
FONT_NOTE         = 12   # pt  ← only for footnotes/captions
FONT_BADGE        = 9    # pt
FONT_CN = 'Microsoft YaHei UI'  # 中文字體強制指定
```

**Step 2：build 完跑 qc.py（不要自己寫 validator）**
```bash
python3 ~/.claude/skills/ppt-build/qc.py <html> <pptx>
```

### HTML preview 必做

每個 `.slide` 必須有：
```css
font-family: 'Microsoft YaHei UI', 'PingFang TC', sans-serif;
```
生成後跑 `python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html>`（含 qc.py 字級字型檢查：標題≥32pt、內文≥18pt），只看它挑出的 `issues_pNN.png` 和 6 頁一張的拼板 `sheet_NN.png`，不逐頁看圖（見 `workflow.md` Step 5a）。

### 🔴 macOS HTML 預覽中文字重失真（不是 bug，不要重做）

**根本原因**：Microsoft YaHei UI 不是 macOS 系統字體。瀏覽器 fallback 到 PingFang TC，字重顯示比真實 PPTX 細。

| 環境 | 字體實際用 | 中文字重 |
|------|-----------|---------|
| HTML 預覽（macOS）| PingFang TC（fallback）| 偏細，不代表 PPTX |
| PPTX（PowerPoint）| Microsoft YaHei UI（真正指定）| 正確，粗體如預期 |

**鐵律**：
- ❌ 不要因「HTML 預覽中文偏細」就判定品檢失敗（看拼板 `sheet_NN.png` 時也一樣）
- ❌ 不要為了 HTML 視覺改成非 YaHei UI 字體
- ✅ **HTML 品檢 = 確認字「級」大小**（≥32pt/18pt）和版面位置（layout QC）
- ✅ **中文字「重」的最終確認 = 開 PPTX 在 PowerPoint**（HTML fallback 字重不準確，見上方說明）
- ✅ 兩者用途不同，都是 QC 流程的一部分，不互相取代

**`-webkit-text-stroke` 是 workaround，不是解法**：加 stroke 可讓 HTML 看起來更粗，但 PPTX 不受影響。若最終只交 PPTX、沒有人看 HTML 預覽，不需加 stroke。

---

## 🔴 強制規定（違反即重做）

1. **中文字體必須指定 Yahei UI**（Microsoft YaHei UI）。CSS/PPTX 皆適用。
   - CSS: `font-family: 'Microsoft YaHei UI', 'PingFang TC', sans-serif;`
   - PPTX (python-pptx): `run.font.name = 'Microsoft YaHei UI'`

2. **內頁標題字體最小 32pt，目標 36pt**。非遇排版困難不得低於 32pt。

3. **Content（內文、條列、說明文字）字體最小 18pt，目標 20pt**。
   - ❌ 絕對不接受 12–14pt 的內文（即使塞得進去）
   - 可讀標準：一般成年人看 16:9 投影片，坐在中後排，18pt 是最小可讀值

4. **表格遇到 content 過多時，優先選擇**：
   - 方案 A：拆分為兩頁（推薦）
   - 方案 B：字體下修至最低 14pt（僅限表格 cell）
   - ❌ 禁止：為塞表格內容把全頁字體壓到 11–12pt

5. **最終品檢必做**：HTML 產出後跑 `deck_check.py <html>`，PPTX 產出後跑 `deck_check.py <html> <pptx>`（兩者都含 qc.py 字級字型檢查），只看它挑出的 `issues_pNN.png` 與拼板 `sheet_NN.png`，全部通過再回報檢查結果，不得直接回報「完成」（見 `workflow.md` Step 5a／7a）。

## Why

- English words have spacing between them → visual weight is distributed
- Chinese characters are dense with no gaps → same pt size = much heavier, more crowded
- Chinese 88pt ≠ English 88pt in perceived weight

## Mandatory Adjustments When Using English Templates

Run this check immediately after workflow.md Step 4 (template selected and forked):

```
Checklist — Chinese font redesign:
- [ ] 字體：全頁指定 Yahei UI
- [ ] Slide title (inner pages): 32–36pt（minimum 32pt）
- [ ] Content / body text: 18–20pt（minimum 18pt）
- [ ] Chapter cover title: 56–72pt
- [ ] line-height: increased for all body text
- [ ] letter-spacing: halved for Chinese headings
- [ ] Bullet line-height: increased
- [ ] `deck_check.py <html>` 全部通過（字級由 qc.py 判斷）
```

## Size Reference

| Element | English template default | Chinese must-change to | Why |
|---------|--------------------------|------------------------|-----|
| Cover main title | 88pt | 78–88pt OK (special case) | 封面字少，可例外放大 |
| Chapter cover title | 88pt | 56–72pt | Repeated use, no need to overwhelm |
| Inner page title | 44pt | **32–36pt（min 32pt）** | Dense characters; 32pt 為下限 |
| Body / content text | 18pt | **18–20pt（min 18pt）** | Readability at distance; 18pt 為下限 |
| Table cell text | 14pt | **14–16pt（absolute min for tables）** | Split page preferred over shrinking |
| Chapter eyebrow letter-spacing | 0.15–0.2em | 0.05–0.1em (Chinese) / keep (English eyebrow) | Wide tracking breaks Chinese characters |
| Body line-height | 1.3–1.4 | 1.55–1.7 | Dense chars need breathing room |
| Bullet line-height | 1.5 | 1.7–1.8 | Same reason |
| Table row height | 1.4 | 1.6–1.7 | Same reason |

## Cover Title Special Rules

| Char count | Max size |
|------------|----------|
| ≤8 chars | 6.5rem (≈78pt) |
| 9–15 chars | 5.5rem (≈66pt) |
| ≥16 chars | 4.5rem (≈54pt) + forced `<br>` line break |

Use `clamp()` for viewport scaling. For extreme char counts, adjust manually.

## Line Break Rule

**Always use `<br>` to control Chinese title line breaks.** Never rely on browser auto-wrap.

❌ Bad: `你的價值在判斷和決策不在執行` (browser breaks at wrong point)
✅ Good: `你的價值在<br>判斷和決策，<br>不在執行。`

## Per-Page Size Modifier

使用者說「這頁放大 20%」或「這頁太擠」時：

Add class modifier to that page's `.slide` only:
```css
/* At end of CSS — overrides base rules for specific slides only */
.slide.boost-20 { font-size: calc(var(--base-font) * 1.2); }
.slide.boost-30 { font-size: calc(var(--base-font) * 1.3); }
.slide.shrink-15 { font-size: calc(var(--base-font) * 0.85); }
```

❌ Never modify global base rules to fix one page — it affects all pages.

## When to Skip This File

- 純英文簡報（使用者明確說要英文版）
- Mixed Chinese/English but English dominates (60%+)
- Any other case → **apply these rules by default**
