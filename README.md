# ppt-build：Claude Code 投影片技能

> 讓 Claude Code 把你的內容做成投影片：先做一份瀏覽器打得開的 HTML 預覽給你確認，確認後再轉成可以在 PowerPoint 裡直接編輯的 `.pptx`。

---

## 這個技能做什麼

| 階段 | Claude 做什麼 | 你要做什麼 |
|---|---|---|
| 1. 規劃 | 讀你的內容，寫章節大綱和逐頁內容規劃（`ppt-plan.md`） | 看過，點頭或提修改 |
| 2. 選版型 | 從模板庫挑 1–3 套候選，附上理由 | 選一套 |
| 3. HTML 預覽 | 照模板的 CSS 排出整份預覽（單一 HTML 檔，圖片內嵌），先自動檢查爆框、疊字、字級，有問題自己修 | 在瀏覽器看，點頭 |
| 4. 轉成 PPTX | 用內附的轉檔器把 HTML 照位置轉成 `.pptx`，再自動比對 PPT 跟 HTML 有沒有走樣 | 確認成品 |

**重點特色**

- **文字都能改**：文字、色塊、框線、表格會轉成 PowerPoint 原生物件；只有漸層、SVG、旋轉這類 PPT 做不出來的裝飾，才截成透明圖片。
- **自動檢查，不用逐頁看**：`deck_check.py` 用程式抓文字超框、超出投影片、互相壓到、字級不足，只挑出有問題的頁。
- **中文字級有下限**：標題至少 32pt、內文至少 18pt、表格至少 14pt。內容放不下就拆頁，不縮字（規則見 `ppt-build/chinese-font.md`）。
- **不覆蓋已交付的檔案**：輸出檔已存在，轉檔器直接拒絕。已經交出去的簡報要加頁，預設只產一份獨立新檔。
- **Logo 一律用真圖**：第一次使用會問你公司 logo 放在哪裡（記進 CLAUDE.md 之後就不用再問），不會用色塊或文字假裝成 logo。

---

## 安裝

### 1. 下載並放到技能資料夾

```bash
git clone https://github.com/Kvalley-1/ppt-build-skill.git   # 或下載 ZIP 解壓成 ppt-build-skill 資料夾
cd ppt-build-skill
mkdir -p ~/.claude/skills

# 方式 A：建捷徑（之後 git pull 就自動更新）
ln -s "$(pwd)/ppt-build" ~/.claude/skills/ppt-build

# 方式 B：直接複製一份
cp -R ppt-build ~/.claude/skills/ppt-build
```

> ⚠️ **位置要剛好是 `~/.claude/skills/ppt-build/`**。技能裡的流程說明和指令都寫這個路徑（例：`~/.claude/skills/ppt-build/tooling/html2pptx.py`），放在別處指令會找不到檔案。
>
> 整個 `ppt-build/` 資料夾要一起帶過去，尤其是 `design-refs/`（簡報美感標準）。少了它，技能只剩字級規則，沒有版面設計標準。

### 2. 安裝執行環境

| 需要的東西 | 用在哪裡 | 安裝方式 |
|---|---|---|
| Python 3（實測 3.12） | 所有工具腳本 | 系統內建或 python.org |
| `playwright`（Python 套件） | 開瀏覽器量出每個字、每個框的位置，並截圖 | `pip3 install playwright` |
| Google Chrome，或 Playwright 的 Chromium | 上一列要開的瀏覽器（有 Chrome 優先用，沒有就用 Chromium） | 安裝 Chrome，或 `python3 -m playwright install chromium` |
| `python-pptx` | `qc.py` 檢查 PPTX 的字級與字型 | `pip3 install python-pptx` |
| `PyMuPDF`、`Pillow`、`numpy` | `deck_check.py` 讀 PDF、比對畫面、做拼板 | `pip3 install pymupdf pillow numpy` |
| Node.js（實測 v25，用目前的 LTS 版即可）＋ `pptxgenjs` | 寫出 `.pptx` 檔 | 裝好 Node.js 後 `npm install -g pptxgenjs` |
| LibreOffice（`soffice` 指令） | `deck_check.py` 把 PPTX 轉成 PDF 來比對 | macOS：`brew install --cask libreoffice`；其他系統安裝 LibreOffice，並確認 `soffice` 在 PATH 裡 |
| 字型 Microsoft YaHei UI（選用） | PPT 裡的中文字型固定用這套 | Windows 內建。Mac 沒有也能跑，HTML 預覽會改用 PingFang TC 顯示 |

一次裝完：

```bash
pip3 install playwright python-pptx pymupdf pillow numpy
python3 -m playwright install chromium     # 已經裝了 Google Chrome 可以跳過
npm install -g pptxgenjs
brew install --cask libreoffice            # macOS；其他系統改用各自的安裝方式
```

