# Extended Layouts — 升格版型索引

> 此資料夾收錄在專案中**延伸設計**、經使用者認可後**升格**的版型。
> 之後做 PPT 時，自動有這些版型可用。

---

## 升格條件

1. 使用者說「這版型很好用」
2. 或 Agent 偵測到同樣延伸版型用 ≥ 2 次

→ Agent 主動詢問：「升格到共用？」→ 使用者同意 → 升格

---

## 已升格版型清單

| 版型名稱 | CSS 檔 | 適用情境 | 升格日期 | 源頭專案 |
|---------|-------|--------|--------|--------|
| （目前沒有，等第一個升格）| — | — | — | — |

---

## 升格 SOP

### 步驟 1：移檔
從該案 HTML 預覽的 `<style>`（或 `<專案資料夾>/ppt-build/template-html/`）抽出新版型的 CSS class
存成 `extended-layouts/<版型名>.css`

### 步驟 2：寫進此 INDEX
表格 prepend 一列（最新在最上方）

### 步驟 3：PPTX 不另寫程式
PPTX 一律由 `tooling/html2pptx.py` 從 HTML 轉出，不另寫 helper。

### 步驟 4：通知（自動同步）
此檔在 skill 資料夾內（`~/.claude/skills/ppt-build/extended-layouts/`），`workflow.md` Step 4 選版型時會讀這份 INDEX（無需手動通知）。用到某個升格版型時，把它的 `.css` 內容貼進 HTML 預覽的 `<style>`（HTML 必須是單一自包檔案）

---

## 範例（未來填入時的格式）

```markdown
| **3-stage-process** | `3-stage-process.css` | 三階段流程說明（時程、執行、成效）| 2026-XX-XX | 某製造業客戶提案 v9 |
| **pain-card-grid** | `pain-card-grid.css` | 痛點卡網格（4-6 個痛點同頁呈現）| 2026-XX-XX | 某企業 AI 工作流課程 |
```

---

## 命名規範

- 版型名：kebab-case（英文）
- CSS 檔：`<版型名>.css`
- 一個版型一個檔，不混用
