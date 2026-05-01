import json
import pathlib
import random
from constants import *
from utils import clamp

class TamagotchiState:
    def __init__(self, save_path: pathlib.Path):
        self.save_path = save_path
        self.reset_state(initial=True)

    def reset_state(self, initial=False):
        """ステータスの初期化"""
        self.age = 0.0
        self.stage_turns = 0.0
        self.stage_id = EGG_STAGE
        self.alive = True
        self.completed = False
        self.energy = 80.0
        self.hp = 100.0
        self.health = 100.0
        self.satiety = 85.0
        self.warmth = 0
        self.egg_warm_turns = 0
        self.heater_use_count = 0
        self.muscle = 0.0
        self.body_fat = 8.0
        # スライムの増加攻撃力を設定
        self.slime_attack = random.randint(5,15)
        self.slime_pollution = 0.0
        self.toilet_need = 0.0
        self.stress = 0.0
        self.gold = 20
        self.inventory = {
            "sasami": 1,
            "jiro": 0,
            "boiled_egg": 1,
            "slime_food": 0,
            "halo": 0,
        }
        self.ailments = {"cold": False, "food_poisoning": False, "insomnia": False}
        self.messages = []
        if initial:
            self.add_message("たまごをあたためて育てよう。", WARMTH_COLOR)

    def add_message(self, text, color=SUBTEXT):
        """ログメッセージの追加"""
        self.messages.append({"text": str(text), "color": list(color)})
        self.messages = self.messages[-80:]

    def current_stage_name(self):
        return STAGES.get(self.stage_id, STAGES[EGG_STAGE])["name"]

    def is_final_stage(self):
        return self.stage_id in FINAL_STAGES

    def hunger_value(self):
        """空腹度（0-100）の計算"""
        return clamp(100.0 - self.satiety, 0.0, 100.0)

    def active_ailments(self):
        return [key for key, active in self.ailments.items() if active]

    def get_time_phase(self) -> str:
        """現在のターン数から朝・昼・夕・夜のフェーズを返す"""
        phase_idx = (int(self.age) // 4) % 4
        phases = ["morning", "afternoon", "evening", "night"]
        return phases[phase_idx]
    #朝昼夜の表示GUIはまだないけど、将来的に時間帯によるイベントや見た目の変化を入れるときに使う予定
    

    def advance_turn_counter(self):
        self.age += 1
        self.stage_turns += 1

    def change_stage(self, stage_id: str):
        self.stage_id = stage_id
        self.stage_turns = 0.0

    def warm_with_blanket(self):
        """たまごを毛布で保温する"""
        if not self.alive or self.completed:
            return
        if self.stage_id != EGG_STAGE:
            self.add_message("毛布で温め中...", WARMTH_COLOR)
            self.sleep()
            return

        self.advance_turn_counter()
        self.egg_warm_turns += 1
        
        # clampを外して、現在の値に加算（毛布は+20）
        self.warmth += 20.0

        # 判定ロジック
        if self.warmth > 100.0:
            # 100を超えたら温めすぎでゆでたまご
            self.change_stage(BOILED_EGG_STAGE)
            self.alive = False
            self.completed = True
            self.warmth = 100.0
            self.add_message("あ！！ 温めすぎてゆでたまごになってしまった...", ALERT_COLOR)
            
        elif self.warmth == 100.0:
            # ちょうど100なら孵化判定
            if self.egg_warm_turns <= 5:
                self.hatch()
            else:
                self.alive = False
                self.completed = True
                self.add_message("時間は経っても、温まりきらなかった...", ALERT_COLOR)
                
        else:
            # まだ100未満の場合
            if self.egg_warm_turns >= 5:
                # 5ターン経っても温まらなかった
                self.alive = False
                self.completed = True
                self.add_message("温まりきらなかった...", ALERT_COLOR)
            else:
                self.add_message(f"たまごを温め中...", WARMTH_COLOR)
                
    def use_heater(self):
        """ヒーターを使う。たまごには強すぎる。"""
        if not self.alive or self.completed:
            return
        if self.stage_id == EGG_STAGE:
            self.advance_turn_counter()
            self.egg_warm_turns += 1
            self.heater_use_count += 1
            
            self.warmth += 99
            
            #保温ちが100を超えたらゆでたまごに
            if self.warmth > 100.0:
                self.change_stage(BOILED_EGG_STAGE)
                self.alive = False
                self.completed = True
                self.warmth = 100.0
                self.add_message("あ！！  ゆでたまごになってしまった...", ALERT_COLOR)
                return
            elif self.warmth == 100.0:
                if self.egg_warm_turns <= 5:
                    self.hatch()
            else:
                self.add_message("ヒーターを点火！たまごが一気に熱くなった", WARMTH_COLOR)
            return

        self.warmth = clamp(self.warmth + 18, 0.0, 100.0)
        if self.ailments.get("cold"):
            self.ailments["cold"] = False
            self.health = clamp(self.health + 8, 0.0, 100.0)
            self.add_message("ヒーターで体が温まり、風邪が少しよくなった。", HEALTH_COLOR)
        else:
            self.add_message("ヒーターで部屋が暖かくなった。", WARMTH_COLOR)
        self.advance_growth_turn("ヒーター")

    def hatch(self):
        self.change_stage(MARU_STAGE)
        #self.warmth = 82.0
        self.satiety = 100.0
        self.energy = 100.0
        self.hp = 100.0
        self.toilet_need = 0.0
        self.add_message("たまごが孵って「まるっち」になった！", HEALTH_COLOR)

    def feed(self, food_key: str):
        """ごはんを食べる処理"""
        if not self.alive or self.completed:
            return
        if self.stage_id == EGG_STAGE:
            self.add_message("たまごはまだ食べられない。まず保温しよう。", SUBTEXT)
            return

        food = FOOD_LIBRARY.get(food_key)
        if not food:
            return
        if self.stage_id == MARU_STAGE and food_key != "bottle":
            self.add_message("まるっちは哺乳瓶だけ飲める。", SUBTEXT)
            return
        if self.stage_id == KUCHI_STAGE and food_key == "bottle":
            self.add_message("クチたまっちはもう哺乳瓶を卒業した。", SUBTEXT)
            return

        if food.get("counted"):
            count = self.inventory.get(food_key, 0)
            if count <= 0:
                self.add_message(f"{food['name']}を持っていない。買物か戦闘で手に入れよう。", ALERT_COLOR)
                return
            self.inventory[food_key] = count - 1

        self.satiety = clamp(self.satiety + food["satiety"], 0.0, 100.0)
        self.health = clamp(self.health + food["health"], 0.0, 100.0)
        self.hp = clamp(self.hp + food.get("hp", 0), 0.0, 100.0)
        self.energy = clamp(self.energy + food.get("energy", 0), 0.0, 100.0)
        self.muscle = clamp(self.muscle + food["muscle"], 0.0, 100.0)
        self.body_fat = clamp(self.body_fat + food["body_fat"], 0.0, 100.0)
        self.slime_pollution = clamp(self.slime_pollution + food["slime"], 0.0, 100.0)
        self.toilet_need = clamp(self.toilet_need + food["toilet"], 0.0, 100.0)
        if food_key == "slime_food":
            self.ailments["food_poisoning"] = True
        self.add_message(food["message"], HEALTH_COLOR if food["health"] >= 0 else ALERT_COLOR)
        self.advance_growth_turn("食事")

    def clean_toilet(self):
        if not self.alive or self.completed:
            return
        if self.stage_id == EGG_STAGE:
            self.add_message("たまごのまわりを軽く掃除した。", TOILET_COLOR)
            self.toilet_need = 0.0
            return
        before = self.toilet_need
        self.toilet_need = 0.0
        self.health = clamp(self.health + 5, 0.0, 100.0)
        self.stress = clamp(self.stress - 8, 0.0, 100.0)
        if before > 50:
            self.add_message("掃除でトイレがすっきりした。", TOILET_COLOR)
        else:
            self.add_message("きれいなトイレを保った。", TOILET_COLOR)
        self.advance_growth_turn("トイレ掃除", toilet_bonus=False)

    def sleep(self):
        if not self.alive or self.completed:
            return
        if self.stage_id == EGG_STAGE:
            self.warm_with_blanket()
            return
        self.advance_turn_counter()
        self.energy = clamp(self.energy + 42, 0.0, 100.0)
        self.hp = clamp(self.hp + 28, 0.0, 100.0)
        self.satiety = clamp(self.satiety - 8, 0.0, 100.0)
        self.toilet_need = clamp(self.toilet_need + 5, 0.0, 100.0)
        self.stress = clamp(self.stress - 18, 0.0, 100.0)
        self.ailments["insomnia"] = False
        self.add_message("眠って、HPと元気を取り戻した。", TURN_COLOR)
        self.after_turn_checks()

    def visit_doctor(self):
        if not self.alive or self.completed:
            return
        if self.stage_id == EGG_STAGE:
            self.add_message("たまごは病気には、なりません", SUBTEXT)
            return
        cured = []
        for key in ("cold", "food_poisoning"):
            if self.ailments.get(key):
                self.ailments[key] = False
                cured.append(AILMENT_LABELS[key])
        self.health = clamp(self.health + (28 if cured else 8), 0.0, 100.0)
        self.hp = clamp(self.hp + (16 if cured else 8), 0.0, 100.0)
        self.stress = clamp(self.stress + 5, 0.0, 100.0)
        if cured:
            self.add_message("通院して" + "・".join(cured) + "が治った。", HEALTH_COLOR)
        else:
            self.add_message("健康診断を受けた。大きな病気はなかった。", HEALTH_COLOR)
        self.advance_growth_turn("通院")

    def battle_body_slam(self):
        if not self.alive or self.completed:
            return
        if self.stage_id != KUCHI_STAGE:
            self.add_message("戦闘はクチたまっちになってから。", SUBTEXT)
            return

        # 1. 攻撃力と報酬の事前計算（状態はまだ変えない）
        attack = 20 + self.muscle * 0.9 + random.randint(0, 24)
        win = attack >= 58

        # 2. ターンを進行させる（ここで age+1 と 基本的な腹減り・疲れが1ターン分発生）
        # メッセージの順序を正すため、結果表示の前に実行
        self.advance_growth_turn("戦闘")

        # 3. 「戦闘固有」の追加ダメージとコストを適用
        # advance_growth_turnで減った分に、さらに戦闘の激しさを上乗せする形
        self.energy = clamp(self.energy - 15, 0.0, 100.0) 
        self.hp = clamp(self.hp - (5 if win else 15), 0.0, 100.0)
        self.stress = clamp(self.stress + 10, 0.0, 100.0)
        self.slime_pollution = clamp(self.slime_pollution + (8 if win else 18), 0.0, 100.0)

        # 4. 戦闘結果の確定とログ出力（これがリストの一番下に来る）
        if win:
            reward = random.randint(18, 34)
            self.gold += reward
            self.inventory["slime_food"] = self.inventory.get("slime_food", 0) + 1
            loot = " スライムの破片を手に入れた。"
            if random.random() < 0.12:
                self.inventory["halo"] = self.inventory.get("halo", 0) + 1
                loot += " 天使の輪も見つけた。"
            self.add_message(f"【戦闘】スライムに勝利！{reward}G獲得。{loot}", GOLD_COLOR)
        else:
            self.add_message("【戦闘】スライムに勝てなかった、汚染度が上昇した。", ALERT_COLOR)
        
        # 次の戦闘のために敵の攻撃力をリロール
        self.slime_attack= random.randint(5, 15)    
        
    def buy_item(self, item_key: str):
        if not self.alive or self.completed:
            return
        if self.stage_id != KUCHI_STAGE:
            self.add_message("買物はクチたまっちになってから。", SUBTEXT)
            return
        price = SHOP_PRICES.get(item_key)
        if price is None:
            return
        if self.gold < price:
            self.add_message("ゴールドが足りない。戦闘で稼ごう。", ALERT_COLOR)
            return
        self.gold -= price
        self.inventory[item_key] = self.inventory.get(item_key, 0) + 1
        name = "天使の輪" if item_key == "halo" else FOOD_LIBRARY[item_key]["name"]
        self.add_message(f"{name}を買った。", GOLD_COLOR)

    def use_halo(self):
        if not self.alive or self.completed:
            return
        if self.inventory.get("halo", 0) <= 0:
            self.add_message("天使の輪を持っていない。", ALERT_COLOR)
            return
        self.inventory["halo"] -= 1
        self.slime_pollution = clamp(self.slime_pollution - 36, 0.0, 100.0)
        self.health = clamp(self.health + 12, 0.0, 100.0)
        self.stress = clamp(self.stress - 10, 0.0, 100.0)
        self.ailments["food_poisoning"] = False
        self.add_message("天使の輪でスライム汚染が浄化された。", HEALTH_COLOR)

    def advance_growth_turn(self, reason="転がる", toilet_bonus=True):
        """1ターン経過（成長と腹減り）"""
        if not self.alive or self.completed:
            return
        if self.stage_id == EGG_STAGE:
            self.add_message("たまごがころん、と揺れた。", TURN_COLOR)
            self.advance_turn_counter()
            return

        self.advance_turn_counter()
        changes = ROLL_STAT_CHANGES if reason == "転がる" else CARE_TURN_STAT_CHANGES
        self.satiety = clamp(self.satiety + changes.get("satiety", 0), 0.0, 100.0)
        self.energy = clamp(self.energy + changes.get("energy", 0), 0.0, 100.0)
        toilet_gain = changes.get("toilet_need", 0) if toilet_bonus else 0
        self.toilet_need = clamp(self.toilet_need + toilet_gain, 0.0, 100.0)
        self.stress = clamp(self.stress + changes.get("stress", 0), 0.0, 100.0)
        if reason == "転がる":
            self.add_message(f"{int(self.age)}ターン目：ころころ転がって時間が進んだ。", TEXT)
        self.after_turn_checks()

    def after_turn_checks(self):
        """ターン後の病気・進化判定"""
        if self.stage_id in (EGG_STAGE, BOILED_EGG_STAGE):
            self.update_condition_flags()
            return

        hunger = self.hunger_value()
        if hunger >= 78:
            self.health = clamp(self.health - 7, 0.0, 100.0)
            if not self.ailments["cold"]:
                self.ailments["cold"] = True
                self.add_message("空腹が続いて風邪をひいた。", ALERT_COLOR)
        if self.energy <= 18:
            self.health = clamp(self.health - 5, 0.0, 100.0)
            self.add_message("寝不足だ...", ALERT_COLOR)
            if not self.ailments["insomnia"]:
                self.ailments["insomnia"] = True
        if self.toilet_need >= 88:
            self.health = clamp(self.health - 6, 0.0, 100.0)
            self.stress = clamp(self.stress + 8, 0.0, 100.0)
            self.add_message("次はもう少し、早くトイレに行こう。", ALERT_COLOR)
        
        if self.ailments["cold"]:
            self.health = clamp(self.health - 2, 0.0, 100.0)
        if self.ailments["food_poisoning"]:
            self.health = clamp(self.health - 3, 0.0, 100.0)
        if self.ailments["insomnia"]:
            self.stress = clamp(self.stress + 4, 0.0, 100.0)

        self.check_evolution()
        self.update_condition_flags()

    def update_condition_flags(self):
        """健康状態のチェック"""
        if self.alive and self.hp <= 0:
            self.alive = False
            self.completed = True
            self.add_message("戦闘でHPが尽きてしまった...", ALERT_COLOR)
        elif self.alive and self.health <= 0:
            self.alive = False
            self.completed = True
            self.add_message("健康状態が限界になってしまった...", ALERT_COLOR)

    def check_evolution(self):
        """ターン数とステータスに応じた進化判定"""
        if self.completed:
            return
        if self.stage_id == MARU_STAGE and self.stage_turns >= MARU_TURN_LIMIT:
            self.change_stage(KUCHI_STAGE)
            self.add_message("「クチたまっち」に進化した！", HEALTH_COLOR)
        elif self.stage_id == KUCHI_STAGE and self.stage_turns >= FINAL_TURN_LIMIT:
            self.change_stage(self.determine_final_stage())
            self.completed = True
            self.add_message(f"成長完了！「{STAGES[self.stage_id]['name']}」になったよ！", HEALTH_COLOR)

    def determine_final_stage(self) -> str:
        """ステータスに基づいた最終形態の決定"""
        if self.slime_pollution >= 80:
            return "slimecchi"
        if self.muscle >= 70 and self.body_fat <= 30:
            return "pegasustchi"
        if self.health >= 74 and self.stress <= 36 and self.slime_pollution <= 32:
            return "mimitchi"
        return "kuchipatchi"

    def to_dict(self):
        return {
            "age": self.age,
            "stage_turns": self.stage_turns,
            "stage_id": self.stage_id,
            "alive": self.alive,
            "completed": self.completed,
            "energy": self.energy,
            "hp": self.hp,
            "health": self.health,
            "satiety": self.satiety,
            "warmth": self.warmth,
            "egg_warm_turns": self.egg_warm_turns,
            "muscle": self.muscle,
            "body_fat": self.body_fat,
            "slime_pollution": self.slime_pollution,
            "toilet_need": self.toilet_need,
            "stress": self.stress,
            "gold": self.gold,
            "inventory": self.inventory,
            "ailments": self.ailments,
            "messages": self.messages,
        }

    def save_game(self):
        """現在の状態をJSONに保存"""
        try:
            with self.save_path.open("w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Save failed: {e}")

    def load_game(self):
        """JSONから状態を読み込み"""
        if not self.save_path.exists():
            return
        try:
            with self.save_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            defaults = self.to_dict()
            for key, default in defaults.items():
                if key == "inventory":
                    merged = default.copy()
                    merged.update(data.get(key, {}))
                    self.inventory = merged
                elif key == "ailments":
                    merged = default.copy()
                    merged.update(data.get(key, {}))
                    self.ailments = merged
                else:
                    setattr(self, key, data.get(key, default))
            if "stage_turns" not in data:
                self.stage_turns = self.infer_legacy_stage_turns()
        except Exception as e:
            print(f"Load failed: {e}")

    def infer_legacy_stage_turns(self):
        if self.stage_id == EGG_STAGE:
            return float(self.egg_warm_turns)
        if self.stage_id == MARU_STAGE:
            return min(max(float(self.age) - EGG_HATCH_TURNS, 0.0), MARU_TURN_LIMIT - 1)
        if self.stage_id == KUCHI_STAGE:
            return 0.0
        return 0.0
