import pathlib
import sys
import pygame

def clamp(value, low, high):
    return max(low, min(high, value))

def blend_color(start, end, ratio):
    ratio = clamp(ratio, 0.0, 1.0)
    return tuple(int(a + (b - a) * ratio) for a, b in zip(start, end))

def font_has_japanese(font):
    sample = "たまごっち漢字戦闘哺乳瓶保温病気ー孵"
    try:
        if not all(metric is not None for metric in font.metrics(sample)):
            return False
        return rendered_glyphs_are_distinct(font, "戦瓶気ー孵")
    except pygame.error:
        return False


def rendered_glyphs_are_distinct(font, sample):
    fingerprints = set()
    for char in sample:
        glyph = font.render(char, True, (0, 0, 0))
        fingerprint = (glyph.get_size(), pygame.image.tostring(glyph, "RGBA"))
        if fingerprint in fingerprints:
            return False
        fingerprints.add(fingerprint)
    return True


def load_font(size, bold=False):
    for path in font_file_candidates():
        if not path.exists():
            continue
        try:
            font = pygame.font.Font(str(path), size)
            if font_has_japanese(font):
                font.set_bold(bold)
                return font
        except pygame.error:
            continue

    for name in font_name_candidates():
        matched = pygame.font.match_font(name)
        if not matched:
            continue
        try:
            font = pygame.font.Font(matched, size)
            if font_has_japanese(font):
                font.set_bold(bold)
                return font
        except pygame.error:
            continue

    fallback = pygame.font.SysFont("applegothic" if sys.platform == "darwin" else None, size, bold=bold)
    if font_has_japanese(fallback):
        return fallback
    return pygame.font.Font(None, size)


def font_file_candidates():
    if sys.platform == "darwin":
        return [
            pathlib.Path("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"),
            pathlib.Path("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"),
            pathlib.Path("/Library/Fonts/ヒラギノ角ゴ ProN W3.otf"),
            pathlib.Path("/Library/Fonts/ヒラギノ角ゴ ProN W6.otf"),
            pathlib.Path("/System/Library/Fonts/Hiragino Sans GB.ttc"),
            pathlib.Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"),
            pathlib.Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
        ]
    return [
        pathlib.Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        pathlib.Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
        pathlib.Path("/usr/share/fonts/truetype/fonts-japanese-gothic.ttf"),
        pathlib.Path("C:/Windows/Fonts/meiryo.ttc"),
        pathlib.Path("C:/Windows/Fonts/YuGothM.ttc"),
    ]


def font_name_candidates():
    return [
        "applegothic",
        "applesdgothicneo",
        "hiraginosansgb",
        "hiragino sans",
        "hiragino maru gothic pron",
        "yu gothic ui",
        "yu gothic",
        "meiryo",
        "noto sans cjk jp",
        "noto sans cjk",
        "arial unicode ms",
        "ms gothic",
    ]
