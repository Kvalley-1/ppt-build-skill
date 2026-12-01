# PPT Build — Workflows

## 🔴 Route 判斷（任何 PPT 任務第一步，先判斷再選路）

三條路，**Rebuild Route 判斷永遠最先做**：

1. **偵測是否命中 Rebuild Route**（任一命中就走這條，不進 Standard/Fast Track）：
   - 專案資料夾內的 `<專案資料夾>/ppt-build/` 已有這個案子的 HTML 或 PPTX 產出
   - `~/Downloads/` 或你的雲端同步資料夾（例如 OneDrive 的本機同步夾）已有相同或近似檔名的 .pptx
2. 沒命中 → 依急迫程度選 **Standard Flow** 或 **Fast Track**（見下方觸發詞）

## Rebuild Route Checklist

**貼進 response 的第一件事。不貼不能動。**

```
PPT Build Progress — Rebuild Route:
- [ ] Step 0: 命中偵測（專案內已有 HTML/PPTX 產出，或 Downloads／雲端同步夾已有同名/近似 .pptx）
- [ ] Step 1: ✋ STOP — 問使用者：「這份已有交付/在你手上，要我 (a) 只做一頁新檔給你自己貼，
      還是 (b) 整份重新 build（會蓋掉你手動編輯的內容）？」
- [ ] Step 2a（選 a，預設）: 生成獨立新檔 <案>_補充.pptx，不碰原檔
- [ ] Step 2b（選 b，且使用者明確講「整份重新產生／重新build／作廢重來」才能選）: 轉進 Standard/Fast Track 正常重建
```

**🔴 任何要把 PPT 內容/版面拿給使用者看的動作，都視為交付動作，一律套用 Rule 0（Delivery format = .pptx only）**——過程中想讓使用者看一眼版面，用截圖代替真檔案 = 違反本規則，截圖只能自己內部核對用。

---

## Standard Flow Checklist

**貼進 response 的第一件事。不貼不能動。**

```
PPT Build Progress — Standard Flow:
- [ ] Step 0: base64 encode 你公司的 logo（路徑由使用者提供；MUST complete before writing any HTML）
- [ ] Step 0a: 真 logo 鐵律 — 深底用反白版 logo / 淺底用全彩版 logo，一律 base64 <img>
      （模板 demo 裡的 logo 位置都只是佔位：`LOGO` 文字、CSS 畫的字母方塊之類，抄版型時一律換掉）
- [ ] Step 1: Read source md → write ppt-plan.md（章節大綱，維持輕量，只列標題順序）
- [ ] Step 1.5: 🔴 讀 design-refs/slide-design.md §二節奏手法 → 回到 **同一份 ppt-plan.md** 補「內容規劃」表：逐頁列來源／萃取模式（全文/摘要/金句）／視覺情緒建議（含建議照片尺寸或指名節奏手法）——使用者說 skip/趕/快 才能跳過不填這段
- [ ] Step 2: ✋ STOP — 使用者審 ppt-plan.md 一份檔案（章節大綱＋內容規劃表都在裡面），wait for OK
- [ ] Step 3: Split content into chapters/ files
- [ ] Step 3.5: Read design-refs/slide-design.md — 簡報美感標準（單張版面密度/配色/字級，動版面前必讀）
- [ ] Step 4: Check core-layouts → list 1-3 candidate templates with reasoning
- [ ] Step 4a: ✋ STOP — 使用者 selects template, wait for OK before any design work
- [ ] Step 4b: 🔴 render 模板 demo → Read PNG — 親眼看這套版型長什麼樣、每個 layout 裝得下多少
      （不准只讀 README 的風格描述就開始排版）
- [ ] Step 5: Full HTML preview → ~/Downloads/<案>_HTML預覽.html
- [ ] Step 5a: python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html>
      → 看它挑出的 issues_pNN.png ＋ 拼板 sheet_NN.png（不逐頁看）
- [ ] Step 5b: FAIL（含 qc.py 字級）→ 回 Step 5 改 HTML，不准往下。全部通過才進 Step 6
- [ ] Step 6: ✋ STOP — 使用者 reviews HTML
- [ ] Step 7: python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py <html> ~/Downloads/<新檔名>.pptx
      🔴 禁止手寫任何轉換程式
- [ ] Step 7a: python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html> <pptx> → 全部通過
- [ ] Step 8: ✋ STOP — 回報 deck_check 結果（問題頁怎麼處理的）＋ 拼板看過的整體印象，等使用者確認才算完成
      （禁止自行宣告「完成了」）
```

