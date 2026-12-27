import pygame
import sys
import numpy as np
class NeuralNetwork:

    def __init__(self, input_size=4, hidden_size=6, output_size=1):
        self.w1 = np.random.randn(input_size, hidden_size)
        self.b1 = np.random.randn(hidden_size)
        self.w2 = np.random.randn(hidden_size, output_size)
        self.b2 = np.random.randn(output_size)

    def predict(self, inputs):
        hidden = np.tanh(np.dot(inputs, self.w1) + self.b1)
        output = np.tanh(np.dot(hidden, self.w2) + self.b2)
        return output[0]

    def copy(self):
        clone = NeuralNetwork()
        clone.w1 = self.w1.copy()
        clone.b1 = self.b1.copy()
        clone.w2 = self.w2.copy()
        clone.b2 = self.b2.copy()
        return clone

    def mutate(self, rate=0.1, strength=0.3):
        for param in [self.w1, self.b1, self.w2, self.b2]:
            mask = np.random.rand(*param.shape) < rate
            param += mask * np.random.randn(*param.shape) * strength


pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong AI - Step 1")
clock = pygame.time.Clock()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

left_paddle = pygame.Rect(30, HEIGHT // 2 - 50, 15, 100)
right_paddle = pygame.Rect(WIDTH - 45, HEIGHT // 2 - 50, 15, 100)
ball = pygame.Rect(WIDTH // 2 - 10, HEIGHT // 2 - 10, 20, 20)

ball_vx = 5   
ball_vy = 5   
paddle_speed = 7
ai_brain = NeuralNetwork()


POP_SIZE = 50
paddles = []
for _ in range(POP_SIZE):
    paddles.append({
        "rect": right_paddle.copy(),
        "brain": NeuralNetwork(),
        "fitness": 0.0,
        "alive": True,
    })

generation = 1

def evolve(paddles):
    # 1. Sort all 50 paddles from highest fitness to lowest
    paddles.sort(key=lambda p: p["fitness"], reverse=True)

    # 2. Grab the top 5 brains as parents
    top_brains = [p["brain"] for p in paddles[:5]]

    # 3. Build the next generation of 50 paddles
    new_paddles = []
    # Keep 1 exact copy of the #1 winner so we never lose our best brain
    new_paddles.append({
        "rect": right_paddle.copy(),
        "brain": top_brains[0].copy(),
        "fitness": 0.0,
        "alive": True,
    })

    # Fill the remaining 49 slots with mutated clones of the top 5
    while len(new_paddles) < POP_SIZE:
        parent = top_brains[len(new_paddles) % len(top_brains)]
        child_brain = parent.copy()
        child_brain.mutate(rate=0.1, strength=0.3)
        new_paddles.append({
            "rect": right_paddle.copy(),
            "brain": child_brain,
            "fitness": 0.0,
            "alive": True,
        })

    return new_paddles


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_w] and left_paddle.top > 0:
        left_paddle.y -= paddle_speed
    if keys[pygame.K_s] and left_paddle.bottom < HEIGHT:
        left_paddle.y += paddle_speed
    left_paddle.centery = ball.centery

    
# this is where i could automate the left pad so it always tracks the ball by doing left_paddle.centery = ball.centery
  
    hit = False

    for p in paddles:
        if not p['alive']:
            continue
        inputs = np.array([
        p['rect'].centery / HEIGHT,
        ball.centerx / WIDTH,
        ball.centery / HEIGHT,
        (ball.centery - p['rect'].centery) / HEIGHT
    ])
        decision = p["brain"].predict(inputs)
        if decision > 0.1 and p["rect"].top > 0:
            p["rect"].y -= paddle_speed
        elif decision < -0.1 and p["rect"].bottom < HEIGHT:
            p["rect"].y += paddle_speed  
        p['fitness'] += .01

        if p["alive"]:
            if ball.colliderect(p["rect"]):
                hit = True
                p['fitness'] += 10
    if hit == True:
        ball_vx *= -1
        for p in paddles:
            if p["alive"] and not ball.colliderect(p["rect"]):
                p["alive"] = False
    
    
    if ball.colliderect(left_paddle):
        ball_vx *= -1
        

    ball.x += ball_vx
    ball.y += ball_vy

    if ball.top <= 0 or ball.bottom >= HEIGHT:
        ball_vy *= -1

    if ball.left <= 0:
        ball.center = (WIDTH // 2, HEIGHT // 2)
        ball_vx *= -1

    if ball.right >= WIDTH:
        for p in paddles:
            if p['alive']:
                p['alive'] = False
        ball.center = (WIDTH // 2, HEIGHT // 2)
        ball_vx *= -1

    if not any(p["alive"] for p in paddles):
        best_fitness = max(p["fitness"] for p in paddles)
        print(f"Generation {generation} ended | Best fitness: {best_fitness:.2f}")
        paddles = evolve(paddles)
        generation += 1
        ball.center = (WIDTH // 2, HEIGHT // 2)

    screen.fill(BLACK)
    for p in paddles:
        if p['alive']:
            pygame.draw.rect(screen, WHITE, p["rect"])
    pygame.draw.rect(screen, WHITE, left_paddle)
    pygame.draw.ellipse(screen, WHITE, ball)
    pygame.display.flip()
    clock.tick(60)

