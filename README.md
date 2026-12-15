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

- **靜態設定**　修改 [data/battle.json](data/battle.json) 後重新啟動遊戲。`DataManager` 會驗證並載入設定。時間單位為秒，速度為像素／秒，`lanes` 為敵人出生點的 Y 座標。`enemies_per_wave`、`enemy_hp_per_wave` 和 `enemy_damage_per_wave` 分別乘以波次，得到敵人數量、血量與傷害。
- **執行狀態**　`GameState` 在記憶體中更新血量、波次、計時器、敵人與子彈。敵人和子彈的資料類別在 `entity/combat.py`。
- **玩家存檔**　`SaveManager` 沿用版本 1 的 JSON 格式。覆寫時先保留上一份有效存檔，再以暫存檔原子替換。需要還原時，關閉遊戲並將對應的 `slot_1.bak` 複製為 `slot_1.json`，其他欄位依此類推。

存檔只包含執行狀態。讀取時會套用目前的戰鬥設定。若調低血量上限或每波敵人數，超過新上限的舊存檔會顯示「無法讀取」，可先恢復原設定再載入。
