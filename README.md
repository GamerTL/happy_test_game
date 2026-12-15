# happy_test_game

使用 Python 3 和 Pygame 開發的塔防遊戲。目前可操作主選單與初始設定畫面。

## 建立開發環境

在專案根目錄執行以下指令（Linux 或 macOS）。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 啟動遊戲

啟用虛擬環境後，在專案根目錄執行 `python main.py`。

點選「開始遊戲」進入初始設定，點選左上角的左箭頭返回主選單。點選「結束遊戲」或關閉視窗即可離開。

選單使用 [Noto Sans CJK TC](https://github.com/notofonts/noto-cjk) 的字型子集，僅含目前畫面所需的字元。詳見 [SIL Open Font License](assets/OFL.txt)。