Steps marked ✋ STOP = hard gates. Do not proceed until the user responds.

### 🔴 保持懷疑（全流程適用，不是某一步）

任何一步遇到下列狀況 → **停下來問一句，不准自己假設往下做**：
- 來源內容看不懂、缺章節、前後矛盾
- 客戶背景／對象／場合不明，影響版型或用詞
- 使用者的指示與本 skill 的規則衝突
- 內容性質與選定版型明顯不搭
- 任何「我猜他應該是要…」的念頭

問法：一句話講清楚卡在哪 + 給你的判斷，不要列選項讓使用者選。

**🔴 QC 必須在使用者看之前（Step 5a/5b 在 Step 6 之前，不可對調）**：把 QC 排在最後 = 保證使用者是第一個看到醜東西的人；而且那時 PPTX 已經建好，Rule 7 又禁止重建覆蓋，等於連補救路徑都沒有。

---

## Fast Track Checklist

### 🔴 觸發詞（使用者說任一個就自動走這條，不要問）
**急 / 趕 / 快 / 明天要 / 等下要用 / 先給我看 / 馬上**

觸發後第一句回他：「走快速通道：大綱和版型一次確認（企業培訓或顧問提案直接用 Step 4 的預設版型——core-layouts/README.md 標註「自家品牌」的那套，沒有就用 `sap-joule-workshop-guide`；其他情況列 1–3 個候選讓你選），風險是版型可能不合預期。要改走標準流程就說。」
**唯一不准砍的是 render 檢查**——砍掉等於醜東西直接送到使用者手上。

**貼進 response 的第一件事。不貼不能動。**

```
PPT Build Progress — Fast Track:
- [ ] Step 0: base64 encode 你公司的 logo（真 base64，禁 CSS 假 logo／文字佔位）+ Read design-refs/slide-design.md
- [ ] Step 1: Chapter outline（**每章一句內容摘要＋標出金句原文**，不是只有標題）+ list 1-3 template candidates（命中 Step 4 預設版型的情況直接列它）→ ✋ STOP — 使用者 selects template + OK outline
- [ ] Step 3: Full HTML preview → ~/Downloads/<案>_HTML預覽.html
- [ ] Step 3a: python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html> → 看問題頁＋拼板
- [ ] Step 3b: FAIL（含 qc.py 字級）→ 回 Step 3 改 HTML，不准往下。全部通過才進 Step 4
- [ ] Step 4: python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py <html> ~/Downloads/<新檔名>.pptx
- [ ] Step 4a: python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html> <pptx> → 全部通過
- [ ] Step 5: ✋ STOP — 回報 deck_check 結果，等使用者確認才算完成
```

快速通道一樣不准跳過 deck_check（Step 3a／4a）——快的是流程步數，不是把關。

⚠️ Warn the user upfront: "快速通道風險：字體可能跑、版型可能不一致、出錯要重做整份。確定？"

---

## Step Details

### Step 0: Logo (always first)

Before writing any HTML, 先看 CLAUDE.md 有沒有記錄 logo 資料夾（例：「公司 logo 資料夾：<路徑>」）；沒有才問使用者 logo 檔放在哪裡，並建議他記進 `~/.claude/CLAUDE.md`，下次就不用再問。Then run:
```bash
LOGO_DIR="<你公司 logo 所在資料夾>"   # CLAUDE.md 記錄的路徑，或使用者提供
base64 -i "$LOGO_DIR/<反白版 logo>.png" -o /tmp/logo-white.b64
base64 -i "$LOGO_DIR/<全彩版 logo>.png" -o /tmp/logo-full.b64
```

Deep background slides → 反白版（白色）logo. Light background → 全彩版 logo.
找不到 logo 檔 → 問使用者要檔案，不准用佔位代替。
See [logo-sop.md](logo-sop.md) for full rules.

### Step 0a: 真 logo 鐵律（禁 CSS 假 logo）

每一個 logo 都必須是 base64 `<img>`，保持原圖比例，不准拉伸變形。core-layouts demo 裡的 logo 位置（`LOGO` 文字佔位、CSS 畫的字母方塊之類）**只是佔位，抄版型時必須刪掉換成真 logo**。

