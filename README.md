# happy_test_game

使用 Python 3 和 Pygame 開發的黑白點陣塔防遊戲。

## 建立開發環境

在專案根目錄執行以下指令（Linux 或 macOS）。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 啟動遊戲

啟用虛擬環境後，在專案根目錄執行 `python main.py`。

「開始遊戲」從 Wave 1 開始。角色會自動射擊最近的敵人。清除整波敵人後進入下一波，血量歸零時可返回主選單。

點選右下角「存檔」暫停戰鬥。選擇空格即可儲存，覆寫已有存檔需再次點擊同一格。儲存成功會繼續戰鬥。從主選單選「讀取遊戲」依時間及波次選擇存檔。三個本機存檔位於 `saves/slot_1.json` 至 `saves/slot_3.json`，不納入 Git。

執行 `python -m unittest discover -s tests` 驗證戰鬥與存讀檔。

選單使用 [Noto Sans CJK TC](https://github.com/notofonts/noto-cjk) 的字型子集，僅含目前畫面所需的字元。詳見 [SIL Open Font License](assets/OFL.txt)。

## 遊戲資料

修改下列 JSON 後重新啟動遊戲。間隔單位為秒，速度單位為像素／秒。

| 設定檔 | 控制項目 |
|---|---|
| [player.json](data/player.json) | 初始血量、攻擊力、射擊間隔、子彈速度、升級成長 |
| [enemies.json](data/enemies.json) | 各種類敵人的移速、每波血量與傷害係數、攻擊間隔和命中經驗 |
| [battle.json](data/battle.json) | 每波敵人數係數、生成間隔、波次間隔、出生高度及出場順序 |

每波依 `spawn_order` 循環生成圓、圓、三角，總數為 5 × Wave。圓形的血量和傷害為 5 × Wave、1 × Wave，三角形則為 3 × Wave、0.5 × Wave。

每次命中圓形獲得 10 XP，三角形 15 XP，擊殺不另計。初始為 LV 1，人物下方白條顯示當級進度。累積至 LV × 100 XP 時升一級，經驗歸零（不保留溢出），血量上限增加 10 並回滿。攻擊力和每秒射擊次數各乘 1.1，子彈速度不變。

- **執行狀態**　`GameState` 在記憶體中更新血量、波次、計時器、敵人與子彈。敵人和子彈的資料類別在 `entity/combat.py`。
- **玩家存檔**　`SaveManager` 使用版本 2 的 JSON 格式，記錄等級、經驗及敵人種類。讀取版本 1 時玩家從 LV 1、0 XP 開始，保留原血量，既有敵人視為圓形。覆寫時先保留上一份有效存檔，再以暫存檔原子替換。需要還原時，關閉遊戲並將對應的 `slot_1.bak` 複製為 `slot_1.json`，其他欄位依此類推。

存檔只包含執行狀態。讀取時會套用目前的戰鬥設定。若調低血量上限或每波敵人數，超過新上限的舊存檔會顯示「無法讀取」，可先恢復原設定再載入。
