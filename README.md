# Flight Deals Notifier

一個自動化的飛行交易通知系統，使用 Kiwi.com API 搜尋便宜機票並通過 Gmail 發送通知。

## 功能

- 定期搜尋特定路線的飛行交易
- 自動比較機票價格
- 通過 Gmail 發送便宜機票通知
- 支持多個監控路線

## 設置

### 前置要求

- Python 3.8+
- GitHub 帳號
- Google 帳號（用於 Gmail）
- Kiwi.com API Key

### 安裝步驟

1. 克隆此倉庫
2. 安裝依賴：`pip install -r requirements.txt`
3. 配置環境變數（見下方）
4. 運行腳本

### 環境變數

在 GitHub Actions 中設定以下 Secrets：

- `KIWI_API_KEY` - Kiwi.com API 金鑰
- `GMAIL_USER` - Gmail 帳號
- `GMAIL_APP_PASSWORD` - Gmail 應用程式密碼
- `NOTIFY_EMAIL` - 接收通知的郵箱

## 使用

```bash
python main.py
```

## 許可證

MIT