HTML 產出後強制複驗，命中即為 FAIL：
```bash
F=~/Downloads/<案>_HTML預覽.html
# ① class/id 含 logo 或 brand-slot 的元素裡的大寫 LOGO 佔位（demo 的 logo-slot、brand-slot 都是這種）
grep -n -E '<[^<>]*(class|id)="[^"]*([Ll][Oo][Gg][Oo]|brand-slot)[^"]*"[^<>]*>[^<]{0,12}LOGO[[:space:]]*<' "$F"
# ② [LOGO]、[公司 LOGO] 這類括號佔位（前面緊接英數字的 icons[logo] 是程式碼，不算）
grep -n -i -E '(^|[^][:alnum:]_$)])\[[^][<>{};]{0,20}LOGO\]' "$F"
```
兩行都 0 命中 + Step 5a 的拼板目視確認 logo 長對 = PASS（`deck_check.py` 也會跑 qc.py 的假 logo 硬鎖，比對式相同）。品牌規範簡報裡的正常標題（例：`<h2>Logo 使用規範</h2>`、`<td>公司 Logo</td>`）不會被當成假 logo。

### Step 1: ppt-plan.md

**Files (3-way split — never mix)**：還是 3 份檔案，**不另開 content-plan.md**（原則：內容規劃併進 ppt-plan.md 本身，沒必要兩份）。

| File | Location | Owner | Purpose |
|------|----------|-------|---------|
| Source content md | `<專案資料夾>/<案名>.md`（可能不只一份，例如教案.md） | 使用者 | Original knowledge — agent never edits |
| ppt-plan.md | `<專案資料夾>/ppt-build/<案>-ppt-plan.md` | Agent | 章節大綱 ＋ **逐頁內容規劃**（Step 1.5 填）＋ 分頁配置/版型（Step 4 填）|
| chapters/ | `<專案資料夾>/ppt-build/chapters/` | Agent | Per-page execution files |

**Initial ppt-plan.md structure**:
```markdown
# <案> PPT 製作規劃

## 來源
- 原始內容：[../<案名>.md](../<案名>.md)
- 模板：（Step 4 後填）
- 預期張數：NN

## 章節大綱（Step 1）
1. 封面
2. ...

## 內容規劃（Step 1.5 填，Step 2 核准前必填——見下方欄位規格）
| 頁碼/章節 | 來源 | 萃取模式 | 視覺/情緒建議 |
|---|---|---|---|
| 1 封面 | ... | ... | ... |

## 分頁配置（Step 4 後填，模板選定才知道版型對應）
（待填）
```

### Step 1.5: 🔴 內容規劃（取代舊版「Visual Stop Page Audit」）

原則：不管是教材還是 PPT，分好章節之後，要先寫好專門的內容規劃、給使用者看過，才去做 HTML——**規劃這件事是專門的，但寫在 ppt-plan.md 裡面，不用為此另開一個檔**。

Step 1 章節大綱定案後，回到同一份 ppt-plan.md，補上「內容規劃」表格，**針對大綱裡每一頁**（不是只挑 1-3 個重點頁，是全部）逐列填：

| 欄位 | 內容 |
|---|---|
| **來源** | 從哪份來源 md 的哪一段萃取（例：`教案.md §3 開場`），標清楚出處，不是憑空生內容 |
| **萃取模式** | **全文 / 摘要 / 金句**，三選一，選了要講為什麼（例：這頁是收尾金句，只取原文一句逐字稿；那頁是背景說明，用摘要不用全文）|
| **視覺／情緒建議** | 要不要放照片、建議尺寸與比例（例：「建議 1920×1080 滿版照片，當這一段的情緒控制點」），或指名用 `slide-design.md` §二哪個節奏手法（巨大孤立數字／同句連續兩頁／照片連續多頁放慢節奏／感性穿插理性…），沒有特殊視覺處理就寫「無」|

填這張表前先讀過 `design-refs/slide-design.md` §二（節奏手法正本，含「四個節奏手法」）——**節奏手法的判斷點在這裡，不是在 Step 3.5**。Step 3.5 之後仍然要讀 `slide-design.md`，但讀的是單張版面密度/配色/字級那些規則，跟這裡的節奏規劃是兩件事。

