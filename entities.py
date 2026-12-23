import random   
from settings import *

class Bird:
    def __init__(self, x, y):
        self.y = y
        self.x = x
        self.radius = BIRD_RADIUS
        self.velocity = 0

    def jump(self):
        self.velocity = JUMP_VELOCITY

    def update(self):
        self.velocity = min(self.velocity+GRAVITY, MAX_FALL_SPEED)
        self.y+=self.velocity


class Pipe:
    def __init__(self, x, height=None):
        self.x = x
        self.height = height if height is not None else random.randint(MIN_HEIGHT, MAX_HEIGHT)
        self.top = self.height - PIPE_GAP // 2
        self.bottom = self.height + PIPE_GAP // 2
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED