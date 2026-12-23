from entities import Bird, Pipe
from settings import *
import math
import random

PIPE_COUNT = math.ceil(SCREEN_WIDTH / PIPE_DISTANCE) + 1

#izračunavanje visine sljedeće cijevi na temelju prethodne visine
def next_height(previous, rng):
    h = previous + rng.randint(-(NEXT_PIPE_HEIGHT_RANGE // 2), NEXT_PIPE_HEIGHT_RANGE // 2)
    return max(MIN_HEIGHT, min(h, MAX_HEIGHT))

#detekcija sudara kruga(ptice) i pravokutnika(cijevi)
def circle_rect_collision(cx, cy, r, rx, ry, rw, rh):
    closest_x = max(rx, min(cx, rx + rw))
    closest_y = max(ry, min(cy, ry + rh))
    dx = cx - closest_x
    dy = cy - closest_y
    return dx * dx + dy * dy < r * r

class Game:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)  # isti seed = iste cijevi, bez seeda su slučajne
        self.reset()

    def reset(self):
        self.bird = Bird(BIRD_X, START_Y)
        self.pipes = []
        h = START_Y
        for i in range(PIPE_COUNT):
            h = next_height(h, self.rng)
            self.pipes.append(Pipe(FIRST_PIPE_X + i * PIPE_DISTANCE, h))
        self.score = 0
        self.done = False
        self.frames = 0

    def step(self, jump=False):
        if self.done:
            return
        self.frames += 1
        if jump:
            self.bird.jump()
        self.bird.update()

        for pipe in self.pipes:
            pipe.update()

        #ako cijev izađe iz ekrana, ukloni je i dodaj novu na kraj
        for pipe in self.pipes[:]:
            if pipe.x + PIPE_WIDTH < 0:
                self.pipes.remove(pipe)
                new_height = next_height(self.pipes[-1].height, self.rng)
                self.pipes.append(Pipe(self.pipes[-1].x + PIPE_DISTANCE, new_height))

        for pipe in self.pipes:
            #detekcija sudara ptice i cijevi
            top_hit = circle_rect_collision(self.bird.x, self.bird.y, self.bird.radius, pipe.x, 0, PIPE_WIDTH, pipe.top)
            bottom_hit = circle_rect_collision(self.bird.x, self.bird.y, self.bird.radius, pipe.x, pipe.bottom, PIPE_WIDTH, SCREEN_HEIGHT - pipe.bottom)
            if top_hit or bottom_hit:
                self.done = True
                return

            #detekcija prolaska ptice kroz cijev
            if not pipe.passed and self.bird.x > pipe.x + PIPE_WIDTH:
                self.score += 1
                pipe.passed = True

        if self.bird.y - self.bird.radius < 0:
            self.bird.y = self.bird.radius
            self.bird.velocity = 0

        if self.bird.y + self.bird.radius > GROUND_Y:
            self.bird.y = GROUND_Y - self.bird.radius
            self.done = True
            return

    def next_pipe(self):
        for pipe in self.pipes:
            if pipe.x + PIPE_WIDTH > self.bird.x:
                return pipe
        return None

    def get_inputs(self):
        pipe = self.next_pipe()

        return [self.bird.y/SCREEN_HEIGHT, 
                self.bird.velocity/max(MAX_FALL_SPEED, abs(JUMP_VELOCITY)), 
                (pipe.x-self.bird.x)/SCREEN_WIDTH, 
                (pipe.height - self.bird.y) / SCREEN_HEIGHT]
