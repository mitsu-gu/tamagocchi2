import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent
SAVE_FILE = ROOT_DIR / "tamagotchi_save.json"

WIDTH = 1200
HEIGHT = 960
FPS = 60
AUTO_SAVE_INTERVAL = 8.0
MAX_STAT = 100.0

# Colors
BG_TOP = (255, 238, 95)
BG_BOTTOM = (255, 238, 95)
DEVICE_BODY = (255, 238, 95)
DEVICE_BODY_LIGHT = (255, 247, 132)
DEVICE_BODY_EDGE = (93, 49, 39)
DEVICE_TRIM = (255, 112, 28)
LCD_FRAME = (93, 49, 39)
LCD_BG = (255, 190, 210)
LCD_GRID = (218, 75, 93)
HARDWARE_BUTTON = (91, 49, 45)
HARDWARE_BUTTON_EDGE = (238, 110, 39)
PANEL = (255, 247, 236)
SHADOW = (99, 65, 57)
BAR_BG = (224, 229, 234)
TEXT = (45, 59, 73)
SUBTEXT = (106, 120, 134)
TAB_ACTIVE = (181, 239, 94)
TAB_INACTIVE = (255, 247, 236)
ALERT_COLOR = (202, 87, 87)
WARMTH_COLOR = (242, 171, 86)
HUNGER_COLOR = (239, 149, 93)
TOILET_COLOR = (125, 179, 244)
TURN_COLOR = (120, 132, 208)
HP_COLOR = (211, 92, 101)
HEALTH_COLOR = (104, 190, 129)
MUSCLE_COLOR = (111, 196, 143)
FAT_COLOR = (235, 206, 106)
SLIME_COLOR = (145, 195, 117)
STRESS_COLOR = (192, 112, 191)
GOLD_COLOR = (228, 182, 58)
SICK_COLOR = (150, 118, 194)
BATTLE_BG = (20, 36, 84)
RPG_WINDOW_OUTER = (246, 248, 255)
RPG_WINDOW_MID = (101, 132, 232)
RPG_WINDOW_INNER = (10, 24, 88)
ITEM_CARD = (255, 250, 244)
ITEM_BORDER = (224, 211, 197)
DROP_ZONE = (255, 223, 152)
BATTLE_FIELD_TOP = (22, 48, 124)
BATTLE_FIELD_BOTTOM = (8, 14, 38)

EGG_STAGE = "egg"
BOILED_EGG_STAGE = "boiled_egg"
MARU_STAGE = "marutchi"
KUCHI_STAGE = "kuchitamatchi"
FINAL_STAGES = {"kuchipatchi", "mimitchi", "slimecchi", "pegasustchi"}

EGG_HATCH_WARMTH = 95.0
EGG_HATCH_TURNS = 3
MARU_TURN_LIMIT = 7
FINAL_TURN_LIMIT = 10

ROLL_STAT_CHANGES = {
    "satiety": -13,
    "energy": -8,
    "toilet_need": 0,
    "stress": -10,
}

CARE_TURN_STAT_CHANGES = {
    "satiety": -13,
    "energy": -8,
    "toilet_need": 18,
    "stress": 4,
}

STAGES = {
    "egg": {"name": "たまご", "image": "egg"},
    "boiled_egg": {"name": "ゆでたまご", "image": "boiled_egg"},
    "marutchi": {"name": "まるっち", "image": "marutchi"},
    "kuchitamatchi": {"name": "クチたまっち", "image": "kuchitamatchi"},
    "kuchipatchi": {"name": "くちぱっち", "image": "kuchipatchi"},
    "mimitchi": {"name": "みみっち", "image": "mimitchi"},
    "slimecchi": {"name": "スライみ〜っち", "image": "slimecchi"},
    "pegasustchi": {"name": "ペガサスっち", "image": "pegasustchi"},
}

ASSET_FILES = {
    "inbackground": "inbackground.jpg",
    "meal_background": "restaurantroom.jpg",
    "sleep_background": "bedroom.jpg",
    "doctor_background": "hospitalroom.jpeg",
    "toilet_background": "トイレ背景.jpg",
    "battle_background": "戦闘背景.jpg",
    "egg": "egg.png",
    "boiled_egg": "yude_egg.png",
    "marutchi": "marutti.png",
    "kuchitamatchi": "kutitamacchi.png",
    "kuchipatchi": "kutippachi.png",
    "mimitchi": "mimicchi.png",
    "slimecchi": "suraimi-cchi.png",
    "pegasustchi": "pegasasucchi.png",
    "slime_enemy": "suraimu.png",
    "slime_food": "slime-brue-APNG.png",
    "coin": "other_coin01_01.png",
    "sasami": "sasami.png",
    "jiro": "zirou.jpeg",
    "halo": "tennsinoWa.png",
    "toilet": "toire.png",
    "blanket": "moufu.webp",
    "bottle": "honyuubinn.png",
    "heater": "hearter.png",
    "bed": "bed.png",
}

AILMENT_LABELS = {
    "cold": "風邪",
    "food_poisoning": "食中毒",
    "insomnia": "寝不足",
}

FOOD_LIBRARY = {
    "bottle": {
        "name": "哺乳瓶", "counted": False, "satiety": 32, "health": 4, "hp": 8,
        "energy": 18, "muscle": 1, "body_fat": 0, "slime": 0, "toilet": 5,
        "message": "哺乳瓶でごくごく飲んだ。",
    },
    "sasami": {
        "name": "ゆでたささみ", "counted": True, "satiety": 10, "health": 10, "hp": 10,
        "energy": 18, "muscle": 15, "body_fat": -8, "slime": 0, "toilet": 5,
        "message": "ゆでたささみで筋肉量アップ。",
    },
    "jiro": {
        "name": "ジロー", "counted": True, "satiety": 30, "health": -5, "hp": 20,
        "energy": 28, "muscle": 5, "body_fat": 15, "slime": 0, "toilet": 10,
        "message": "ジロー、とてつもない満腹感。",
    },
    "boiled_egg": {
        "name": "ゆでたまご", "counted": True, "satiety": 10, "health": 10, "hp": 10,
        "muscle": 13, "body_fat": -8, "slime": -5, "toilet": 5,
        "message": "高タンパク質。筋肉!! 筋肉!!",
    },
    "slime_food": {
        "name": "スライムのかけら", "counted": True, "satiety": 10, "health": -10, "hp": -10,
        "energy": -5, "muscle": 0, "body_fat": 0, "slime": 10, "toilet": 10,
        "message": "不味い....",
    },
}

SHOP_PRICES = {"sasami": 5, "jiro": 15, "boiled_egg": 5, "halo": 200}

FOOD_VISUALS = {
    "bottle": "bottle",
    "sasami": "sasami",
    "jiro": "jiro",
    "boiled_egg": "boiled_egg",
    "slime_food": "slime_food",
}

PAGE_INFO = {
    "home": ("ホーム", "ただいま"),
    "meal": ("食事", "ごはん"),
    "toilet": ("トイレ", "トイレ掃除"),
    "sleep": ("睡眠", "ベッド"),
    "doctor": ("通院", "病気を治す"),
    "battle": ("戦闘", "スライム戦"),
    "shop": ("買物", "ショップ"),
}