**填完 → 給使用者看這份 ppt-plan.md（含內容規劃表），等他看過再進 Step 2。**

**🔴 Fast Pass（使用者明確不想看才走這條）**：使用者說「不用給我看」「skip」「直接做」，或本來就命中 Fast Track 觸發詞（急/趕/快/明天要/先給我看/馬上）→ **內容規劃表不用填**，直接照 Fast Track 走（章節大綱 → 模板 → HTML）。這是唯一允許跳過的方式，不能自己判斷「應該不用給他看」就跳。

### Step 2: ✋ Hard gate — wait for the user's review

**Standard Flow 這關審 ppt-plan.md 一份檔案，但要審完整份**：章節大綱**加上**內容規劃表。使用者沒看過每一頁要放什麼內容、金句是哪句、哪裡要放情緒照片之前，不算通過這關。（Fast Track 沒有內容規劃表，這關只審章節大綱＋模板，維持原樣。）

### Step 3: Split into chapters/

One file per page: `chapters/01-cover.md`, `chapters/02-xxx.md` …
Do not skip pages. Do not merge content between pages.

### Step 3.5: Read design-refs/slide-design.md（動版面前必讀，鐵律）

```bash
cat ~/.claude/skills/ppt-build/design-refs/slide-design.md
```

**這是本 skill 的簡報美感標準**，也是「字級合規但還是醜」的唯一解藥。碰版型、密度、配色、字級對比之前必須先讀，重點：
- 一張投影片**一個概念**，一個概念**不超過 3 個重點**
- 連續高密度頁面後**一定接一頁「輕」的**（空／大數字／金句）作為視覺休止符
- 極端字級對比 > 普通層次；一份簡報不超過 5 色；金色只用在 5 種位置
- 照片要嘛滿版要嘛不放，不縮小放中間
- 檔末「十、設計檢查清單」13 項 = Step 5a 目視 QC 的補充判準

同資料夾另有 `apple-ppt-design-system.md`、`ppt-teaching-rhythm.md`（教學節奏）、`flowchart-visual-preference.md`（流程圖偏好），依任務性質選讀。

### Step 4: Template candidates → ✋ STOP (user picks)

```bash
LAYOUTS="$HOME/.claude/skills/ppt-build/core-layouts"
cat "$LAYOUTS/README.md"
cat "$HOME/.claude/skills/ppt-build/extended-layouts/INDEX.md"
```

同時看 `extended-layouts/INDEX.md` 有沒有已升格的版型可用（用到時把它的 `.css` 貼進 HTML 的 `<style>`）。

**🔴 企業客戶培訓 / 諮詢 / AI 導入提案 → 用 `core-layouts/README.md` 模板一覽裡標註「自家品牌｜企業培訓／顧問提案預設」的那套（入庫時照 [template-entry-sop.md](template-entry-sop.md) Step 8 加註），跳過版型詢問；沒有任何一套有這個標註 → 預設用 `sap-joule-workshop-guide`（16:9、淨白專業、已通過 G1–G5 排版驗收）**，除非使用者明確說換版型。

**其他情況**：Read README.md selection guide. List 1–3 candidate templates (name + one-line reason each) and ask the user to pick. **禁止自行決定版型**。Wait for the user's selection before doing any design work.

Fork confirmed template to `<專案資料夾>/ppt-build/template-html/`.

**視覺設計決策的把關材料 = Step 3.5 的 `design-refs/slide-design.md`（鐵律，必讀）。**

`ui-ux-pro-max` = **選用工具，不是必經關卡**。它是 web/mobile 設計資料庫（React / Vue / SwiftUI / landing page），全檔對 `slide` / `ppt` / `16:9` 零覆蓋，對投影片版面幫助有限；且它產出的配色 token / 字體 token 會被 Rule 0（CSS 照抄 core-layouts，不准重寫）與 [chinese-font.md](chinese-font.md) 寫死的字級直接排除。要用可以，但**不得取代 design-refs，也不得拿它當「已做視覺把關」的交代**。

**Fill in ppt-plan.md「分頁配置」section** — every page must be mapped, no exceptions.

Version control inside the same file (prepend new version, never open new file):
```markdown
### v2 (YYYY-MM-DD HH:MM) — ✅ current
...
### v1 (YYYY-MM-DD HH:MM) — history
...
```

