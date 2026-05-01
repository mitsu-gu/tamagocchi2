from __future__ import annotations

import os
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pathlib
import random
import sys
import pygame

from constants import *
from entities import Button
from assets_manager import AssetManager
from state import TamagotchiState
from ui_renderer import UIRenderer


class TamagotchiGame:
    def __init__(self, save_path: pathlib.Path):
        pygame.init()
        pygame.display.set_caption("たまごっち")
        self.window = pygame.display.set_mode(self.get_initial_window_size(), pygame.RESIZABLE | pygame.DOUBLEBUF)
        self.canvas = pygame.Surface((WIDTH, HEIGHT)).convert()
        self.screen = self.canvas
        self.viewport = pygame.Rect(0, 0, *self.window.get_size())
        self.viewport_scale = 1.0
        self.update_viewport()
        self.clock = pygame.time.Clock()

        self.assets = AssetManager()
        self.state = TamagotchiState(save_path)
        self.renderer = UIRenderer(self.screen, self.assets)

        self.device_rect = pygame.Rect(170, 8, 660, 792)
        self.lcd_rect = pygame.Rect(245, 120, 510, 428)
        self.sidebar_rect = pygame.Rect(0, 0, 0, 0)
        self.main_rect = pygame.Rect(270, 198, 460, 266)
        self.pet_area = pygame.Rect(286, 236, 420, 136)
        self.scene_rect = pygame.Rect(318, 382, 364, 42)
        self.msg_rect = pygame.Rect(276, 560, 448, 64)

        self.current_page = "home"
        self.anim_timer = 0.0
        self.flash_timer = 0.0
        self.focus_index = 0
        self.tab_buttons: list[Button] = []
        self.action_buttons: list[Button] = []
        self.hardware_buttons: list[Button] = []
        self.food_rects: dict[str, pygame.Rect] = {}
        self.selected_food = None
        self.pet_position = pygame.Vector2(self.pet_area.centerx, self.pet_area.centery - 4)
        self.pet_velocity = pygame.Vector2(random.choice((-84.0, 84.0)), random.choice((-56.0, 56.0)))

        self.state.load_game()
        self.create_hardware_buttons()
        self.refresh_buttons()

    def get_initial_window_size(self):
        try:
            desktop_w, desktop_h = pygame.display.get_desktop_sizes()[0]
        except (pygame.error, IndexError):
            info = pygame.display.Info()
            desktop_w, desktop_h = info.current_w or WIDTH, info.current_h or HEIGHT

        max_w = max(720, desktop_w - 80)
        max_h = max(480, desktop_h - 140)
        scale = min(1.0, max_w / WIDTH, max_h / HEIGHT)
        return max(720, int(WIDTH * scale)), max(480, int(HEIGHT * scale))

    def update_viewport(self):
        window_w, window_h = self.window.get_size()
        scale = min(window_w / WIDTH, window_h / HEIGHT)
        view_w = max(1, int(WIDTH * scale))
        view_h = max(1, int(HEIGHT * scale))
        self.viewport = pygame.Rect((window_w - view_w) // 2, (window_h - view_h) // 2, view_w, view_h)
        self.viewport_scale = scale

    def to_logical_pos(self, pos):
        if not self.viewport.collidepoint(pos):
            return None
        x = int((pos[0] - self.viewport.x) / self.viewport_scale)
        y = int((pos[1] - self.viewport.y) / self.viewport_scale)
        return x, y

    def current_mouse_pos(self):
        return self.to_logical_pos(pygame.mouse.get_pos()) or (-10000, -10000)

    def present(self):
        self.window.fill((38, 46, 55))
        if self.viewport.size == (WIDTH, HEIGHT):
            self.window.blit(self.canvas, self.viewport.topleft)
        else:
            scaled = pygame.transform.smoothscale(self.canvas, self.viewport.size)
            self.window.blit(scaled, self.viewport.topleft)
        pygame.display.flip()

    def new_game(self):
        """新しいゲームを開始する"""
        self.state.reset_state(initial=True)
        self.current_page = "home"
        self.selected_food = None
        self.flash_timer = 0.0
        self.refresh_buttons()

    def get_food_keys(self):
        if not self.state.alive or self.state.completed:
            return []
        if self.state.stage_id == MARU_STAGE:
            return ["bottle"]
        if self.state.stage_id == KUCHI_STAGE:
            return ["sasami", "jiro", "boiled_egg", "slime_food"]
        return []

    def get_action_specs(self):
        if not self.state.alive:
            return [{"label": "リスタート", "action": "reset", "color": (216, 229, 244)}]

        if self.state.completed:
            return [{"label": "新しく育てる", "action": "reset", "color": (216, 229, 244)}]

        if self.current_page == "home":
            if self.state.stage_id == EGG_STAGE:
                return [
                    {"label": "毛布保温", "action": "blanket", "color": (245, 218, 156)},
                    {"label": "ヒーター", "action": "heater", "color": (247, 185, 129)},
                ]
            return [
                    {"label": "転がる", "action": "roll", "color": (227, 212, 247)},
                    {"label": "天使の輪", "action": "halo", "color": (247, 231, 143)},
                ]

        if self.current_page == "toilet":
            return [{"label": "トイレ", "action": "clean_toilet", "color": (201, 226, 250)}]

        if self.current_page == "sleep":
            return [
                {"label": "ベッドで寝る", "action": "sleep", "color": (209, 215, 247)},
                {"label": "毛布をかける", "action": "blanket", "color": (245, 218, 156)},
            ]

        if self.current_page == "doctor":
            return [
                {"label": "通院する", "action": "doctor", "color": (204, 236, 215)},
            ]

        if self.current_page == "battle":
            return [{"label": "体当たり", "action": "battle", "color": (207, 218, 252)}]

        if self.current_page == "shop":
            return [
                {"label": f"ささみ {SHOP_PRICES['sasami']}G", "action": "buy:sasami", "color": (236, 244, 219)},
                {"label": f"ジロー {SHOP_PRICES['jiro']}G", "action": "buy:jiro", "color": (247, 225, 190)},
                {"label": f"卵 {SHOP_PRICES['boiled_egg']}G", "action": "buy:boiled_egg", "color": (247, 236, 198)},
            ]

        if self.current_page == "meal" and self.get_food_keys():
            return [{"label": "食べる", "action": "eat_selected", "color": (245, 218, 156)}]

        return []
        

    def eat_selected_food(self):
        food_keys = self.get_food_keys()
        if self.selected_food not in food_keys:
            self.selected_food = None
            self.state.add_message("食べ物を選んでから食べよう。", SUBTEXT)
            return
        self.state.feed(self.selected_food)
        if self.selected_food not in self.get_food_keys():
            self.selected_food = None

    def perform_action(self, action):
        before_stage = self.state.stage_id
        if action == "roll":
            self.state.advance_growth_turn()
        elif action == "reset":
            self.state.reset_state(initial=True)
            self.current_page = "home"
            self.selected_food = None
        elif action == "blanket":
            self.state.warm_with_blanket()
        elif action == "heater":
            self.state.use_heater()
        elif action == "clean_toilet":
            self.state.clean_toilet()
        elif action == "sleep":
            self.state.sleep()
        elif action == "doctor":
            self.state.visit_doctor()
        elif action == "battle":
            self.state.battle_body_slam()
        elif action == "halo":
            self.state.use_halo()
        elif action == "eat_selected":
            self.eat_selected_food()
        elif action.startswith("buy:"):
            self.state.buy_item(action.split(":", 1)[1])

        if before_stage == EGG_STAGE and self.state.stage_id == MARU_STAGE:
            self.flash_timer = 0.65
        self.refresh_buttons()

    def create_tabs(self):
        self.tab_buttons = []
        start_x = 286
        tab_w = 42
        gap = 6
        for i, (page, (label, _title)) in enumerate(PAGE_INFO.items()):
            rect = pygame.Rect(start_x + i * (tab_w + gap), 492, tab_w, 42)
            color = TAB_ACTIVE if self.current_page == page else TAB_INACTIVE
            self.tab_buttons.append(Button(rect, label, page, color))

    def create_action_buttons(self):
        specs = self.get_action_specs()
        self.action_buttons = []
        start_x = 300
        start_y = 638
        btn_w = 110
        btn_h = 38
        gap = 12
        for i, spec in enumerate(specs):
            col = i % 4
            row = i // 4
            rect = pygame.Rect(start_x + col * (btn_w + gap), start_y + row * (btn_h + 10), btn_w, btn_h)
            self.action_buttons.append(Button(rect, spec["label"], spec["action"], spec["color"]))

    def create_hardware_buttons(self):
        y = 715
        self.hardware_buttons = [
            Button(pygame.Rect(358, y, 58, 58), "←", "nav_left", HARDWARE_BUTTON),
            Button(pygame.Rect(471, y - 7, 58, 58), "決定", "activate", HARDWARE_BUTTON),
            Button(pygame.Rect(584, y, 58, 58), "→", "nav_right", HARDWARE_BUTTON),
        ]

    def refresh_buttons(self):
        self.create_tabs()
        self.create_action_buttons()
        self.clamp_focus()

    def clamp_focus(self):
        focusables = self.get_focusables()
        if not focusables:
            self.focus_index = 0
            return
        self.focus_index = max(0, min(self.focus_index, len(focusables) - 1))

    def get_focusables(self):
        items = []
        for button in self.tab_buttons:
            items.append(("page", button.action, button.rect))
        if self.current_page == "meal":
            for key, rect in self.food_rects.items():
                items.append(("food", key, rect))
        for button in self.action_buttons:
            items.append(("action", button.action, button.rect))
        return items

    def current_focus_item(self):
        focusables = self.get_focusables()
        if not focusables:
            return None
        self.clamp_focus()
        return focusables[self.focus_index]

    def move_focus(self, step):
        focusables = self.get_focusables()
        if not focusables:
            return
        self.focus_index = (self.focus_index + step) % len(focusables)

    def activate_focused(self):
        item = self.current_focus_item()
        if item is None:
            return
        kind, action, _rect = item
        if kind == "page":
            self.select_page(action)
        elif kind == "food":
            self.selected_food = action
            self.refresh_buttons()
        elif kind == "action":
            self.perform_action(action)

    def select_page(self, page):
        if page != "meal":
            self.selected_food = None
        self.current_page = page
        self.refresh_buttons()

    def handle_hardware_action(self, action):
        if action == "nav_left":
            self.move_focus(-1)
        elif action == "nav_right":
            self.move_focus(1)
        elif action == "activate":
            self.activate_focused()

    def run_smoke_test(self):
        """簡易的な自動テスト"""
        print("Running smoke test...")
        self.state.reset_state(initial=True)
        for _ in range(5):
            self.state.warm_with_blanket()
        assert self.state.stage_id == MARU_STAGE
        self.current_page = "meal"
        for _ in range(MARU_TURN_LIMIT):
            self.selected_food = "bottle"
            self.perform_action("eat_selected")
        assert self.state.stage_id == KUCHI_STAGE
        assert not self.state.completed
        self.state.advance_growth_turn()
        assert self.state.stage_id == KUCHI_STAGE
        assert not self.state.completed
        self.selected_food = "sasami"
        self.perform_action("eat_selected")
        assert self.state.stage_id == KUCHI_STAGE
        self.state.hp = 100.0
        self.state.health = 100.0
        self.state.energy = 100.0
        self.state.satiety = 100.0
        self.state.toilet_need = 0.0
        self.state.stress = 0.0
        self.state.slime_pollution = 0.0
        before_hp = self.state.hp
        before_health = self.state.health
        self.state.battle_body_slam()
        assert self.state.hp < before_hp
        assert self.state.health == before_health
        self.state.stage_turns = FINAL_TURN_LIMIT - 1
        self.state.hp = 100.0
        self.state.health = 100.0
        self.state.energy = 100.0
        self.state.satiety = 100.0
        self.state.toilet_need = 0.0
        self.state.stress = 0.0
        self.state.advance_growth_turn()
        assert self.state.is_final_stage()
        assert self.state.completed
        print("Smoke test passed.")

    def update(self, dt):
        """ゲーム状態の更新"""
        self.anim_timer += dt
        self.flash_timer = max(0.0, self.flash_timer - dt)
        self.update_pet_motion(dt)

    def update_pet_motion(self, dt):
        if self.current_page == "battle":
            self.pet_position.update(self.pet_area.centerx - 92, self.pet_area.centery - 6)
            return

        stage_info = STAGES.get(self.state.stage_id, STAGES[EGG_STAGE])
        image = self.assets.get_image(stage_info["image"])
        sprite_w, sprite_h = self.renderer.estimate_pet_sprite_size(image, self.state, self.pet_area)
        bounds = pygame.Rect(
            self.pet_area.x,
            self.pet_area.y,
            max(24, self.pet_area.width - sprite_w),
            max(24, self.pet_area.height - sprite_h),
        )

        if not bounds.collidepoint(int(self.pet_position.x), int(self.pet_position.y)):
            self.pet_position.update(bounds.centerx, bounds.centery)

        self.pet_position += self.pet_velocity * dt

        bounced = False
        if self.pet_position.x <= bounds.left:
            self.pet_position.x = bounds.left
            self.pet_velocity.x = abs(self.pet_velocity.x)
            bounced = True
        elif self.pet_position.x >= bounds.right:
            self.pet_position.x = bounds.right
            self.pet_velocity.x = -abs(self.pet_velocity.x)
            bounced = True

        if self.pet_position.y <= bounds.top:
            self.pet_position.y = bounds.top
            self.pet_velocity.y = abs(self.pet_velocity.y)
            bounced = True
        elif self.pet_position.y >= bounds.bottom:
            self.pet_position.y = bounds.bottom
            self.pet_velocity.y = -abs(self.pet_velocity.y)
            bounced = True

        if bounced:
            self.pet_velocity *= 1.0 + random.uniform(-0.06, 0.06)

    def handle_mouse_down(self, pos):
        for b in self.hardware_buttons:
            if b.rect.collidepoint(pos):
                self.handle_hardware_action(b.action)
                return

        if self.current_page == "meal":
            for key, rect in self.food_rects.items():
                if rect.collidepoint(pos):
                    self.selected_food = key
                    self.refresh_buttons()
                    return

        for b in self.tab_buttons:
            if b.rect.collidepoint(pos):
                self.select_page(b.action)
                return

        for b in self.action_buttons:
            if b.rect.collidepoint(pos):
                self.perform_action(b.action)
                return

    def draw_page_content(self):
        title = PAGE_INFO.get(self.current_page, PAGE_INFO["home"])[1]
        self.renderer.draw_main_panel(self.main_rect, title)

        if self.current_page == "battle":
            self.renderer.draw_battle_scene(self.state, self.scene_rect, self.anim_timer)
        elif self.current_page == "toilet":
            self.renderer.draw_care_prop("toilet", self.scene_rect.inflate(-42, -18))
            broom = self.assets.get_scaled_image("broom", (58, 58))
            if broom:
                self.screen.blit(broom, (self.scene_rect.right - 72, self.scene_rect.bottom - 62))
        elif self.current_page == "sleep":
            self.renderer.draw_care_prop("bed", self.scene_rect.inflate(-36, -18))
            blanket = self.assets.get_scaled_image("blanket", (82, 48))
            if blanket:
                self.screen.blit(blanket, (self.scene_rect.x + 16, self.scene_rect.bottom - 46))
        elif self.current_page == "doctor":
            self.renderer.draw_care_prop("mask", self.scene_rect.inflate(-50, -22))
        elif self.current_page == "shop":
            self.renderer.draw_shop(self.state, pygame.Rect(340, 340, 320, 88))
        elif self.current_page == "meal":
            self.food_rects = self.renderer.draw_food_menu(
                self.get_food_keys(), 336, 338, self.state, self.selected_food
            )
        else:
            if self.state.stage_id == EGG_STAGE:
                self.renderer.draw_care_prop("blanket", self.scene_rect.inflate(-42, -24))
                heater = self.assets.get_scaled_image("heater", (58, 84))
                if heater:
                    self.screen.blit(heater, (self.scene_rect.right - 66, self.scene_rect.y + 2))
            elif self.state.completed:
                self.renderer.draw_center_note("育成完了", self.scene_rect)
            else:
                self.renderer.draw_center_note("お世話を選んで育てよう", self.scene_rect)

        if self.current_page != "meal":
            self.food_rects = {}
            self.selected_food = None

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            m_pos = self.current_mouse_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.state.save_game()
                    return
                if event.type == pygame.VIDEORESIZE:
                    self.window = pygame.display.set_mode(
                        (max(720, event.w), max(480, event.h)),
                        pygame.RESIZABLE | pygame.DOUBLEBUF,
                    )
                    self.update_viewport()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    logical_pos = self.to_logical_pos(event.pos)
                    if logical_pos:
                        self.handle_mouse_down(logical_pos)
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.handle_hardware_action("nav_left")
                    elif event.key == pygame.K_RIGHT:
                        self.handle_hardware_action("nav_right")
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.handle_hardware_action("activate")

            self.update(dt)
            self.state.update_condition_flags()

            self.renderer.draw_background()
            self.renderer.draw_device_shell(self.device_rect)
            self.renderer.draw_lcd_frame(self.lcd_rect)
            title = PAGE_INFO.get(self.current_page, PAGE_INFO["home"])[1]
            self.renderer.draw_top_status_strip(self.state, self.lcd_rect, title)
            self.renderer.draw_bottom_menu_strip(self.lcd_rect)
            self.draw_page_content()
            self.renderer.draw_pet(self.state, self.pet_area, self.anim_timer, self.pet_position)
            self.renderer.draw_message_box(self.state.messages, self.msg_rect)

            focus_item = self.current_focus_item()
            focus_rect = focus_item[2] if focus_item else None
            for b in self.action_buttons:
                self.renderer.draw_button(b, m_pos, focused=(focus_rect == b.rect))
            for b in self.tab_buttons:
                self.renderer.draw_button(b, m_pos, focused=(focus_rect == b.rect))
            if focus_item and focus_item[0] == "food":
                self.renderer.draw_focus_ring(focus_item[2])
            for b in self.hardware_buttons:
                self.renderer.draw_hardware_button(b, m_pos)

            if self.flash_timer > 0:
                self.renderer.draw_flash(int(230 * (self.flash_timer / 0.65)))

            self.present()


def main():
    if "--smoke-test" in sys.argv:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    game = TamagotchiGame(SAVE_FILE)
    if "--new" in sys.argv:
        game.new_game()
    if "--smoke-test" in sys.argv:
        game.run_smoke_test()
        pygame.quit()
        return
    game.run()


if __name__ == "__main__":
    main()
