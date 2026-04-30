import pygame
import sys

# --- 設定 ---
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 500
FPS = 30

# 色
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
RED = (255, 100, 100)

class TamagotchiGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("たまごっち風育成ゲーム")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("msgothic", 24)
        
        # ゲーム状態: 'EGG', 'MARUTCHI', 'KUCHITAMATCHI', 'ENDING'
        self.phase = 'EGG'
        self.turn = 0
        
        # ステータス初期化
        self.warmth = 0      # たまごの保温度
        self.hunger = 0      # 空腹度
        self.bladder = 0     # 尿意
        self.muscle = 0      # 筋肉量
        self.fat = 0         # 体脂肪
        self.slime_pollution = 0 # スライム汚染度
        self.is_sick = False
        self.is_sleepy = False
        self.message = "毛布で温めてね！"

    def draw_text(self, text, x, y, color=BLACK):
        img = self.font.render(text, True, color)
        self.screen.blit(img, (x, y))

    def update(self):
        # 共通のターン経過処理（まるっち以降）
        if self.phase != 'EGG' and self.phase != 'ENDING':
            self.turn += 1
            if self.turn % 30 == 0: # 一定時間で腹減り・尿意増
                self.hunger += 1
                self.bladder += 1
            
            # 病気判定
            if self.hunger > 10 or self.is_sleepy:
                self.is_sick = True

    def draw(self):
        self.screen.fill(WHITE)
        
        # ステータス表示
        self.draw_text(f"Phase: {self.phase}  Turn: {self.turn}", 10, 10)
        if self.phase == 'EGG':
            self.draw_text(f"保温度: {self.warmth}", 10, 40)
            pygame.draw.ellipse(self.screen, GRAY, (150, 200, 100, 130))
        elif self.phase == 'MARUTCHI':
            self.draw_text(f"空腹: {self.hunger}  尿意: {self.bladder}", 10, 40)
            pygame.draw.circle(self.screen, BLACK, (200, 250), 40, 2)
            if self.is_sick: self.draw_text("ズーン...", 250, 230, RED)
        elif self.phase == 'KUCHITAMATCHI':
            stats = f"筋肉:{self.muscle} 脂肪:{self.fat} 汚染:{self.slime_pollution}"
            self.draw_text(stats, 10, 40)
            pygame.draw.rect(self.screen, BLACK, (160, 220, 80, 80), 2) # 仮の姿

        self.draw_text(self.message, 10, 430)
        
        # ボタンUI（簡易版）
        self.draw_button("ACTION", 150, 350)
        
        pygame.display.flip()

    def draw_button(self, text, x, y):
        pygame.draw.rect(self.screen, GRAY, (x, y, 100, 40))
        self.draw_text(text, x + 10, y + 10)

    def handle_action(self):
        if self.phase == 'EGG':
            self.warmth += 20
            self.message = "毛布で温めた！"
            if self.warmth >= 100:
                self.phase = 'MARUTCHI'
                self.message = "孵化した！まるっちになった。"
        
        elif self.phase == 'MARUTCHI':
            if self.bladder > 5:
                self.bladder = 0
                self.message = "トイレ掃除完了！"
            else:
                self.hunger = 0
                self.is_sick = False
                self.message = "哺乳瓶でミルクをあげた！"
            
            if self.turn > 100: # 一定ターンで進化
                self.phase = 'KUCHITAMATCHI'
                self.message = "クチたまっちに進化した！"

        elif self.phase == 'KUCHITAMATCHI':
            # ここに食事や戦闘の分岐を追加
            self.muscle += 5
            self.message = "ささみを食べた！筋肉UP！"
            
            if self.turn > 300:
                self.determine_evolution()

    def determine_evolution(self):
        if self.slime_pollution > 50: self.message = "結果：スライみ～っち！"
        elif self.muscle > 50: self.message = "結果：みみっち！"
        else: self.message = "結果：くちぱっち！"
        self.phase = 'ENDING'

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_action()

            self.update()
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = TamagotchiGame()
    game.run()