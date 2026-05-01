from dataclasses import dataclass
import pygame

@dataclass
class Button:
    rect: pygame.Rect
    label: str
    action: str
    color: tuple[int, int, int]
    hotkey: str = ""