### Step 4b: render 模板 demo（版型選定後、寫 HTML 之前）

**不准只讀 README 的風格描述就開始排版。** 版型選定後先把該套 demo render 出來親眼看：

```bash
L="$HOME/.claude/skills/ppt-build/core-layouts"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --hide-scrollbars \
  --window-size=1280,20000 --screenshot=/tmp/tpl.png \
  --virtual-time-budget=3000 "file://$L/<template>/template-html/all-layouts-demo.html"
```
Read /tmp/tpl.png → 看清楚有哪些 layout、每個裝得下多少、哪幾個適合手上的內容。

> 舊的「內容量 vs 版面 OVER/FIT/UNDER 標記」已移除：那是事前估算，估不準（同樣 5 條、每條字數不同結果就不同），而且要為每套模板維護大量容量數字、模板一改就過期。**Step 5a 的 render 是確定的，用它就夠。**

### Step 5: HTML Preview

**Output**: `~/Downloads/<案>_HTML預覽.html` — single self-contained file.

| ✅ Required | ❌ Forbidden |
|------------|-------------|
| All CSS inline in `<style>` | External .css references |
| All images as base64 `data:image/...` | Relative path `<img src="...">` |
| System fonts: `system-ui, -apple-system` | CDN Google Fonts |
| All pages in one .html (scroll to view) | Folder with multiple .html files |
| Zero external dependencies | Any `<link href="http...">` |

CSS must be **copied from** `core-layouts/<template>/template-html/all-layouts-demo.html` — never rewritten from scratch.

After generating, confirm Chinese font sizes comply with [chinese-font.md](chinese-font.md).

#### 🔴 改既有 HTML 的三條安全規則（事故成文）

投影片 HTML 動輒 3–4 MB（圖片都 base64 在檔案裡），用錯寫法會讓 python 空轉整夜：

| 規則 | 怎麼做 |
|---|---|
| **不要用跨多行、巢狀的正規表示式改 HTML** | ❌ `re.compile(r'<tbody>\n(?:.*\n)*?</tbody>', re.S)` 這種「迴圈包迴圈」，一旦比對失敗就是指數級回溯（實測：200 行假資料就跑不完，3.5 MB 檔案等於永不結束）<br>✅ 用字串定位切片：`i = c.index('起點標記'); j = c.index('終點標記', i); c = c[:i] + 新內容 + c[j:]`；要逐行處理就 `splitlines()` 掃一遍 |
| **跑 python／node 腳本一律加逾時保護** | Mac 沒有 `timeout` 指令，用內建的 perl：`perl -e 'alarm 60; exec @ARGV' python3 - <<'EOF'`（node 同理：`perl -e 'alarm 60; exec @ARGV' node x.js`）。逾時會被強制結束（退出碼 142），卡住最多燒一分鐘，不會燒一整夜 |
| **殺程序用 PID，不要用模糊字串** | `pkill -f "python3"` 抓不到 heredoc 跑起來的程序（它的名字是 `Python.app/.../Python`）。正確：`ps -Ao pid,pcpu,etime,args -r \| head` 找出 PID → `kill <PID>` → 再 `ps -p <PID>` 確認真的沒了 |

> **實例**：曾有 agent 用巢狀正規改 3.5 MB 的 HTML → python 100% CPU；兩分鐘後下 `pkill -f python3` 以為殺掉了（實際沒抓到）→ 該程序變成孤兒，滿載空轉將近 10 小時，電腦一路發熱到早上。

### Step 5a: 自動檢查 — `deck_check.py <html>`（取代逐頁看圖）

**🔴 `Read HTML` 不是 QC。** 留白、爆框、重疊、假 logo 全都是「算出來才知道」的，讀 CSS 數字看不出來。

```bash
python3 ~/.claude/skills/ppt-build/tooling/deck_check.py ~/Downloads/<案>_HTML預覽.html
```

**程式判斷（不用眼睛）**——每頁列 ✓／❌ 與原因：
| 檢查 | 怎麼判斷 |
|---|---|
| 文字超出所在色塊／卡片 | 逐行量文字框，比對最近一個有底色或框線的外框 |
| 文字超出投影片 | 同上，比對投影片邊界 |
| 內容被裁掉 | overflow 隱藏且內容高度大於框高 |
| 兩段文字互壓 | 不同元素的文字行框交疊超過 25% |
| 字級／字型／假 logo／圖片沒 base64 | 直接跑 qc.py（HTML 版）|

