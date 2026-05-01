import pygame
import pathlib
import sys
from constants import ASSET_FILES, ROOT_DIR
from utils import load_font

class AssetManager:
    def __init__(self):
        self.images = {}
        self.fonts = {}
        self._load_all()

    def _load_all(self):
        # 画像の読み込み
        for key, filename in ASSET_FILES.items():
            self.images[key] = self.load_image(filename)

        # フォントの読み込み
        self.fonts['title'] = load_font(30)
        self.fonts['heading'] = load_font(36)
        self.fonts['big'] = load_font(54)
        self.fonts['body'] = load_font(26)
        self.fonts['small'] = load_font(19)
        self.fonts['tiny'] = load_font(15)

    def load_image(self, filename):
        bundled_root = pathlib.Path(getattr(sys, "_MEIPASS", ROOT_DIR))
        candidates = [
            bundled_root / "assets" / filename,
            ROOT_DIR / "assets" / filename,
            ROOT_DIR / filename,
        ]
        path = next((candidate for candidate in candidates if candidate.exists()), None)
        if path is None:
            return None
        try:
            image = pygame.image.load(str(path))
            try:
                return image.convert_alpha()
            except pygame.error:
                return image.convert()
        except pygame.error:
            return None

    def get_image(self, key):
        return self.images.get(key)

    def get_font(self, name):
        return self.fonts.get(name)

    def get_scaled_image(self, key, size):
        img = self.get_image(key)
        if img:
            # 高速化のため本来はキャッシュすべきですが、ここではシンプルに変換します
            return pygame.transform.smoothscale(img, size)
        return None
