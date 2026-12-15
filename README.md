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

戰鬥參數可在 `battle.py` 調整。執行 `python -m unittest discover -s tests` 驗證戰鬥與存讀檔。

選單使用 [Noto Sans CJK TC](https://github.com/notofonts/noto-cjk) 的字型子集，僅含目前畫面所需的字元。詳見 [SIL Open Font License](assets/OFL.txt)。
