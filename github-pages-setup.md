# GitHub Pages 儀表板設置指南

這個專案讓你可以免費創建一個個人狀態儀表板，並在手機上隨時查看。

## ⚠️ 重要提醒

**數據會公開在 GitHub 上！** 請勿將敏感資訊（密碼、API 密鑰、私人地址等）放入數據文件中。

---

## 📋 前置需求

- GitHub 帳號（免費）
- 基本的文件編輯能力

---

## 🚀 快速開始

### 步驟 1：創建 GitHub Repository

1. 登入 [GitHub](https://github.com)
2. 點擊右上角 **+** → **New repository**
3. 填寫資訊：
   - **Repository name**: `dashboard`（或任何你喜歡的名字）
   - **Description**: 我的個人狀態儀表板
   - 選擇 **Public**（必須公開才能使用免費 GitHub Pages）
   - 勾選 **Add a README file**
4. 點擊 **Create repository**

### 步驟 2：上傳檔案

#### 方法 A：網頁上傳（簡單）

1. 進入你剛創建的 repository
2. 點擊 **Add file** → **Upload files**
3. 將以下檔案拖放到上傳區：
   - `.github/workflows/deploy.yml`
   - `tools/generate_dashboard.py`
   - `data/working_memory.json`
   - `data/HEARTBEAT.md`
   - `data/MEMORY.md`
4. 點擊 **Commit changes**

#### 方法 B：命令行上傳（進階）

```bash
# 克隆倉庫
git clone https://github.com/你的用戶名/dashboard.git
cd dashboard

# 創建目錄結構
mkdir -p .github/workflows tools data

# 複製檔案（假設你已下載了這些檔案）
cp /path/to/deploy.yml .github/workflows/
cp /path/to/generate_dashboard.py tools/
cp /path/to/working_memory.json data/
cp /path/to/HEARTBEAT.md data/
cp /path/to/MEMORY.md data/

# 提交並推送
git add .
git commit -m "Initial dashboard setup"
git push origin main
```

### 步驟 3：啟用 GitHub Pages

1. 進入 repository 的 **Settings** 頁面
2. 左側選單點擊 **Pages**
3. **Source** 選擇 **GitHub Actions**
4. 完成！GitHub Actions 會自動部署你的儀表板

### 步驟 4：查看你的儀表板

1. 等待約 1-2 分鐘讓首次部署完成
2. 進入 repository 的 **Actions** 頁面查看部署狀態
3. 部署完成後，訪問：
   ```
   https://你的用戶名.github.io/dashboard
   ```

---

## 🔄 設置自動更新

自動更新已經在 `.github/workflows/deploy.yml` 中配置好了：

- **每小時自動更新**：無需任何操作
- **手動更新**：進入 Actions 頁面，點擊 **Run workflow**
- **推送即更新**：修改數據文件並推送會立即觸發更新

---

## 📝 更新數據

### 編輯 working_memory.json

這是待辦事項的數據文件：

```json
{
  "version": "1.0",
  "last_updated": "2026-02-22T11:24:28",
  "items": [
    {
      "id": "task-001",
      "content": "完成報告",
      "priority": "high",
      "tags": ["工作"],
      "status": "pending"
    }
  ],
  "metadata": {
    "total_items": 1,
    "pending_count": 1,
    "completed_count": 0
  }
}
```

**優先級**：`high` | `medium` | `low`  
**狀態**：`pending` | `completed`

### 編輯 HEARTBEAT.md

這是心跳檢查清單：

```markdown
## ⚠️ 高優先級

- [ ] 繳電費
- [ ] 預約醫生

## 📋 今日關注

- [x] 運動 30 分鐘
- [ ] 閱讀

## 📌 本週追蹤

- [ ] 整理房間
```

### 編輯 MEMORY.md

這是長期記憶：

```markdown
## 重要事件

- [2026-02-22] 開始使用儀表板

## 專案狀態

- [2026-02-22] 儀表板：運行中
```

---

## 📱 在手機上使用

1. 打開瀏覽器（Safari/Chrome）
2. 訪問你的儀表板網址
3. **添加到主屏幕**（推薦）：
   - **iOS Safari**: 分享按鈕 → 添加到主屏幕
   - **Android Chrome**: 選單 → 添加到主屏幕
4. 現在它就像一個 App 一樣！

---

## 🎨 自定義樣式

如果你想修改儀表板外觀：

1. 編輯 `tools/generate_dashboard.py` 中的 CSS 部分
2. 提交更改
3. GitHub Actions 會自動重新部署

---

## 🔒 隱私注意事項

| 項目 | 是否公開 | 建議 |
|------|----------|------|
| 待辦事項 | ✅ 公開 | 避免寫敏感內容 |
| 專案名稱 | ✅ 公開 | 可用代號 |
| 個人習慣 | ✅ 公開 | 注意隱私 |
| 密碼/API 密鑰 | ❌ 絕對不要 | 使用環境變數 |

---

## 🆘 常見問題

### Q: 儀表板沒有更新？

1. 檢查 **Actions** 頁面是否有錯誤
2. 確認數據文件格式正確（JSON 必須有效）
3. 等待 5-10 分鐘（有時需要時間）

### Q: 如何手動觸發更新？

進入 **Actions** → **Deploy Dashboard** → **Run workflow**

### Q: 可以設為私有嗎？

GitHub Pages 免費版必須公開。如需私有，請考慮：
- 使用密碼保護（需額外配置）
- 使用 Netlify/Vercel 等替代方案

### Q: 手機上顯示不正常？

確保使用現代瀏覽器（iOS Safari 14+ / Chrome 90+）

---

## 📁 檔案結構

```
dashboard/
├── .github/
│   └── workflows/
│       └── deploy.yml      # 自動部署配置
├── tools/
│   └── generate_dashboard.py  # 儀表板生成器
├── data/
│   ├── working_memory.json    # 待辦事項
│   ├── HEARTBEAT.md           # 心跳檢查
│   └── MEMORY.md              # 長期記憶
└── index.html                 # 生成的儀表板（自動生成）
```

---

## 🎉 完成！

你的個人儀表板已經準備好了！

**儀表板網址**: `https://你的用戶名.github.io/dashboard`

有任何問題，請查看 GitHub Actions 的日誌或重新閱讀本指南。