**agent 只需要看兩種圖**：
1. `issues_pNN.png`——被挑出來的問題頁（逐張看、逐張修）
2. `sheet_NN.png`——6 頁一張的拼板（42 頁 = 7 張），用來看程式判斷不了的事：
   - [ ] **留白**：沒有上半塞滿、下半整片空白
   - [ ] **假 logo**：logo 是你公司的真 logo 圖檔（比例正確、沒變形），不是 CSS 畫的方塊或 `LOGO` 文字佔位
   - [ ] 對照 `design-refs/slide-design.md` §十 設計檢查清單（一頁一概念、≤3 重點、高密度頁後有輕頁）

🔴 **字級不合規一定在這一步修掉**。以前 HTML 用 px 當 pt 寫（1280 寬的投影片寫 18px＝實際 13.5pt），到 PPTX 才把字放大到 18pt → 字變大就爆框 → 一輪輪手修。實務上查過的兩份大型提案都是這樣。

### Step 5b: FAIL → 回 Step 5 重排，不准往下

任何一頁 FAIL → **回 Step 5 改 HTML → 重跑 deck_check**，直到全部通過才能進 Step 6。

**禁止**：帶著已知問題進 Step 6（= 讓使用者當第一個看到醜東西的人）、把問題寫在回報裡當作「已揭露」就往下走、或先建 PPTX 再說（PPTX 一旦交出去，Rule 7 就禁止重建覆蓋，等於沒有補救路徑）。

**唯一例外（不放 logo）**：使用者明確說「這版不放 logo」（[logo-sop.md](logo-sop.md) 允許的情況）時，qc.py「沒有任何 base64 圖片」這一條是唯一可以留著的 violation，其他項目照樣要修到通過；Step 8 回報時要註明這一條是因為不放 logo 而保留。快速通道的 Step 3b 同樣適用。

### Step 6: ✋ Hard gate — wait for the user's HTML review

### Step 7: HTML → PPTX — `html2pptx.py`（唯一做法）

```bash
python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py ~/Downloads/<案>_HTML預覽.html ~/Downloads/<新檔名>.pptx
python3 ~/.claude/skills/ppt-build/tooling/deck_check.py ~/Downloads/<案>_HTML預覽.html ~/Downloads/<新檔名>.pptx
```

🔴 **禁止手寫任何 HTML→PPTX 轉換程式**（python-pptx、pptxgenjs 都一樣禁）。使用者審過的 HTML 就是版面正本，轉檔器用 Chrome 讀出每個框、每一行字的真實位置，照抄進 pptxgenjs：

| HTML 裡的東西 | PPT 裡變成 | 能不能改 |
|---|---|---|
| 文字 | 原生文字框，照瀏覽器的換行位置斷行 | ✅ 可改字 |
| 底色、框線、圓角、陰影 | 原生色塊 | ✅ |
| 合併邊框的表格 | 原生表格 | ✅ |
| 列與列有間距的「卡片式表格」 | 色塊＋文字框 | ✅ |
| 漸層、SVG、照片裁切、旋轉 | 只把「那塊裝飾」截成透明圖，字不截 | 圖片 |

**轉檔器會做、agent 不用管的事**：字型統一 Microsoft YaHei UI（細體自動用 YaHei UI Light）、PPT 行距位置校正、半透明文字換成等效實心色、同一行中間夾標籤時分框。

**輸出檔已存在 → 轉檔器直接拒絕**。一律產新檔名；只有使用者明說「我要重生」才能加 `REGEN=1`。

**deck_check.py `<html>` `<pptx>` 檢查**（全部通過才能進 Step 8）：
| 檢查 | 說明 |
|---|---|
| 頁數一致 | HTML 幾頁、PPTX 就幾頁 |
| PPT 跟 HTML 版面差異 | 比對兩邊的字與框線輪廓（容許 6px 內偏移），超過 5% 挑出來 |
| 文字超出投影片、文字互壓 | 從 PPT 轉出的 PDF 讀每行字的位置判斷 |
| qc.py 字級／字型 | 標題 ≥32pt、內文 ≥18pt、表格 ≥14pt |

