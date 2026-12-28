# EMT - Paramedic Rugged Watchface (Amazfit Balance)

專為 **華米 Amazfit Balance（480×480，Zepp OS 3.0+）** 設計的粗曠戰術風格 **EMT - PARAMEDIC** 客製化錶盤，內建 **四區獨立功能切換** 與 **低功耗動態心電圖（ECG）**。

<p align="center">
  <img src="preview_480.png" width="320" alt="EMT Paramedic Watchface Preview" />
  &nbsp;&nbsp;&nbsp;
  <img src="install-qr.png" width="240" alt="Zepp App Developer Mode Install QR Code" />
</p>

## 掃描安裝到 Zepp App（Amazfit Balance）

1. 在手機 **Zepp App** 開啟開發者模式：
   `我的` → `設定` → `關於` → 連續點擊 Zepp 圖示 **7 次**，直到提示開啟「開發者模式」。
2. 回到：`我的` → `Amazfit Balance` → `開發者模式` → 點擊右上角 **`+` / 掃描**。
3. 掃描上方 QR Code（指向 `zpkd1://raw.githubusercontent.com/f78914-ux/emt-balance-watchface/main/dist/emt-balance.zpk`）即可直接下載並推送安裝至手錶。

## 主要特色

- **粗曠高對比戰術佈局**：加粗金屬錶圈、青色發光立體時標與指針、紅底心電脈衝秒針、重裝 3D 金屬子錶盤外框，戶外強光下依然清晰易讀。
- **四區獨立自訂功能**（長按手錶錶盤進入編輯即可切換）：
  - **左圓區 (`101`)**：預設 **心率 + 動態心電圖**，可切換血氧（動態脈波）、壓力（動態波形）、電量（動態光環）、步數（動態腳印）、熱量（動態火焰）。
  - **右圓區 (`102`)**：預設 **電量 + 10 段青色光環**，可切換心率、血氧、壓力、步數、熱量。
  - **下圓區 (`103`)**：預設 **步數 + 天氣雙顯**，可切換氣溫、熱量、距離、心率、站立、血氧。
  - **右下戰術框 (`104`)**：預設 **繁體中文日期與星期（如 12月28日 / 週一）**，可切換數位時間、氣溫、電量、心率、血氧。
- **低功耗省電設計**：
  - 動態心電圖與子錶盤動畫採局部小尺寸影格 + **6 FPS**，每次抬腕播放 **3 輪（約 6 秒）** 即自動靜止於完整波形，點擊可隨時重播。
  - 透過 `WIDGET_DELEGATE` 在熄屏或滑離錶盤時立即停止動畫。
  - 100% 採用 Zepp OS 原生資料綁定，無任何 JS 輪詢計時器；不啟用 AOD 息屏以進一步節電。

## 本機重新編譯

```bash
npm install
python3 scripts/generate_assets.py   # 重新產生 480x480 圖資與動畫影格
npx zeus build                       # 編譯 .zab 安裝包
```
