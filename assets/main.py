from __future__ import annotations

import os
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import math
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

        self.device_rect = pygame.Rect(190, 20, 820, 920)
        self.lcd_rect = pygame.Rect(285, 145, 630, 560)
        self.sidebar_rect = pygame.Rect(0, 0, 0, 0)
        self.main_rect = pygame.Rect(315, 225, 570, 310)
        self.pet_area = pygame.Rect(340, 280, 500, 170)
        self.scene_rect = pygame.Rect(370, 475, 460, 50)
        self.msg_rect = pygame.Rect(325, 545, 550, 58)

        self.current_page = "home"
        self.anim_timer = 0.0
        self.flash_timer = 0.0
        self.focus_area = "tabs"
        self.focus_index = 0
        self.tab_buttons: list[Button] = []
        self.action_buttons: list[Button] = []
        self.execute_button: Button | None = None
        self.hardware_buttons: list[Button] = []
        self.food_rects: dict[str, pygame.Rect] = {}
        self.selected_food = None
        self.pet_position = pygame.Vector2(self.pet_area.centerx, self.pet_area.centery - 4)
        self.pet_velocity = pygame.Vector2(random.choice((-84.0, 84.0)), random.choice((-56.0, 56.0)))
        self.pet_walk_direction = random.choice((-1, 1))
        self.pet_pause_timer = 0.0
        self.pet_facing = 1
        self.pet_look_timer = 0.0
        self.pet_look_direction = self.pet_facing
        self.feed_fx: dict | None = None
        self.battle_fx_timer = 0.0

        self.state.load_game()
        self.create_hardware_buttons()
        self.refresh_buttons()

    def get_active_pet_area(self):
        if self.current_page == "meal":
            return pygame.Rect(710, 312, 145, 105)
        if self.current_page == "sleep":
            return pygame.Rect(694, 310, 150, 108)
        if self.current_page == "doctor":
            return pygame.Rect(694, 310, 150, 108)
        if self.current_page == "battle":
            return pygame.Rect(408, 328, 150, 108)
        return self.pet_area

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
        self.start_feed_fx(self.selected_food)
        self.state.feed(self.selected_food)
        if self.selected_food not in self.get_food_keys():
            self.selected_food = None

    def start_feed_fx(self, food_key: str):
        food = FOOD_LIBRARY.get(food_key)
        if not food:
            return
        if food.get("counted") and self.state.inventory.get(food_key, 0) <= 0:
            return
        source_rect = self.food_rects.get(food_key)
        source = pygame.Vector2(source_rect.center if source_rect else (430, 446))
        target = pygame.Vector2(self.get_pet_mouth_pos())
        self.feed_fx = {
            "food": food_key,
            "source": source,
            "target": target,
            "timer": 0.0,
            "duration": 0.75,
        }

    def get_pet_mouth_pos(self):
        active_area = self.get_active_pet_area()
        stage_info = STAGES.get(self.state.stage_id, STAGES[EGG_STAGE])
        image = self.assets.get_image(stage_info["image"])
        sprite_w, sprite_h = self.renderer.estimate_pet_sprite_size(image, self.state, active_area)
        if self.state.stage_id in {EGG_STAGE, BOILED_EGG_STAGE}:
            return active_area.center
        mouth_x = self.pet_position.x + sprite_w * (0.32 if self.pet_facing >= 0 else 0.68)
        mouth_y = self.pet_position.y + sprite_h * 0.52
        return int(mouth_x), int(mouth_y)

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
            self.battle_fx_timer = 0.82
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
        start_x = 315
        tab_w = 56
        gap = 8
        for i, (page, (label, _title)) in enumerate(PAGE_INFO.items()):
            rect = pygame.Rect(start_x + i * (tab_w + gap), 642, tab_w, 54)
            color = TAB_ACTIVE if self.current_page == page else TAB_INACTIVE
            self.tab_buttons.append(Button(rect, label, page, color))

    def create_execute_button(self):
        self.execute_button = Button(pygame.Rect(792, 642, 86, 54), "実行", "activate", (255, 223, 152))

    def create_action_buttons(self):
        specs = self.get_action_specs()
        self.action_buttons = []
        btn_w = 130
        btn_h = 44
        gap = 12
        row_gap = 8
        max_cols = 4
        rows = (len(specs) + max_cols - 1) // max_cols if specs else 0
        start_y = self.main_rect.bottom - 9 - rows * btn_h - max(0, rows - 1) * row_gap
        for i, spec in enumerate(specs):
            row = i // max_cols
            col = i % max_cols
            row_count = min(max_cols, len(specs) - row * max_cols)
            total_w = row_count * btn_w + max(0, row_count - 1) * gap
            start_x = self.main_rect.centerx - total_w // 2
            rect = pygame.Rect(start_x + col * (btn_w + gap), start_y + row * (btn_h + row_gap), btn_w, btn_h)
            self.action_buttons.append(Button(rect, spec["label"], spec["action"], spec["color"]))

    def create_hardware_buttons(self):
        y = 858
        self.hardware_buttons = [
            Button(pygame.Rect(448, y, 66, 66), "→", "nav_right", HARDWARE_BUTTON),
            Button(pygame.Rect(567, y - 8, 66, 66), "決定", "activate", HARDWARE_BUTTON),
            Button(pygame.Rect(686, y, 66, 66), "×", "cancel", HARDWARE_BUTTON),
        ]

    def refresh_buttons(self):
        self.create_tabs()
        self.create_execute_button()
        self.create_action_buttons()
        self.clamp_focus()

    def get_tab_focusables(self):
        return [("page", button.action, button.rect) for button in self.tab_buttons]

    def get_action_focusables(self):
        return [("action", button.action, button.rect) for button in self.action_buttons]

    def current_page_tab_index(self):
        for i, button in enumerate(self.tab_buttons):
            if button.action == self.current_page:
                return i
        return 0

    def focus_tabs(self):
        self.focus_area = "tabs"
        self.focus_index = self.current_page_tab_index()
        self.clamp_focus()

    def focus_actions(self):
        if self.action_buttons:
            self.focus_area = "actions"
            self.focus_index = 0
        else:
            self.focus_tabs()
            return
        self.clamp_focus()

    def clamp_focus(self):
        if self.focus_area == "actions" and not self.get_action_focusables():
            self.focus_area = "tabs"
            self.focus_index = self.current_page_tab_index()
        focusables = self.get_focusables()
        if not focusables:
            self.focus_index = 0
            return
        self.focus_index = max(0, min(self.focus_index, len(focusables) - 1))

    def get_focusables(self):
        if self.focus_area == "actions":
            return self.get_action_focusables()
        return self.get_tab_focusables()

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
            self.focus_actions()
        elif kind == "action":
            self.perform_action(action)

    def select_page(self, page):
        if page != "meal":
            self.selected_food = None
        self.current_page = page
        self.refresh_buttons()

    def handle_hardware_action(self, action):
        if action == "nav_right":
            self.move_focus(1)
        elif action == "activate":
            self.activate_focused()
        elif action == "cancel":
            if self.focus_area == "actions":
                if self.current_page == "meal" and self.selected_food:
                    self.selected_food = None
                    self.refresh_buttons()
                self.focus_tabs()
            elif self.current_page != "home":
                self.select_page("home")
                self.focus_tabs()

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
        self.battle_fx_timer = max(0.0, self.battle_fx_timer - dt)
        if self.feed_fx:
            self.feed_fx["timer"] += dt
            if self.feed_fx["timer"] >= self.feed_fx["duration"]:
                self.feed_fx = None
        self.update_pet_motion(dt)

    def update_pet_motion(self, dt):
        active_area = self.get_active_pet_area()

        if self.current_page == "battle":
            self.pet_position.update(active_area.centerx - 42, active_area.centery - 6)
            self.pet_facing = 1
            self.pet_look_timer = 0.0
            return

        stage_info = STAGES.get(self.state.stage_id, STAGES[EGG_STAGE])
        image = self.assets.get_image(stage_info["image"])
        sprite_w, sprite_h = self.renderer.estimate_pet_sprite_size(image, self.state, active_area)
        bounds = pygame.Rect(
            active_area.x,
            active_area.y,
            max(24, active_area.width - sprite_w),
            max(24, active_area.height - sprite_h),
        )

        if self.state.stage_id in {EGG_STAGE, BOILED_EGG_STAGE}:
            self.pet_position.update(bounds.centerx, bounds.centery)
            self.pet_pause_timer = 0.0
            self.pet_facing = 1
            self.pet_look_timer = 0.0
            return

        if self.state.stage_id in {MARU_STAGE, KUCHI_STAGE}:
            ground_y = bounds.bottom
            if self.pet_pause_timer > 0:
                self.pet_pause_timer = max(0.0, self.pet_pause_timer - dt)
                if self.pet_look_timer > 0:
                    self.pet_look_timer = max(0.0, self.pet_look_timer - dt)
                elif random.random() < dt * 1.8:
                    self.pet_look_timer = random.uniform(0.18, 0.5)
                    self.pet_look_direction = random.choice((-1, 1))
            else:
                speed = 34.0 if self.state.stage_id == MARU_STAGE else 48.0
                self.pet_position.x += self.pet_walk_direction * speed * dt
                if random.random() < dt * 0.45:
                    self.pet_pause_timer = random.uniform(0.3, 1.0)
                    self.pet_look_timer = random.uniform(0.15, min(0.45, self.pet_pause_timer))
                    self.pet_look_direction = random.choice((-1, 1))
                if self.pet_position.x <= bounds.left:
                    self.pet_position.x = bounds.left
                    self.pet_walk_direction = 1
                    self.pet_pause_timer = random.uniform(0.4, 0.9)
                    self.pet_look_timer = random.uniform(0.2, 0.45)
                    self.pet_look_direction = 1
                elif self.pet_position.x >= bounds.right:
                    self.pet_position.x = bounds.right
                    self.pet_walk_direction = -1
                    self.pet_pause_timer = random.uniform(0.4, 0.9)
                    self.pet_look_timer = random.uniform(0.2, 0.45)
                    self.pet_look_direction = -1
            self.pet_position.y = ground_y - abs(math.sin(self.anim_timer * 5.2)) * 4
            self.pet_facing = self.pet_look_direction if self.pet_pause_timer > 0 and self.pet_look_timer > 0 else self.pet_walk_direction
            return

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
        self.pet_facing = 1 if self.pet_velocity.x >= 0 else -1
        self.pet_look_timer = 0.0

    def handle_mouse_down(self, pos):
        for b in self.hardware_buttons:
            if b.rect.collidepoint(pos):
                self.handle_hardware_action(b.action)
                return
        if self.execute_button and self.execute_button.rect.collidepoint(pos):
            self.handle_hardware_action(self.execute_button.action)
            return
        for b in self.tab_buttons:
            if b.rect.collidepoint(pos):
                self.select_page(b.action)
                self.focus_actions()
                return
        if self.current_page == "meal":
            for key, rect in self.food_rects.items():
                if rect.collidepoint(pos):
                    self.selected_food = key
                    self.refresh_buttons()
                    return
        for b in self.action_buttons:
            if b.rect.collidepoint(pos):
                self.focus_area = "actions"
                self.perform_action(b.action)
                return

    def draw_page_content(self):
        title = PAGE_INFO.get(self.current_page, PAGE_INFO["home"])[1]
        panel_background = {
            "home": "inbackground",
            "meal": "meal_background",
            "toilet": "toilet_background",
            "sleep": "sleep_background",
            "doctor": "doctor_background",
            "battle": "battle_background",
        }.get(self.current_page)
        content_rect = self.renderer.draw_main_panel(self.main_rect, title, panel_background)

        if self.current_page == "battle":
            self.renderer.draw_battle_scene(self.state, content_rect, self.anim_timer, self.battle_fx_timer)
        elif self.current_page == "toilet":
            self.renderer.draw_care_prop("toilet", self.scene_rect.inflate(-42, -18))
        elif self.current_page == "sleep":
            self.renderer.draw_care_prop("bed", self.scene_rect.inflate(-36, -18))
            blanket = self.assets.get_scaled_image("blanket", (82, 48))
            if blanket:
                self.screen.blit(blanket, (self.scene_rect.x + 16, self.scene_rect.bottom - 46))
        elif self.current_page == "doctor":
            self.renderer.draw_center_note("診察中", self.scene_rect)
        elif self.current_page == "shop":
            self.renderer.draw_shop(self.state, pygame.Rect(382, 420, 430, 94))
        elif self.current_page == "meal":
            self.food_rects = self.renderer.draw_food_menu(
                self.get_food_keys(), 338, 398, self.state, self.selected_food
            )
        else:
            if self.state.stage_id == EGG_STAGE:
                self.renderer.draw_care_prop("blanket", self.scene_rect.inflate(-42, -24))
                heater = self.assets.get_scaled_image("heater", (58, 84))
                if heater:
                    self.screen.blit(heater, (self.scene_rect.right - 66, self.scene_rect.y + 2))
            elif self.state.completed:
                self.renderer.draw_center_note("育成完了", self.scene_rect)
            elif self.current_page != "home":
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
                        self.handle_hardware_action("nav_right")
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.handle_hardware_action("activate")
                    elif event.key in (pygame.K_RIGHT, pygame.K_ESCAPE, pygame.K_BACKSPACE):
                        self.handle_hardware_action("cancel")

            self.update(dt)
            self.state.update_condition_flags()

            self.renderer.draw_background()
            self.renderer.draw_device_shell(self.device_rect)
            self.renderer.draw_lcd_frame(self.lcd_rect)
            title = PAGE_INFO.get(self.current_page, PAGE_INFO["home"])[1]
            self.renderer.draw_top_status_strip(self.state, self.lcd_rect, title)
            self.renderer.draw_bottom_menu_strip(self.lcd_rect)
            self.draw_page_content()
            active_pet_area = self.get_active_pet_area()
            pet_position = self.pet_position
            if self.current_page == "battle" and self.battle_fx_timer > 0:
                shake = math.sin(self.anim_timer * 80) * 8 * min(1.0, self.battle_fx_timer / 0.45)
                pet_position = pygame.Vector2(self.pet_position.x + shake, self.pet_position.y)
            self.renderer.draw_pet(self.state, active_pet_area, self.anim_timer, pet_position, self.pet_facing)
            if self.feed_fx:
                self.renderer.draw_food_delivery(self.feed_fx, self.anim_timer)
            self.renderer.draw_message_box(self.state.messages, self.msg_rect)

            focus_item = self.current_focus_item()
            focus_rect = focus_item[2] if focus_item else None
            for b in self.action_buttons:
                self.renderer.draw_button(b, m_pos, focused=(focus_rect == b.rect))
            for b in self.tab_buttons:
                self.renderer.draw_button(b, m_pos, focused=(focus_rect == b.rect))
            if self.execute_button:
                self.renderer.draw_button(self.execute_button, m_pos)
            if focus_item and focus_item[0] == "food":
                self.renderer.draw_focus_ring(focus_item[2])
            for b in self.hardware_buttons:
                self.renderer.draw_hardware_button(b, m_pos)

            if self.flash_timer > 0:
                self.renderer.draw_flash(int(230 * (self.flash_timer / 0.65)))

            self.present()


def main():
    smoke_test = "--smoke-test" in sys.argv or os.environ.get("TAMAGOTCHI_SMOKE_TEST") == "1"
    if smoke_test:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    game = TamagotchiGame(SAVE_FILE)
    if "--new" in sys.argv:
        game.new_game()
    if smoke_test:
        game.run_smoke_test()
        pygame.quit()
        raise SystemExit(0)
    game.run()

    
    


if __name__ == "__main__":
    main()