> 轉檔器會自動到 `/opt/homebrew/lib/node_modules` 和 `/usr/local/lib/node_modules` 找 `pptxgenjs`。如果你的 Node 是用 nvm 之類的方式裝的，先執行 `export NODE_PATH="$(npm root -g)"` 再轉檔。
>
> **平台**：主要在 macOS 上開發與實測。流程說明裡有幾個指令是 macOS 寫法（Chrome 的安裝路徑、`sips` 裁圖、`base64 -i`），在 Windows 或 Linux 上請換成對應的指令。

### 3. 確認裝好了

```bash
# Python 套件
python3 -c "import playwright, pptx, fitz, PIL, numpy; print('Python 套件 OK')"

# LibreOffice
soffice --version

# 實際轉一份：把內附的模板 demo 轉成 PPTX
python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py \
  ~/.claude/skills/ppt-build/core-layouts/sap-joule-workshop-guide/template-html/all-layouts-demo.html \
  ~/Downloads/ppt-build-安裝測試.pptx
```

最後一步印出 `✓ …pptx` 和「8 頁｜文字框…」，就代表整條轉檔流程都通了。打開那份 PPTX，文字應該都能直接點進去修改。

同一個指令再跑一次會被拒絕（輸出檔已存在），換個檔名或先刪掉測試檔就好。

### 4.（選用）在 CLAUDE.md 加兩行提示

Claude Code 會自動讀到 `~/.claude/skills/` 底下的技能，並依 `SKILL.md` 開頭的描述判斷什麼時候使用，一般不用另外設定。想讓它更確定會用，可以在 `~/.claude/CLAUDE.md` 加上：

```markdown
## PPT 任務
接到做投影片、做 PPT、做提案簡報的任務，使用 ppt-build skill（~/.claude/skills/ppt-build/）。
公司 logo 資料夾：<路徑>（反白版 logo-white.png、全彩版 logo-full.png）
```

最後一行寫上你自己的 logo 資料夾和檔名，技能每次做簡報就直接拿這裡的 logo，不會每次都問。

### 更新

| 安裝方式 | 怎麼更新 |
|---|---|
| 方式 A（捷徑） | 在 repo 資料夾執行 `git pull` 就好 |
| 方式 B（複製） | `git pull` 之後，先刪掉 `~/.claude/skills/ppt-build`，再重新複製一次（不先刪會變成資料夾裡又包一層資料夾） |

---

## 怎麼使用

### 觸發

在 Claude Code 裡直接講你要做什麼，技能就會啟動。例如：

| 你說 | 它會走哪條路 |
|---|---|
| 「把這份 `提案.md` 做成投影片」 | 標準流程 |
| 「幫我做一份 AI 導入提案 PPT，給製造業主管看」 | 標準流程 |
| 「明天要用，趕快把這份大綱做成簡報」 | 快速通道（講到急、趕、快、明天要、馬上這類字就會走這條） |
| 「上次那份簡報加一頁成本比較」 | 重建路線（預設只產一份新檔，讓你自己貼進去） |
| 「把這份 PDF 模板入庫」 | 模板入庫流程 |

也可以直接打 `/ppt-build` 叫出這個技能。

### 三條路線

| 路線 | 什麼時候走 | 會停下來等你點頭的地方 |
|---|---|---|
| 標準流程 | 一般情況 | ① 大綱和逐頁內容規劃 ② 選版型 ③ HTML 預覽 ④ 最終成品 |
| 快速通道 | 你說急、趕、快、明天要、馬上 | ① 大綱和選版型 ② 最終成品（自動檢查照樣做，不省略） |
| 重建路線 | 這份簡報之前已經交付過 | 先問你：只做新增那頁的獨立檔，還是整份重做（整份重做會蓋掉你手動改過的內容） |

### 產出放哪裡

| 檔案 | 位置 |
|---|---|
| HTML 預覽 | `~/Downloads/<案名>_HTML預覽.html` |
| PPTX 成品 | `~/Downloads/<新檔名>.pptx` |
| 規劃檔（`ppt-plan.md`、逐頁的 `chapters/`） | 你的專案資料夾底下的 `ppt-build/` |

### 第一次用會問你的事

- **你公司的 logo 放在哪個資料夾**：建議準備深色底用的反白版、淺色底用的全彩版，都用透明背景 PNG。細節見 `ppt-build/logo-sop.md`。照「安裝」第 4 步把路徑記進 `~/.claude/CLAUDE.md`，之後就不會再問；沒記的話，每次新對話做簡報都會再問一次。
- **要不要放客戶的 logo**：只有做給客戶的提案才會問。

---

## 模板一覽（8 套）