⚠️ 檢查用 LibreOffice 轉圖時，會自動關掉它「中文緊鄰英數字自動加空隙」的預設（PowerPoint 沒有這個行為，不關會把中英混排誤判成變寬）。

**問題頁怎麼修**：
- 字級不合規 → 回 HTML 改字級（Step 5），重跑 Step 5a → 7。**不准在 PPT 端把字放大**。
- HTML 本身就壓字／超框 → 回 HTML 修（應該在 Step 5a 就被擋下）。
- PPT 跟 HTML 不一致、HTML 本身沒問題 → 轉檔器的 bug，回報 skill 維護者（附 `issues_pNN.png`），不要自己寫程式繞過。

已知限制：
- 位置校正依 LibreOffice 實測（誤差 ±2px），PowerPoint 實機尚未比對。
- `counter()` 這類 CSS 自動編號的偽元素無法轉，會列在提醒裡。
- 有旋轉／變形的元素連字一起轉成圖（會列提醒）。

### Step 8: ✋ 最終回報（不得自行宣告完成）

一次回報三件事給使用者：
1. **deck_check 結果** — HTML 階段挑出哪幾頁、怎麼修的；PPTX 階段是否全部通過
2. **版面處置** — 哪幾頁爆框拆過、哪幾頁太空撐過（用了什麼手法）
3. **qc.py 字級字型** — 0 violations（deck_check 已含；不放 logo 的例外見 Step 5b）

**等使用者確認才算完成。禁止自己說「完成了」。**

---

## Iron Rules

### Rule 0: Output format + CSS source

| Item | Rule |
|------|------|
| Delivery format | Always `.pptx` (pptxgenjs). Never PDF or HTML as final output |
| HTML CSS source | Copy from `core-layouts/<template>/template-html/all-layouts-demo.html` — never rewrite |
| 改既有 HTML | 字串定位切片，不用跨行巢狀正規；腳本加逾時保護（perl alarm，寫法見 Step 5）；殺程序用 PID（見 Step 5 §改既有 HTML 的三條安全規則）|

### Rule 1: Content first, format last

No skipping to layout without chapter outline + content md approved by the user.

### Rule 1.5: Source md is read-only

| ❌ Forbidden | ✅ Allowed |
|------------|----------|
| Merge bullets into paragraphs | Split 1 page into 2 pages |
| Delete "too dense" items | Add chapter cover pages |
| Rewrite quotes or case studies | Add transition/impact pages |
| Simplify table columns | Add closing CTA |

If a page is too full → split pages. Never delete content. Never ask to shorten without explicit user approval.

### Rule 2: Story first, template is a library

Template has 5 layouts but story needs 8 → 設計 3 個新 layout，依 `design-refs/slide-design.md` 的版型原則（Type A–J）延伸，CSS 仍照 Rule 0 從 core-layouts demo 抄。新 layout 記錄在 **ppt-plan.md「分頁配置」**。

### Rule 6: QC 順序與方法

| QC 類型 | 工具 | 時機 |
|---------|------|------|
| 爆框／重疊／超出投影片／字級字型（程式判斷） | `deck_check.py <html>` | **Step 5a，在使用者看之前**；FAIL 回 Step 5 |
| 留白／假 logo／整體美感（人判斷） | 看 `deck_check` 產的 6 頁一張拼板 | Step 5a |
| PPT 有沒有走樣 | `deck_check.py <html> <pptx>` | Step 7a，全部通過才能繼續 |

**🔴 `Read HTML` 不算 QC。** 讀原始碼看不出留白、爆框、重疊——那些是 render 後才存在的事實。改由 deck_check 渲染後用程式判斷，**不再逐頁 Read PNG**。

**🔴 順序不可對調**：視覺 QC 必須在 Step 6（使用者 review）之前。排在最後 = 保證使用者第一個看到醜東西，而且那時 PPTX 已建好、Rule 7 禁止重建覆蓋，補救路徑歸零。

### Rule 3: One page = one chapter file

改第 5 頁 → 只改 `chapters/05-*.md` 和 HTML 預覽的第 5 頁，不碰其他頁。PPTX 已交付時，用 `python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py <html> ~/Downloads/<案>_補充.pptx --pages 5` 只轉這一頁、產一份獨立新檔（照 Rebuild Route Step 2a），不覆蓋原檔。

