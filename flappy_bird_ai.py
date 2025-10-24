import neat
import os
import pygame
import time
import random

import main

# COLOURS

BG_COLOUR = (255, 255, 255)
PIPE_COLOUR = (0, 0, 0)
BIRD_COLOUR = (16, 16, 16)
GAME_OVER_COLOUR = (139, 0, 0)


class FlappyBirdGame:

    def __init__(self, surface: pygame.Surface, width: int, height: int) -> None:

        self.surface = surface
        self.width = width
        self.height = height
        self.clock = pygame.time.Clock()
        self.start_time = time.time()

        self.bird_size = 20 # bird diameter
        self.birds = []
        
        self.pipe_gap = 68
        self.pipes = [main.Pipe(self.width, 0, self.pipe_gap, self.surface)]

        self.nets = []

    def get_next_pipe(self, bird: main.Bird) -> main.Pipe:

        for index, pipe in enumerate(self.pipes):
            if pipe.top_body.left < bird.body.right:
                return self.pipes[index + 1]
        return self.pipes[0]

    def draw(self) -> None:

        self.surface.fill(BG_COLOUR)
        for bird in self.birds:
            bird.draw()
        for pipe in self.pipes:
            pipe.draw()
        
        main.text(self.surface, f"alive: {[bird.alive for bird in self.birds].count(True)}", 10, 10, (50, 50, 50))

        pygame.display.update()

    def update_game(self) -> None:

        n = 1 # spawn a pipe every n seconds
        if time.time() - self.start_time >= n:
            self.start_time = time.time()
            self.pipes.append(main.Pipe(self.width, 0, self.pipe_gap, self.surface))
        
        pipe_vel = 3

        # remove pipe if it exits the screen, otherwise move pipe
        for pipe in self.pipes:
            if pipe.top_body.right - pipe_vel < 0:
                self.pipes.remove(pipe)
                for bird in self.birds:
                    if pipe in bird.pipes_seen:
                        bird.pipes_seen.remove(pipe)
                del pipe
            else:
                pipe.top_body.x -= pipe_vel
                pipe.points_rect.x -= pipe_vel
                pipe.bottom_body.x -= pipe_vel
        
        for bird in self.birds:
            bird.score = bird.update(self.pipes, bird.score)


    def train_ai(self, genomes, config) -> None:
        
        for _, genome in genomes:
            
            genome.fitness = 0

            self.birds.append(main.Bird(self.width // 3,
                                        self.height // 2 - self.bird_size // 2,
                                        self.bird_size, self.surface)
            )

            self.nets.append(neat.nn.FeedForwardNetwork.create(genome, config))

        while True:

            self.clock.tick(60)
            pygame.display.set_caption(f"Flappy bird    (fps: {int(self.clock.get_fps())})")
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()
            
            for (_, genome), net, bird in zip(genomes, self.nets, self.birds):
                if bird.alive:
                    next_pipe = self.get_next_pipe(bird)
                    output = net.activate((bird.body.centery,
                                           abs(bird.body.centery - next_pipe.points_rect.bottom),
                                           abs(bird.body.centery - next_pipe.points_rect.top)))
                    
                    # the activate function returns a 2D list, so to get the output get the first item in the first list
                    if output[0] > 0.5:
                        bird.jump()
                    
                    bird.update(self.pipes, bird.score)

                    if bird.score > 10:
                        genome.fitness += 7
                        self.calculate_fitness(genomes)
                        break

                    if not bird.alive:
                        genome.fitness += -1
                    else:
                        genome.fitness += 0.01
                    
                    if bird.body.colliderect(next_pipe.points_rect):
                        genome.fitness += 5
            
            self.update_game()
            self.draw()

            if all([not bird.alive for bird in self.birds]):
                self.calculate_fitness(genomes)
                break
            
    
    def calculate_fitness(self, genomes) -> None:

        for (_, genome), bird in zip(genomes, self.birds):
            genome.fitness += bird.score
                

def eval_genomes(genomes, config):
    
    width, height = 600, 400
    win = pygame.display.set_mode((width, height))

    game = FlappyBirdGame(win, width, height)
    game.train_ai(genomes, config)

def run(config_path: str) -> None:
    
    config = neat.config.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_path)
    
    # p = neat.Checkpointer.restore_checkpoint('neat-checkpoint-x') # restore from checkpoint x
    pop = neat.Population(config)
    pop.add_reporter(neat.StdOutReporter(True)) # shows info about gens
    stats = neat.StatisticsReporter()
    pop.add_reporter(stats)
    # pop.add_reporter(neat.Checkpointer(3)) # saves a checkpoint after every x gens

    best_nn = pop.run(eval_genomes, 50) # fitness function, maximum number of gens


if __name__ == "__main__":
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, 'config.txt')
    run(config_path)