| 模板 | 版面 | 風格 | 適合 | 版型數 | 排版驗收 |
|---|---|---|---|---|---|
| `sap-joule-workshop-guide` | 16:9 | 淨白淡藍底、紫藍漸層標題、六邊形卡片 | 工作坊引導手冊、企業培訓教材、B2B 產品說明。**企業培訓或顧問提案的預設模板** | 8 | ✅ 通過 |
| `greenbigtitle` | 16:9 | 黑色導覽列、青綠色（`#2DDEC8`）超大標題、黑白強對比 | 品牌識別規範手冊、Logo 與色彩規範說明 | 10 | ✅ 通過 |
| `section-ai-proficiency-report` | A4 直式 | 純黑底、螢光色塊拼貼、襯線大標 | 產業報告、白皮書、趨勢觀點。**印刷或閱讀用，不適合投影** | 7 | ✅ 通過 |
| `accenture-style` | 16:9 | 白底、紫色金句框、研究報告排版、照片多 | 年度研究報告、白皮書、高階主管提案 | 20 | 🔧 驗收中 |
| `sap-apphaus` | 16:9 | 每章一種深色、四角雙色三角形、主欄搭配彩色側欄、不用照片 | 企業內訓、AI 與科技主題課程、多章節教材 | 5 | 🔧 驗收中 |
| `gradient-pitch-bw` | 16:9 | 黑白漸層的深淺頁交替、超粗大標、圓角卡片、只用黑白灰 | 投資人簡報、B2B 提案、服務介紹（字少、照片多） | 11 | 🔧 驗收中 |
| `green-proposal-vertical-a4` | A4 直式 | 深森林綠、螢光黃綠、黃色、圓角模組 | 要印出來的提案書、年度報告、ESG 報告、業務銷售手冊。**不適合投影** | 12 | 🔧 驗收中 |
| `creative-brief-agency` | 16:9 | 黑底、螢光黃綠、超粗窄體大字、照片拼貼 | 行銷、品牌、活動企劃提案，對象是年輕族群。不適合政府或傳統企業高層 | 18 | 🔧 驗收中 |

**排版驗收**：每套模板都要過五關，分別是字級至少 18pt、中文字型、有中文示範文字、實際畫出來用眼睛看過、淺色底的文字對比至少 3:1。五關全過才標 ✅。

**用 🔧 驗收中的模板要注意**

- 這幾套的 demo 是從英文版面改出來的，**demo 裡的字級偏小**（有的內文不到 10pt），不能照抄。技能會照 `chinese-font.md` 把字級拉到標題至少 32pt、內文至少 18pt，內容放不下就拆頁。
- `accenture-style` 原本是密排的研究報告。換成 18pt 中文後，每頁能放的字大約只剩原來的四分之一，挑它之前先看字量。
- `creative-brief-agency` 有幾個窄欄大標版型，中文標題最多大約 4 個字，超過會被切掉。
- 兩套 A4 直式的模板（`green-proposal-vertical-a4`、`section-ai-proficiency-report`）是印刷文件版面。要上台投影，請選 16:9 的模板。另外轉檔器 `html2pptx.py` 目前只輸出 16:9 PPTX，A4 直式模板無法轉出正確尺寸的 PPTX（只適合當 HTML 版面參考或自行列印）。

每套模板的色票、字型、每個版型能放多少字，都寫在 `ppt-build/core-layouts/<模板>/analysis.md`（`greenbigtitle` 是 `layout.md`）。依受眾、場景、想要的感覺挑模板的建議表，在 `ppt-build/core-layouts/README.md`。

### 用你自己的品牌模板

有自己公司的簡報模板，照 `ppt-build/template-entry-sop.md` 入庫：拆解設計語言、做 HTML demo、過五關驗收、寫 `analysis.md`。入庫最後一步在 `ppt-build/core-layouts/README.md` 模板一覽替它加註「自家品牌｜企業培訓／顧問提案預設」，之後企業培訓或顧問提案就會直接用你自己的模板，不再預設用 `sap-joule-workshop-guide`。

---

## 直接跑工具（不透過 Claude 也可以）

```bash
# 檢查 HTML 預覽：文字超框、超出投影片、互相壓到、字級字型
python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <預覽.html>

# HTML 轉 PPTX（輸出檔已存在會拒絕，請用新檔名）
python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py <預覽.html> <輸出.pptx>

# 拿 PPTX 對照 HTML 檢查：頁數、版面有沒有走樣、字級字型
python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <預覽.html> <輸出.pptx>

# 只檢查字級、字型、logo
python3 ~/.claude/skills/ppt-build/qc.py <預覽.html> [輸出.pptx]
```

