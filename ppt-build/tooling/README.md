# Tooling — PPT 建構工具

> 此資料夾收錄 ppt-build skill 用到的工具腳本。

---

## 🔴 Step 5a／7／7a 只用這兩支

### `html2pptx.py` — 已審過的 HTML → 可編輯 PPTX（Step 7）

```bash
python3 ~/.claude/skills/ppt-build/tooling/html2pptx.py <已審過的.html> ~/Downloads/<新檔名>.pptx
```

- 用 Chrome 讀出每個框、每一行字的真實位置，照抄進 pptxgenjs。**禁止再手寫任何轉換程式。**
- 文字／色塊／框線／表格＝原生可編輯；漸層／SVG／照片裁切／旋轉＝只截那塊裝飾成透明圖。
- 輸出檔已存在直接拒絕（`REGEN=1` 才覆蓋，且只有使用者明確要求「重新產生、覆蓋舊檔」才准加）。
- 選項：`--selector .slide`（指定投影片元素）、`--pages 1-5`（只轉幾頁除錯）、`--keep-json`（留中間資料）。
- 組成：`html2pptx.py`（主程式）＋ `html2pptx_extract.js`（在 Chrome 裡量座標）＋ `html2pptx_build.js`（pptxgenjs 寫檔）。

### `deck_check.py` — 自動檢查（Step 5a／7a，取代逐頁看圖）

```bash
python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html>             # Step 5a
python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html> <pptx>      # Step 7a
```

- HTML：文字超框／超出投影片／被裁掉／互壓 ＋ qc.py 字級字型 logo。
- PPTX：頁數、跟 HTML 輪廓比對（容許 6px 偏移，超過 5% 挑出）、文字超出／互壓 ＋ qc.py。
- 產出：`issues_pNN.png`（問題頁，HTML｜PPTX｜紅色差異處並排）＋ `sheet_NN.png`（6 頁一張拼板）。agent 只看這兩種圖。
- 選項：`--selector .slide`（指定投影片元素）、`--out <資料夾>`（圖片輸出位置，預設系統暫存；指定時只清掉上一次留下的檢查圖，資料夾裡其他檔案不動，建議用專用資料夾）、`--sheet 6`（拼板每張幾頁）。
- exit code：0 全部通過／1 有問題／2 參數錯誤。

### 實測紀錄（測試環境 Chrome 151／LibreOffice 26.2／pptxgenjs 4.0.1）

| 檔案 | 頁數 | 轉檔 | 轉檔＋檢查 | 檔案大小 | 結果 |
|---|---|---|---|---|---|
| 範例 A：英文提案（1600px 寬，照片多）| 42 | 8.1 秒 | 28 秒 | 43.8 MB（47 張原圖直接嵌入）| 41 頁通過；P01 為 HTML 本身壓字 |
| 範例 B：中文報告（1280px 寬，卡片式表格）| 30 | 14.0 秒 | 30 秒 | 6.5 MB | 30 頁通過 |

對照舊流程（手寫轉換程式＋逐頁看圖）：範例 A 51 分鐘、範例 B 18 分鐘。

兩份的 qc.py 字級違規都來自 **HTML 本身字級不合規**（px 當 pt 寫），不是轉檔造成。

### 實測校正值與已知坑（改程式前先讀）

| 項目 | 實測結果 | 程式怎麼處理 |
|---|---|---|
| PPT 固定行距的字身位置 | 瀏覽器行距平均分上下；PPT 全放字上方。字身頂端 = 框頂 + (行距 − 1.208 × 字級)，24 組誤差 ±2px | `html2pptx_build.js` CAL；表格格子在 extract 回推上邊距 |
| LibreOffice 中英自動空隙 | 中文緊鄰英數字（無空格）時整行變寬，最高 +25%；PowerPoint 沒有這行為 | `deck_check.py` 轉 ODP 關掉 `text-autospace` 再轉 PDF，關掉後寬度差 ≤0.1% |
| LibreOffice 文字透明＋字距加大 | 同時出現會吃掉行尾的字（只拿掉其一就正常）| extract 在純色底上把半透明文字換算成等效實心色 |
| 雅黑細體 | CSS font-weight ≤350 在 Chrome 用 YaHei UI Light，PPT 沒指定會變粗變寬 | build 自動指定 `Microsoft YaHei UI Light`；qc.py 允許此字型 |
| 同一行中間夾標籤／分隔點 | 併成一段會擠掉空位、字疊在一起 | extract 偵測字與字之間的空隙，分成多個文字框 |
| 列與列有間距的表格 | 當原生表格會多出空白列 | `border-spacing` 任一方向 >2px → 當一般色塊＋文字框 |
| 圖片檔案大小 | 照片截成 2 倍 PNG，42 頁 47MB | 本機原圖（data URI／file://）直接嵌入；需截圖的照片用 JPEG；超過投影片 40% 的大面積裝飾用 1 倍解析度（範例 B 21MB → 6.5MB）|

---

## 其他工具

章節 PPT 合併、模板自動解析（vision read）、客戶 logo 自動抓取這三支曾列入規劃，**尚未實作，本資料夾不附檔案**。需要時：章節合併可直接用 python-pptx 寫；客戶 logo 依 `logo-sop.md` 的步驟手動處理。

---

## 實作狀態

| 工具 | 狀態 | 備註 |
|------|------|------|
| `html2pptx.py` | ✅ 可用 | Step 7 唯一做法 |
| `deck_check.py` | ✅ 可用 | 取代逐頁 Read PNG |
