import pygame
import random
import time

pygame.init()

# COLOURS

BG_COLOUR = (255, 255, 255)
PIPE_COLOUR = (0, 0, 0)
BIRD_COLOUR = (16, 16, 16)
GAME_OVER_COLOUR = (139, 0, 0)


def text(surface: pygame.Surface, info: str, x: int, y: int,
         colour: tuple=(0, 0, 0), size: int=30, centered: bool=False):
    
    textfont = pygame.font.Font(None, size)
    text = textfont.render(info,True, colour)
    text_rect = text.get_rect(topleft=(x, y))
    if centered:
        text_rect.center = (x, y)
    surface.blit(text, text_rect)


class Pipe:

    def __init__(self, x: int, y: int, pipe_gap: int, surface: pygame.Surface, 
                 colour: tuple=PIPE_COLOUR, width: int=30) -> None:

        self.surface = surface
        self.win_height = self.surface.get_height()

        self.x, self.y = x, y
        self.colour = colour
        self.pipe_gap = pipe_gap
        self.width = width
        self.top_height = random.randint(self.pipe_gap*2, self.win_height - self.pipe_gap*2)
        self.bottom_height = self.win_height - self.top_height - self.pipe_gap

        self.top_body = pygame.Rect(self.x, self.y, self.width, self.top_height)
        self.points_rect = pygame.Rect(self.x, self.top_height, self.width, self.pipe_gap)
        self.bottom_body = pygame.Rect(self.x, self.top_height + self.pipe_gap, self.width, self.bottom_height)
    
    def draw(self) -> None:

        pygame.draw.rect(self.surface, self.colour, self.top_body)
        pygame.draw.rect(self.surface, self.colour, self.bottom_body)


class Bird:

    def __init__(self, x: int, y: int, width: int, surface: pygame.Surface, colour: tuple=BIRD_COLOUR) -> None:

        self.colour = colour
        self.surface = surface
        self.width = width
        self.initVel = -5
        self.vel = self.initVel
        self.alive = True
        self.score = 0

        self.is_jumping = False

        self.pipes_seen = []

        self.body = pygame.Rect(x, y, self.width, self.width)
    
    def draw(self) -> None:

        pygame.draw.ellipse(self.surface, self.colour, self.body)
    
    def update(self, pipes: list[Pipe], score: int) -> int:
        
        # update velocity
        if self.vel >= self.initVel:
            self.vel += 0.5
        self.body.y += self.vel
        if self.vel == -2:
            self.isJumping = False

        for pipe in pipes:

            if pipe not in self.pipes_seen and self.body.colliderect(pipe.points_rect):
                self.pipes_seen.append(pipe)
                score += 1
            
            if self.body.colliderect(pipe.top_body) or self.body. colliderect(pipe.bottom_body) or\
            self.body.top > self.surface.get_height() or self.body.bottom < 0:
                self.alive = False
                
        return score

    
    def jump(self) -> None:

        self.is_jumping = True
        self.vel = self.initVel


def update(pipes: list[Pipe], bird: Bird, start_time: float, surface: pygame.Surface, score: int) -> float|int:

    # spawn a new pipe every n seconds
    n = 1
    if time.time() - start_time >= n:
        start_time = time.time()
        sample_pipe = pipes[0]
        pipes.append(Pipe(surface.get_width(), 0, sample_pipe.pipe_gap, surface))

    pipe_vel = 3

    for pipe in pipes:
        
        if pipe.top_body.right - pipe_vel < 0:
            pipes.remove(pipe) 
            if pipe in bird.pipes_seen:
                bird.pipes_seen.remove(pipe)
        else:
            pipe.top_body.x -= pipe_vel
            pipe.points_rect.x -= pipe_vel
            pipe.bottom_body.x -= pipe_vel

    
    score = bird.update(pipes, score)

    return start_time, score


def draw_surface(surface: pygame.Surface, pipes: list[Pipe], bird: Bird, score: int) -> None:

    surface.fill(BG_COLOUR)

    for pipe in pipes:
        pipe.draw()

    bird.draw()

    text(surface, f"score: {score}", 10, 10)

    pygame.display.update()

def draw_game_over(surface: pygame.Surface, score: int, highscore: int) -> None:

    surface.fill(GAME_OVER_COLOUR)
    text(surface, "GAME OVER", surface.get_width()//2, surface.get_height()//2 - 40, (255, 255, 255), centered=True)
    text(surface, f"SCORE: {score}", surface.get_width()//2, surface.get_height()//2, (255, 255, 255), centered=True)
    text(surface, f"HIGHSCORE: {highscore}", surface.get_width()//2, surface.get_height()//2 + 25, (255, 255, 255), centered=True)
    text(surface, f"[press 'r' to restart]", surface.get_width()//2, surface.get_height()//2 + 50,\
        (255, 255, 255), centered=True, size=20)
    pygame.display.update()


def main() -> None:

    width, height = 600, 400
    win = pygame.display.set_mode((width, height))
    clock = pygame.time.Clock()
    
    start_time = time.time()

    with open("highscore.txt") as f:
        highscore = int(f.readline().strip("\n"))

    pipe_gap = 68
    # when initialised, one pipe is spawned just outside the right border
    pipes = [Pipe(width, 0, pipe_gap, win)]

    bird_size = 20 # diameter of bird
    bird = Bird(width // 3, height // 2 - bird_size // 2, bird_size, win)

    score = 0
    game_over = False

    while True:

        clock.tick(60)
        game_over = not bird.alive
        pygame.display.set_caption(f"flappy bird (fps: {int(clock.get_fps())})")

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.KEYDOWN:
                keys = pygame.key.get_pressed()

                if not game_over and (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]):
                    bird.jump()
                if keys[pygame.K_r]:
                    game_over = False
                    del bird
                    bird = Bird(width // 3, height // 2 - bird_size // 2, bird_size, win)
                    start_time = time.time()
                    pipes = [Pipe(width, 0, pipe_gap, win)]
                    score = 0
            
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:

                bird.jump()

        if not game_over:
            start_time, score = update(pipes, bird, start_time, win, score)
            draw_surface(win, pipes, bird, score)
        else:
            if score > highscore:
                with open("highscore.txt", "w") as f:
                    f.write(str(score))
                    highscore = score
            draw_game_over(win, score, highscore)

        
if __name__ == "__main__":
    main()