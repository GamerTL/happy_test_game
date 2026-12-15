import pygame

import storage
from . import Action
from .ui import button, text


class Slots:
    back = pygame.Rect(32, 32, 124, 54)

    def __init__(self, battle=None):
        self.battle = battle
        self.saving = battle is not None
        self.title = "存檔" if self.saving else "讀取遊戲"
        self.notice = ""
        self.confirm = None
        self.rows = []
        for slot in range(1, 4):
            rect = pygame.Rect(260, 164 + (slot - 1) * 146, 760, 116)
            try:
                stamp, saved = storage.load(slot)
            except FileNotFoundError:
                stamp, saved = "空白存檔", None
            except (OSError, ValueError, TypeError, KeyError, OverflowError):
                stamp, saved = "無法讀取", None
            self.rows.append((rect, stamp, saved))

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self.back.collidepoint(event.pos):
            return Action.RESUME if self.saving else Action.BACK
        for slot, (rect, stamp, saved) in enumerate(self.rows, 1):
            if not rect.collidepoint(event.pos):
                continue
            if self.saving:
                if storage.slot_path(slot).exists() and self.confirm != slot:
                    self.confirm = slot
                    self.notice = f"再次點擊存檔 {slot} 確認覆寫"
                    return
                try:
                    storage.save(slot, self.battle)
                except OSError:
                    self.notice = "存檔失敗"
                    return
                return Action.RESUME
            if saved is not None:
                self.battle = saved
                return Action.RESUME

    def draw(self, screen):
        screen.fill("black")
        button(screen, self.back, "返回", 24)
        text(screen, self.title, (640, 85), 40)
        for slot, (rect, stamp, saved) in enumerate(self.rows, 1):
            enabled = self.saving or saved is not None
            highlight = self.confirm == slot or (enabled and rect.collidepoint(pygame.mouse.get_pos()))
            color = "white" if highlight else "#666666"
            pygame.draw.rect(screen, color, rect, 2)
            y = rect.centery
            text(screen, f"0{slot}", (327, y), 36, "white" if enabled else "#888888")
            pygame.draw.line(screen, color, (390, y - 28), (390, y + 28), 2)
            text(screen, stamp, (594, y), 26, "#cccccc")
            if saved:
                text(screen, f"Wave {saved.wave}", (900, y), 30)
        if self.notice:
            text(screen, self.notice, (640, 638), 24)