### Rule 4: Version control inside one md

No `V2.md`, no `layout-plan-v3.md`. Prepend new version block to the same file.

### Rule 5: Output locations

| Type | Location |
|------|----------|
| User opens (HTML/PPT/PDF) | `~/Downloads/` |
| Agent internal (chapters .md / .pptx) | Project folder |

### 🔴 Rule 7: Once a PPTX has been delivered to the user, never rebuild/overwrite it — only add separate files

**事故成文，同型態重犯後升級為正式 Route（見檔頭「Rebuild Route Checklist」）**：一份 PPTX 交給使用者之後，他隨時可能直接在 PowerPoint 裡手動編輯（加圖、調版、貼素材）。這份檔案一旦交出去，就不再是「可以隨時從 HTML 重新產生的建置產物」——它變成使用者手上的活文件。

**執行流程＝檔頭 Rebuild Route Checklist，不在此重複**。核心原則：
- ✅ 使用者說「加一頁 XXX」→ 走 Rebuild Route Step 2a，只生成獨立新檔
- ❌ 禁止假設使用者還沒開始編輯就自動重建——沒把握先問，不要賭
- **唯一例外**：使用者明確說「整份重新產生」「重新 build」「這個檔案作廢重來」才能走 Step 2b

**Why**：曾發生 agent 在背景重建 HTML→PPTX，覆蓋了使用者正在 PowerPoint 手動編輯（已另存 `_V2`）的原始檔名，造成檔案分岔、認知混亂，且當時 PowerPoint 已進入唯讀模式無法存檔。之後同型態事故又重犯一次——規則寫在 Iron Rules 表格裡不會被動手前查到，所以升級成有強制 checklist 的正式 Route。

---

## PptxGenJS: Non-Rectangular Shapes (custGeom)

For shapes that are NOT rectangles (trapezoids, parallelograms, arrows, custom polygons) — use `pptx.ShapeType.custGeom` with a `points` array. Coordinates are in inches (same unit as x/y/w/h).

```javascript
// Trapezoid example — chapter-page diagonal (60.15% bottom-right cut)
slide.addShape(pptx.ShapeType.custGeom, {
  x: 0, y: 0, w: 10.767, h: 7.5,
  fill: { color: '1F4E79' },
  line: { none: true },
  points: [
    { x: 0,      y: 0   },
    { x: 10.767, y: 0   },
    { x: 6.476,  y: 7.5 },   // 60.15% × 10.767
    { x: 0,      y: 7.5 },
    { close: true },
  ],
});
```

**⚠️ Limitation**: custGeom clips shape fills only — cannot clip a picture/image to a polygon. For image clipping (e.g., a photo cut to a diagonal chapter background), pre-bake the clipped PNG with Pillow instead.

---

## 變更紀錄（原版保留，⚠️ 以下是作廢做法，不要照做）

### Step 5a／Step 7／Step 7a 改版

- **改了什麼**：Step 5a 逐頁 Read PNG → `deck_check.py <html>`；Step 7 手寫 pptxgenjs build script → `html2pptx.py`；Step 7a 轉 PDF 逐頁看 → `deck_check.py <html> <pptx>`；Rule 6 表格同步。
- **為什麼**：照原流程，一份 42 頁的提案要 51 分鐘、一份 168 頁的總報告要 1 小時 44 分；時間都花在手寫上千行轉換程式、猜文字高度、逐頁看圖修圖。新工具實測同一份 42 頁轉檔＋檢查 36 秒。
- **原版 Step 5a（作廢）**：用 Chrome headless 截整份長圖 → PIL 依 PH/GAP 切成每頁 PNG → 逐張 `Read /tmp/pN.png` 目視檢查留白／爆框／重疊／假 logo／字級。
- **原版 Step 7（作廢）**：「Build 工具 = pptxgenjs（JavaScript）。Build script 頂端必須宣告字型常數 FONT='Microsoft YaHei UI'、FS={title:36, body:20, bodyDense:18, table:16, badge:10}」，Build 完跑 `qc.py <html> <pptx>` 修到 0 violations。
- **原版 Step 7a（作廢）**：`soffice --headless --convert-to pdf <pptx>` 後用 PIL/sips 轉圖逐頁看。