| 工具 | 常用選項 | 結束代碼 |
|---|---|---|
| `html2pptx.py` | `--pages 1-5`（只轉幾頁，除錯用）、`--selector .slide`（指定投影片元素）、`--keep-json`（保留中間資料） | 成功為 0 |
| `deck_check.py` | `--out <資料夾>`（圖片輸出位置，建議用專用的新資料夾；只會清掉上一次留下的檢查圖，其他檔案不動）、`--sheet 6`（拼板每張幾頁） | 0 全部通過，1 有問題，2 參數或環境錯誤 |
| `qc.py` | 依副檔名判斷 HTML 或 PPTX，順序不拘 | 0 全部通過，1 有問題，2 參數或環境錯誤 |

`deck_check.py` 會產出兩種圖：`issues_pNN.png` 是有問題的頁（HTML 和 PPTX 並排，差異處標紅色），`sheet_NN.png` 是 6 頁一張的拼板，用來看整體美感。工具細節見 `ppt-build/tooling/README.md`。

---

## 資料夾結構

```
ppt-build/
├── SKILL.md                  技能入口：什麼時候觸發、必守規則、選哪條路線
├── workflow.md               三條路線的逐步清單和每一步的細節
├── chinese-font.md           中文字型與字級規則
├── logo-sop.md               logo 處理規則
├── template-entry-sop.md     模板入庫流程和五關驗收
├── qc.py                     字級、字型、logo 檢查
├── tooling/
│   ├── html2pptx.py          HTML 轉 PPTX 的主程式
│   ├── html2pptx_extract.js  在瀏覽器裡量位置
│   ├── html2pptx_build.js    寫出 .pptx
│   ├── deck_check.py         自動檢查（HTML 與 PPTX）
│   └── README.md             工具說明
├── design-refs/              簡報美感標準、教學簡報節奏、流程圖偏好
├── core-layouts/             8 套模板（每套有分析文件、HTML demo，部分附 render 圖與素材）
├── extended-layouts/         之後從實際專案升格的自訂版型（目前是空的）
└── prompts/                  輔助用的 prompt（例：請 ChatGPT 修 logo 圖）
```

---

## 關於模板名稱與原始參考檔

- 名稱裡有 **Accenture、SAP、Section** 的模板（`accenture-style`、`sap-apphaus`、`sap-joule-workshop-guide`、`section-ai-proficiency-report`）只是**非官方的風格研究**：參考這些公司公開發布的簡報或報告的版面調性，自行重做的排版練習。本技能與這些公司沒有任何合作、授權或關聯，商標屬於原所有人。
- demo 裡不含這些公司的 logo、專屬字體、照片或報告內容。demo 中的 logo 位置只是佔位，套用時請換成你自己的品牌元素。
- **所有模板的原始參考檔（PDF、PPTX、原稿逐頁截圖）都不隨本 repo 附上**。每套只附設計分析文件和自行重建的 HTML demo，照著做已經足夠。文件裡提到原稿頁碼的地方，若你自己有原始檔可以拿來對照，沒有也不影響使用。

---

## 常見問題

**Q：說了「做投影片」，技能卻沒有啟動？**
確認 `~/.claude/skills/ppt-build/SKILL.md` 存在（用捷徑安裝的，確認捷徑指到的資料夾還在），然後開一個新的 Claude Code 對話再試。也可以直接打 `/ppt-build`。

**Q：轉檔時說找不到 pptxgenjs？**
先確認 `npm install -g pptxgenjs` 裝過，再執行 `export NODE_PATH="$(npm root -g)"`，然後重跑。

**Q：Mac 上 HTML 預覽的中文看起來比較細？**
正常。PPT 指定的中文字型是 Microsoft YaHei UI，Mac 沒有這套字，瀏覽器改用 PingFang TC 顯示。字的粗細以 PowerPoint 打開 PPTX 看到的為準。

**Q：轉檔器說「輸出檔已存在，拒絕覆蓋」？**
這是刻意的設計：交出去的 PPTX 可能已經被手動改過。請換一個新檔名。確定要整份重新產生、覆蓋舊檔時，才在指令前面加 `REGEN=1`。

**Q：直接拿模板 demo 跑 `deck_check.py`，出現字級或 logo 提醒？**
demo 是版型示範，不是成品，裡面有頁碼、眉標、日期這類裝飾用的小字，logo 位置也只是 `LOGO` 文字佔位。套上你自己的內容之後，要修到全部通過才算完成。

**Q：一定要有 logo 才能做嗎？**
技能預設要用真的 logo 圖檔，不接受文字或色塊佔位。這份不想放 logo，直接跟它說「這版不放 logo」就可以。這時自動檢查會留下一條「沒有任何 base64 圖片」的提醒，這是唯一允許留著的一條，最後回報時會註明。
