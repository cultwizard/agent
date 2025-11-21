
import pygame
import random
from collections import deque

WIDTH, HEIGHT = 600, 600
ROWS, COLS = 20, 20
CELL = WIDTH // COLS
MAX_AGENTS = 10
HOME = (0, 0)

pygame.init()
pygame.font.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Firefighter Rescue Simulation")

WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)
BLUE = (0,0,255)

maze = [[0 for _ in range(COLS)] for _ in range(ROWS)]
maze[HOME[0]][HOME[1]] = 0

for _ in range(120):
    x, y = random.randint(0,ROWS-1), random.randint(0,COLS-1)
    if (x, y) != HOME:
        maze[x][y] = 1

# ---------- PATHFINDING ----------
def bfs(start, goal):
    queue = deque([start])
    visited = {start: None}
    while queue:
        curr = queue.popleft()
        if curr == goal:
            break
        x,y = curr
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            nx,ny = x+dx,y+dy
            if 0<=nx<ROWS and 0<=ny<COLS and maze[nx][ny]==0 and (nx,ny) not in visited:
                visited[(nx,ny)] = curr
                queue.append((nx,ny))
    path = []
    cur = goal
    while cur in visited and visited[cur] is not None:
        path.append(cur)
        cur = visited[cur]
    return path[::-1]

# ---------- AGENT ----------
class Agent:
    def __init__(self, pos):
        self.pos = pos
        self.path = []
        self.target = None
        self.state = "idle"

    def move(self):
        global victims, agents
        if self.path:
            self.pos = self.path.pop(0)

        if self.pos in victims:
            victims.remove(self.pos)

        if self.state == "rescuing" and self.pos == self.target:
            self.target = HOME
            self.path = bfs(self.pos, HOME)
            self.state = "returning"

        if self.state == "returning" and self.pos == HOME:
            agents.remove(self)

agents = []
victims = []

# ---------- VICTIM SPAWN ----------
def spawn_victim():
    while True:
        x,y = random.randint(0,ROWS-1),random.randint(0,COLS-1)
        if maze[x][y] == 0 and (x,y) not in victims:
            victims.append((x,y))
            break

# ---------- BOT CONTROL ----------
def manage_agents():
    while len(agents) < len(victims) and len(agents) < MAX_AGENTS:
        agents.append(Agent(HOME))


def assign_victims():
    for agent in agents:
        if agent.state == "idle" and victims:
            agent.target = victims[0]
            agent.path = bfs(agent.pos, agent.target)
            agent.state = "rescuing"

# ---------- DRAW ----------
def draw():
    WIN.fill(WHITE)

    bx = HOME[1] * CELL
    by = HOME[0] * CELL

    pygame.draw.rect(WIN, (0,255,0), (bx, by, CELL, CELL))
    pygame.draw.circle(WIN, (0,180,0), (bx + CELL//2, by + CELL//2), CELL//2 - 2)
    font = pygame.font.SysFont(None, 20)
    WIN.blit(font.render("START", True, (0,0,0)), (bx + 2, by + 2))

    for i in range(ROWS):
        for j in range(COLS):
            if maze[i][j] == 1:
                pygame.draw.rect(WIN, BLACK, (j*CELL, i*CELL, CELL, CELL))

    for v in victims:
        pygame.draw.circle(WIN, RED, (v[1]*CELL+15, v[0]*CELL+15), 10)

    for agent in agents:
        pygame.draw.circle(WIN, BLUE, (agent.pos[1]*CELL+15, agent.pos[0]*CELL+15), 10)

    pygame.display.flip()

clock = pygame.time.Clock()
SPAWN_INTERVAL = 12000
last_spawn = pygame.time.get_ticks()
run = True

# ---------- MAIN LOOP ----------
while run:
    clock.tick(3)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    now = pygame.time.get_ticks()
    if now - last_spawn > SPAWN_INTERVAL:
        spawn_victim()
        last_spawn = now

    manage_agents()
    assign_victims()

    for agent in agents[:]:
        agent.move()

    draw()

pygame.quit()
