from __future__ import annotations
import math
from typing import TYPE_CHECKING
import pygame
from constants import *
from utils import blend_color
#from state import SAVE_FILE


if TYPE_CHECKING:
    from state import TamagotchiState
    from assets_manager import AssetManager


class UIRenderer:
    def __init__(self, screen: pygame.Surface, assets: AssetManager):
        self.screen = screen
        self.assets = assets

    def draw_background(self):
        for y in range(HEIGHT):
            ratio = y / max(1, HEIGHT - 1)
            color = blend_color(BG_TOP, BG_BOTTOM, ratio)
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))

    def egg_points(self, rect: pygame.Rect, offset=(0, 0)) -> list[tuple[int, int]]:
        cx = rect.centerx + offset[0]
        cy = rect.y + rect.height / 2 + offset[1]
        rx = rect.width / 2
        ry = rect.height / 2
        right = []
        for deg in range(0, 181, 3):
            theta = math.radians(deg)
            vertical = (1 - math.cos(theta)) / 2
            width_scale = 0.58 + 0.44 * vertical - 0.08 * vertical * vertical
            x = cx + math.sin(theta) * rx * width_scale
            y = cy - math.cos(theta) * ry
            right.append((int(x), int(y)))
        left = [(int(cx - (x - cx)), y) for x, y in reversed(right)]
        return right + left

    def bark_frame_points(self, rect: pygame.Rect, offset=(0, 0)) -> list[tuple[int, int]]:
        points = []
        left = rect.left + offset[0]
        right = rect.right + offset[0]
        top = rect.top + offset[1]
        bottom = rect.bottom + offset[1]
        steps_x = 12
        steps_y = 8
        for i in range(steps_x + 1):
            x = left + rect.width * i / steps_x
            y = top + math.sin(i * 1.7) * 16 + (10 if i % 3 == 0 else 0)
            points.append((int(x), int(y)))
        for i in range(1, steps_y + 1):
            y = top + rect.height * i / steps_y
            x = right + math.sin(i * 1.9) * 14 + (9 if i % 2 else -3)
            points.append((int(x), int(y)))
        for i in range(steps_x, -1, -1):
            x = left + rect.width * i / steps_x
            y = bottom + math.sin(i * 1.45) * 14 + (8 if i % 4 == 0 else 0)
            points.append((int(x), int(y)))
        for i in range(steps_y, 0, -1):
            y = top + rect.height * i / steps_y
            x = left + math.sin(i * 1.8) * 14 - (8 if i % 2 else 0)
            points.append((int(x), int(y)))
        return points

    def draw_device_shell(self, rect: pygame.Rect):
        pygame.draw.rect(self.screen, DEVICE_BODY, rect)
        pygame.draw.rect(self.screen, DEVICE_BODY_LIGHT, rect.inflate(-24, -24), width=3)

        self.draw_orange_leaf(rect.x + 78, rect.y + 390, flip=False)
        self.draw_orange_leaf(rect.right - 78, rect.y + 390, flip=True)
        self.draw_orange_leaf(rect.centerx, rect.bottom - 130, flip=False, vertical=True)

        title_font = self.assets.get_font("body")
        morino = title_font.render("MORINO", True, DEVICE_BODY_EDGE)
        tama = title_font.render("TAMAGOTCHI", True, (116, 92, 54))
        orange = pygame.Rect(rect.centerx - 38, rect.y + 8, 76, 70)
        leaf = pygame.Rect(rect.centerx + 36, rect.y + 10, 92, 44)
        pygame.draw.ellipse(self.screen, DEVICE_TRIM, orange)
        pygame.draw.ellipse(self.screen, (114, 222, 58), leaf)
        self.screen.blit(pygame.transform.rotate(morino, 8), (rect.centerx - 120, rect.y + 20))
        self.screen.blit(pygame.transform.rotate(tama, -2), (rect.centerx - 20, rect.y + 44))

        frame_rect = pygame.Rect(rect.x + 92, rect.y + 112, rect.width - 184, 452)
        pygame.draw.polygon(self.screen, (66, 36, 32), self.bark_frame_points(frame_rect, (8, 10)))
        pygame.draw.polygon(self.screen, DEVICE_BODY_EDGE, self.bark_frame_points(frame_rect))
        inner = frame_rect.inflate(-28, -28)
        pygame.draw.polygon(self.screen, (117, 63, 45), self.bark_frame_points(inner))

    def draw_orange_leaf(self, x: int, y: int, flip=False, vertical=False):
        orange_rect = pygame.Rect(x - 38, y - 28, 78, 54)
        leaf_rect = pygame.Rect(x - 4, y - 82, 90, 52)
        if flip:
            orange_rect.x -= 20
            leaf_rect.x -= 90
        if vertical:
            orange_rect = pygame.Rect(x - 32, y - 44, 64, 88)
            leaf_rect = pygame.Rect(x + 14, y - 18, 96, 54)
        pygame.draw.ellipse(self.screen, DEVICE_TRIM, orange_rect)
        pygame.draw.ellipse(self.screen, (129, 231, 54), leaf_rect)

    def draw_lcd_frame(self, rect: pygame.Rect):
        pygame.draw.rect(self.screen, (33, 24, 22), rect.inflate(10, 10))
        pygame.draw.rect(self.screen, LCD_BG, rect)
        for y in range(rect.y + 14, rect.bottom - 12, 26):
            for x in range(rect.x + 14, rect.right - 12, 30):
                pygame.draw.rect(self.screen, LCD_GRID, (x, y, 8, 8), 1)
                pygame.draw.line(self.screen, LCD_GRID, (x + 4, y + 8), (x + 4, y + 15), 2)
                pygame.draw.circle(self.screen, LCD_GRID, (x + 11, y + 10), 3, 1)
        pygame.draw.rect(self.screen, LCD_FRAME, rect, width=5)

    def draw_top_status_strip(self, state: TamagotchiState, rect: pygame.Rect, title: str):
        strip = pygame.Rect(rect.x + 20, rect.y + 14, rect.width - 40, 46)
        pygame.draw.rect(self.screen, (255, 243, 250), strip)
        pygame.draw.rect(self.screen, (49, 29, 25), strip, width=3)

        phase_box = pygame.Rect(strip.x + 10, strip.y + 7, 34, 32)
        clock_box = pygame.Rect(strip.x + 54, strip.y + 7, 34, 32)
        title_box = pygame.Rect(strip.x + 100, strip.y + 5, strip.width - 110, 36)
        pygame.draw.rect(self.screen, (255, 251, 244), phase_box)
        pygame.draw.rect(self.screen, (49, 29, 25), phase_box, width=2)
        pygame.draw.rect(self.screen, (255, 251, 244), clock_box)
        pygame.draw.rect(self.screen, (49, 29, 25), clock_box, width=2)
        pygame.draw.rect(self.screen, (255, 251, 244), title_box)
        pygame.draw.rect(self.screen, (49, 29, 25), title_box, width=2)

        self.draw_phase_icon(state.get_time_phase(), phase_box)
        self.draw_clock_icon(state.age, clock_box)
        font = self.assets.get_font("small")
        text = font.render(title, True, (63, 34, 29))
        self.screen.blit(text, text.get_rect(center=title_box.center))

    def draw_bottom_menu_strip(self, rect: pygame.Rect):
        strip = pygame.Rect(rect.x + 18, rect.bottom - 56, rect.width - 36, 44)
        pygame.draw.rect(self.screen, (255, 243, 250), strip)
        pygame.draw.rect(self.screen, (49, 29, 25), strip, width=3)

    def draw_phase_icon(self, phase: str, rect: pygame.Rect):
        center = rect.center
        if phase == "morning":
            pygame.draw.circle(self.screen, (255, 165, 55), center, 8)
            for dx, dy in ((0, -13), (9, -9), (13, 0), (9, 9), (0, 13), (-9, 9), (-13, 0), (-9, -9)):
                pygame.draw.line(self.screen, (255, 165, 55), center, (center[0] + dx, center[1] + dy), 2)
        elif phase == "afternoon":
            pygame.draw.circle(self.screen, (255, 196, 67), center, 9)
            cloud = pygame.Rect(center[0] - 12, center[1] + 2, 24, 10)
            pygame.draw.ellipse(self.screen, (248, 248, 248), cloud)
            pygame.draw.ellipse(self.screen, (49, 29, 25), cloud, width=1)
        elif phase == "evening":
            pygame.draw.circle(self.screen, (255, 143, 68), center, 9)
            pygame.draw.arc(self.screen, (49, 29, 25), (center[0] - 8, center[1] - 2, 18, 16), math.radians(12), math.radians(155), 2)
        else:
            pygame.draw.circle(self.screen, (253, 248, 211), center, 9)
            pygame.draw.circle(self.screen, (49, 29, 25), center, 9, 1)
            pygame.draw.circle(self.screen, (255, 251, 244), (center[0] + 4, center[1] - 1), 8)
            pygame.draw.circle(self.screen, (49, 29, 25), (center[0] - 7, center[1] - 9), 1)
            pygame.draw.circle(self.screen, (49, 29, 25), (center[0] - 2, center[1] - 12), 1)

    def draw_clock_icon(self, age: float, rect: pygame.Rect):
        cx, cy = rect.center
        pygame.draw.circle(self.screen, (255, 251, 244), (cx, cy), 11)
        pygame.draw.circle(self.screen, (49, 29, 25), (cx, cy), 11, 2)
        hour_step = int(age) % 12
        minute_step = int(age * 3) % 12
        hour_angle = math.radians(hour_step * 30 - 90)
        minute_angle = math.radians(minute_step * 30 - 90)
        pygame.draw.line(self.screen, (49, 29, 25), (cx, cy), (cx + int(math.cos(hour_angle) * 5), cy + int(math.sin(hour_angle) * 5)), 3)
        pygame.draw.line(self.screen, (49, 29, 25), (cx, cy), (cx + int(math.cos(minute_angle) * 8), cy + int(math.sin(minute_angle) * 8)), 2)

    def draw_menu_icon(self, action: str, rect: pygame.Rect, active=False):
        color = (57, 33, 28)
        accent = (93, 205, 62) if active else (255, 149, 45)
        cx, cy = rect.center
        if action == "home":
            pygame.draw.polygon(self.screen, color, [(cx - 10, cy + 3), (cx, cy - 9), (cx + 10, cy + 3)], 2)
            pygame.draw.rect(self.screen, color, (cx - 8, cy + 2, 16, 10), 2)
        elif action == "meal":
            pygame.draw.line(self.screen, color, (cx - 9, cy - 10), (cx - 9, cy + 10), 2)
            pygame.draw.line(self.screen, color, (cx - 13, cy - 10), (cx - 13, cy - 2), 2)
            pygame.draw.line(self.screen, color, (cx - 9, cy - 10), (cx - 9, cy - 2), 2)
            pygame.draw.line(self.screen, color, (cx - 5, cy - 10), (cx - 5, cy - 2), 2)
            pygame.draw.arc(self.screen, color, (cx + 1, cy - 10, 10, 22), math.radians(270), math.radians(90), 2)
        elif action == "toilet":
            pygame.draw.rect(self.screen, color, (cx - 8, cy - 8, 12, 10), 2)
            pygame.draw.line(self.screen, color, (cx + 4, cy - 2), (cx + 8, cy + 6), 2)
            pygame.draw.arc(self.screen, color, (cx - 4, cy + 2, 16, 10), 0, math.pi, 2)
        elif action == "sleep":
            pygame.draw.arc(self.screen, color, (cx - 10, cy - 8, 18, 18), math.radians(60), math.radians(300), 2)
            pygame.draw.circle(self.screen, (255, 251, 244), (cx - 1, cy - 1), 6)
            pygame.draw.circle(self.screen, accent, (cx + 8, cy - 8), 2)
            pygame.draw.circle(self.screen, accent, (cx + 12, cy - 3), 2)
        elif action == "doctor":
            pygame.draw.rect(self.screen, color, (cx - 10, cy - 10, 20, 20), 2)
            pygame.draw.line(self.screen, color, (cx, cy - 6), (cx, cy + 6), 3)
            pygame.draw.line(self.screen, color, (cx - 6, cy), (cx + 6, cy), 3)
        elif action == "battle":
            pygame.draw.arc(self.screen, color, (cx - 10, cy - 2, 20, 14), math.radians(200), math.radians(340), 2)
            pygame.draw.line(self.screen, color, (cx + 2, cy - 8), (cx + 10, cy + 8), 2)
            pygame.draw.line(self.screen, color, (cx - 4, cy - 8), (cx + 2, cy + 8), 2)
        elif action == "shop":
            pygame.draw.rect(self.screen, color, (cx - 10, cy - 5, 20, 14), 2)
            pygame.draw.arc(self.screen, color, (cx - 8, cy - 12, 16, 14), math.pi, math.tau, 2)
        pygame.draw.rect(self.screen, accent, (rect.x + 3, rect.bottom - 5, rect.width - 6, 2))

    def draw_sidebar(self, state: TamagotchiState, rect: pygame.Rect):
        # ステータス欄を廃止したため、互換用の no-op にしておく。
        return
    def draw_ailments(self, state: TamagotchiState, x: int, y: int, width: int, compact=False):
        font = self.assets.get_font("tiny" if compact else "small")
        active = state.active_ailments()
        label = "病気なし" if not active else " / ".join(AILMENT_LABELS[k] for k in active)
        color = HEALTH_COLOR if not active else ALERT_COLOR
        pill_h = 28 if compact else 34
        pill = pygame.Rect(x, y, width, pill_h)
        pygame.draw.rect(self.screen, (255, 252, 234), pill)
        pygame.draw.rect(self.screen, color, pill, width=2)
        surf = font.render(label, True, color)
        self.screen.blit(surf, surf.get_rect(center=pill.center))

    def draw_progress_bar(self, label, value, color, x, y, width, compact=False):
        font = self.assets.get_font("tiny" if compact else "small")
        value = max(0, min(100, value))
        lbl = font.render(f"{label} {int(value)}", True, TEXT)
        self.screen.blit(lbl, (x, y))
        bar_y = y + (13 if compact else 22)
        bar_h = 6 if compact else 14
        bar_rect = pygame.Rect(x, bar_y, width, bar_h)
        pygame.draw.rect(self.screen, BAR_BG, bar_rect, border_radius=bar_h // 2)
        fill_w = int(bar_rect.width * (value / 100.0))
        if fill_w > 0:
            pygame.draw.rect(self.screen, color, (x, bar_y, fill_w, bar_h), border_radius=bar_h // 2)

    def draw_main_panel(self, rect: pygame.Rect, title: str):
        pygame.draw.rect(self.screen, SHADOW, rect.move(5, 5))
        pygame.draw.rect(self.screen, (255, 246, 230), rect)
        self.draw_forest_backdrop(rect.inflate(-8, -54))
        pygame.draw.rect(self.screen, (49, 29, 25), rect, width=3)
        font = self.assets.get_font("small" if rect.width < 500 else "body")
        heading = font.render(title, True, TEXT)
        label_rect = pygame.Rect(rect.x + 40, rect.y + 8, rect.width - 80, 32)
        pygame.draw.rect(self.screen, (255, 250, 242), label_rect)
        pygame.draw.rect(self.screen, (49, 29, 25), label_rect, width=2)
        self.screen.blit(heading, heading.get_rect(center=label_rect.center))

    def draw_forest_backdrop(self, rect: pygame.Rect):
        if rect.width <= 0 or rect.height <= 0:
            return
        field = pygame.Rect(rect.x, rect.y + 44, rect.width, max(1, rect.height - 44))
        pygame.draw.rect(self.screen, (255, 251, 241), field)
        ground = pygame.Rect(field.x, field.bottom - 44, field.width, 44)
        pygame.draw.rect(self.screen, (233, 204, 151), ground)
        for i in range(0, field.width, 54):
            trunk_x = field.x + i + 18
            pygame.draw.rect(self.screen, (169, 121, 80), (trunk_x, field.y, 15, ground.top - field.y))
            pygame.draw.line(self.screen, (214, 180, 130), (trunk_x + 4, field.y + 4), (trunk_x + 4, ground.top - 4), 2)
            vine_x = field.x + i + 42
            pygame.draw.line(self.screen, (73, 218, 57), (vine_x, field.y + 4), (vine_x - 18, ground.top - 8), 5)
            pygame.draw.arc(self.screen, (220, 74, 94), (vine_x - 12, field.y + 46, 30, 28), 0, math.radians(300), 3)
        for i in range(0, field.width, 14):
            x = field.x + i
            y = ground.y + (i % 11)
            pygame.draw.line(self.screen, (93, 196, 75), (x, y), (x + 5, y - 18), 2)
        for i in range(0, ground.width, 8):
            color = (192, 147, 91) if i % 16 else (142, 95, 62)
            pygame.draw.line(self.screen, color, (ground.x + i, ground.y + 6), (ground.x + i + 2, ground.y + 8), 2)

    def estimate_pet_sprite_size(self, img: pygame.Surface | None, state: TamagotchiState, rect: pygame.Rect) -> tuple[int, int]:
        if img is None:
            fallback = min(rect.width, rect.height, 96)
            return fallback, fallback
        sprite_w = max(90, rect.width // 3)
        sprite_h = max(84, rect.height - 10)
        if state.stage_id in {EGG_STAGE, BOILED_EGG_STAGE}:
            sprite_w = max(76, rect.width // 4)
            sprite_h = max(76, rect.height - 22)
        ratio = min(sprite_w / img.get_width(), sprite_h / img.get_height())
        return max(1, int(img.get_width() * ratio)), max(1, int(img.get_height() * ratio))

    def draw_pet(self, state: TamagotchiState, rect: pygame.Rect, anim_timer: float, position: pygame.Vector2 | None = None):
        stage_info = STAGES.get(state.stage_id, STAGES[EGG_STAGE])
        img = self.assets.get_image(stage_info["image"])

        if state.toilet_need >= 75 and state.stage_id not in {EGG_STAGE, BOILED_EGG_STAGE}:
            dust = self.assets.get_scaled_image("dust", (62, 62))
            if dust:
                self.screen.blit(dust, (rect.x + 22, rect.bottom - 64))

        if img:
            size = self.estimate_pet_sprite_size(img, state, rect)
            surf = self.scale_to_fit(img, size)
            bob = math.sin(anim_timer * 4.6) * 6 if state.alive else 0
            wobble = 0
            if state.stage_id == EGG_STAGE and state.warmth >= 50:
                wobble = math.sin(anim_timer * 14) * (3 + state.egg_warm_turns)
            if position is None:
                base_x = rect.centerx - surf.get_width() // 2
                base_y = rect.centery - surf.get_height() // 2
            else:
                base_x = int(position.x)
                base_y = int(position.y)
            draw_pos = pygame.Rect(base_x + int(wobble), base_y + int(bob), surf.get_width(), surf.get_height())
            shadow_rect = pygame.Rect(draw_pos.centerx - surf.get_width() // 3, draw_pos.bottom - 10, surf.get_width() * 2 // 3, 14)
            pygame.draw.ellipse(self.screen, (202, 212, 220), shadow_rect)
            self.screen.blit(surf, draw_pos)
        else:
            pygame.draw.circle(self.screen, (100, 100, 100), rect.center, 50)
            draw_pos = pygame.Rect(rect.centerx - 50, rect.centery - 50, 100, 100)

        self.draw_pet_overlays(state, draw_pos, anim_timer)

    def draw_pet_overlays(self, state: TamagotchiState, rect: pygame.Rect, anim_timer: float):
        if state.stage_id in {EGG_STAGE, BOILED_EGG_STAGE}:
            return
        if any(state.ailments.values()):
            zun = self.assets.get_scaled_image("zun", (min(140, rect.width), min(78, rect.height)))
            if zun:
                #zun.set_alpha(130)
                self.screen.blit(zun, zun.get_rect(center=(rect.centerx, rect.y + 26)))
        if state.ailments.get("cold"):
            mask = self.assets.get_scaled_image("mask", (82, 50))
            if mask:
                self.screen.blit(mask, mask.get_rect(center=(rect.centerx, rect.centery + 26)))
        if state.ailments.get("insomnia"):
            x = rect.centerx + rect.width // 3
            y = rect.centery - rect.height // 2
            for i in range(3):
                start = (x + i * 12, y + i * 15 + math.sin(anim_timer * 5 + i) * 4)
                end = (start[0] + 12, start[1] + 22)
                pygame.draw.line(self.screen, SICK_COLOR, start, end, 4)
        if state.ailments.get("food_poisoning"):
            pygame.draw.circle(self.screen, (*SLIME_COLOR, 90), (rect.centerx - rect.width // 3, rect.bottom - 24), 22)

    def draw_message_box(self, messages, rect):
        pygame.draw.rect(self.screen, SHADOW, rect.move(4, 4))
        pygame.draw.rect(self.screen, (255, 247, 236), rect)
        pygame.draw.rect(self.screen, (49, 29, 25), rect, width=3)
        y = rect.y + 9
        compact = rect.height < 90
        font = self.assets.get_font("tiny" if compact else "small")
        line_height = 18 if compact else 21
        max_messages = 4 if compact else 5
        for msg in messages[-max_messages:]:
            for line in self.wrap_text(msg["text"], font, rect.width - 30):
                if y + line_height > rect.bottom - 8:
                    return
                surf = font.render(line, True, msg["color"])
                self.screen.blit(surf, (rect.x + 15, y))
                y += line_height

    def draw_button(self, button, hover_pos, focused=False):
        is_hover = button.rect.collidepoint(hover_pos)
        color = blend_color(button.color, (255, 255, 255), 0.2) if is_hover else button.color
        pygame.draw.rect(self.screen, SHADOW, button.rect.move(3, 4))
        pygame.draw.rect(self.screen, (49, 29, 25), button.rect)
        pygame.draw.rect(self.screen, color, button.rect.inflate(-5, -5))
        if focused:
            pygame.draw.rect(self.screen, DEVICE_TRIM, button.rect.inflate(5, 5), width=3)

        if abs(button.rect.width - button.rect.height) <= 6 and button.rect.width <= 46:
            self.draw_menu_icon(button.action, button.rect.inflate(-6, -6), active=focused or is_hover)
            return

        font = self.assets.get_font("tiny" if button.rect.height < 32 else "small")
        text = font.render(button.label, True, TEXT)
        if text.get_width() > button.rect.width - 14:
            font = self.assets.get_font("tiny")
            short = button.label[:8] + "…" if len(button.label) > 8 else button.label
            text = font.render(short, True, TEXT)
        self.screen.blit(text, text.get_rect(center=button.rect.center))

    def draw_hardware_button(self, button, hover_pos, focused=False):
        is_hover = button.rect.collidepoint(hover_pos)
        color = blend_color(HARDWARE_BUTTON, (255, 255, 255), 0.18) if is_hover else HARDWARE_BUTTON
        pygame.draw.ellipse(self.screen, (126, 88, 85), button.rect.move(4, 6))
        pygame.draw.ellipse(self.screen, HARDWARE_BUTTON_EDGE, button.rect)
        pygame.draw.ellipse(self.screen, color, button.rect.inflate(-8, -8))
        if focused:
            pygame.draw.ellipse(self.screen, (255, 252, 226), button.rect.inflate(8, 8), width=3)
        font = self.assets.get_font("small" if len(button.label) <= 2 else "tiny")
        text = font.render(button.label, True, (255, 247, 226))
        self.screen.blit(text, text.get_rect(center=button.rect.center))

    def draw_focus_ring(self, rect: pygame.Rect):
        pygame.draw.rect(self.screen, DEVICE_TRIM, rect.inflate(8, 8), width=3)

    def draw_food_menu(
        self,
        food_keys: list[str],
        start_x: int,
        start_y: int,
        state: TamagotchiState,
        selected_key: str | None = None,
    ) -> dict[str, pygame.Rect]:
        """食事メニューを描画し、各アイテムの矩形を返す"""
        rects = {}
        if not food_keys:
            self.draw_center_note("ここではまだ食べられない。", pygame.Rect(start_x, start_y, 290, 90))
            return rects

        card_w = 70
        card_h = 88
        gap = 6
        for i, key in enumerate(food_keys):
            rect = pygame.Rect(start_x + i * (card_w + gap), start_y, card_w, card_h)
            rects[key] = rect

            selected = key == selected_key
            pygame.draw.rect(self.screen, ITEM_CARD, rect, border_radius=15)
            border_color = DROP_ZONE if selected else ITEM_BORDER
            border_width = 4 if selected else 2
            pygame.draw.rect(self.screen, border_color, rect, width=border_width, border_radius=15)

            img_key = FOOD_VISUALS.get(key)
            if img_key:
                img = self.assets.get_image(img_key)
                if img:
                    surf = self.scale_to_fit(img, (48, 36))
                    self.screen.blit(surf, surf.get_rect(center=(rect.centerx, rect.y + 29)))

            food = FOOD_LIBRARY[key]
            count_label = "∞" if not food.get("counted") else str(state.inventory.get(key, 0))
            tiny = self.assets.get_font("tiny")
            name = tiny.render(food["name"], True, TEXT)
            count = tiny.render(f"所持 {count_label}", True, SUBTEXT)
            self.screen.blit(name, name.get_rect(center=(rect.centerx, rect.y + 61)))
            self.screen.blit(count, count.get_rect(center=(rect.centerx, rect.y + 78)))
        return rects

    def draw_shop(self, state: TamagotchiState, rect: pygame.Rect):
        font = self.assets.get_font("tiny" if rect.width < 500 else "small")
        x = rect.x
        items = list(SHOP_PRICES.items())
        gap = 6
        card_w = min(126, (rect.width - gap * (len(items) - 1)) // max(1, len(items)))
        for i, (key, price) in enumerate(items):
            card = pygame.Rect(x + i * (card_w + gap), rect.y, card_w, rect.height)
            pygame.draw.rect(self.screen, ITEM_CARD, card, border_radius=14)
            pygame.draw.rect(self.screen, ITEM_BORDER, card, width=2, border_radius=14)
            img_key = "halo" if key == "halo" else FOOD_VISUALS[key]
            img = self.assets.get_image(img_key)
            if img:
                surf = self.scale_to_fit(img, (54, 40))
                self.screen.blit(surf, surf.get_rect(center=(card.centerx, card.y + 28)))
            name = "天使の輪" if key == "halo" else FOOD_LIBRARY[key]["name"]
            name_s = font.render(name, True, TEXT)
            price_label = f"{price}G x{state.inventory.get(key, 0)}" if card.width < 80 else f"{price}G / 所持 {state.inventory.get(key, 0)}"
            price_s = font.render(price_label, True, GOLD_COLOR)
            self.screen.blit(name_s, name_s.get_rect(center=(card.centerx, card.y + 58)))
            self.screen.blit(price_s, price_s.get_rect(center=(card.centerx, card.y + 76)))

    def draw_battle_scene(self, state: TamagotchiState, rect: pygame.Rect, anim_timer: float):
        field = pygame.Rect(rect.x, rect.y, rect.width, rect.height)
        for y in range(field.top, field.bottom):
            ratio = (y - field.top) / max(1, field.height)
            color = blend_color(BATTLE_FIELD_TOP, BATTLE_FIELD_BOTTOM, ratio)
            pygame.draw.line(self.screen, color, (field.x, y), (field.right, y))
        pygame.draw.rect(self.screen, RPG_WINDOW_MID, field, width=3, border_radius=18)

        slime = self.assets.get_image("slime_enemy")
        if slime:
            surf = self.scale_to_fit(slime, (70, 70))
            bob = math.sin(anim_timer * 5) * 5
            self.screen.blit(surf, surf.get_rect(center=(field.centerx + field.width * 0.28, field.centery + bob - 4)))
        pet_label = self.assets.get_font("small").render("VS", True, (246, 248, 255))
        self.screen.blit(pet_label, pet_label.get_rect(center=(field.centerx, field.centery)))

        # stateに保存された値を表示するだけ（これなら数字が固定される）
        info = self.assets.get_font("tiny").render(
            f"敵攻撃力{int(5+state.slime_attack)} / 汚染度 +8", True, (246, 248, 255)
        )
        
        self.screen.blit(info, info.get_rect(center=(field.centerx, field.bottom - 28)))

    def draw_care_prop(self, image_key: str, rect: pygame.Rect):
        img = self.assets.get_image(image_key)
        if not img:
            return
        surf = self.scale_to_fit(img, (min(150, rect.width), min(105, rect.height)))
        self.screen.blit(surf, surf.get_rect(center=rect.center))

    def draw_center_note(self, text: str, rect: pygame.Rect):
        font = self.assets.get_font("small" if rect.width < 300 else "body")
        surf = font.render(text, True, SUBTEXT)
        self.screen.blit(surf, surf.get_rect(center=rect.center))

    def draw_flash(self, alpha: int):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, alpha))
        self.screen.blit(overlay, (0, 0))

    def scale_to_fit(self, img: pygame.Surface, max_size: tuple[int, int]) -> pygame.Surface:
        max_w, max_h = max_size
        w, h = img.get_size()
        if w == 0 or h == 0:
            return img
        ratio = min(max_w / w, max_h / h)
        size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
        return pygame.transform.smoothscale(img, size)

    def wrap_text(self, text: str, font: pygame.font.Font, width: int) -> list[str]:
        lines = []
        current = ""
        for char in str(text):
            trial = current + char
            if current and font.size(trial)[0] > width:
                lines.append(current)
                current = char
            else:
                current = trial
        if current:
            lines.append(current)
        return lines
  
