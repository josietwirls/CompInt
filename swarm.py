import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
BLUE = (50, 150, 255)
LIGHT_BLUE = (150, 200, 255)
GREEN = (50, 255, 50)

# Agent properties
FREEZER_COUNT = 5
RUNNER_COUNT = 20
AGENT_RADIUS = 8
MAX_SPEED = 3
FREEZE_DISTANCE = 15
UNFREEZE_DISTANCE = 15
ATTRACTION_RANGE = 150
REPULSION_RANGE = 200


class Agent:
    def __init__(self, x, y, is_freezer=False):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.is_freezer = is_freezer
        self.frozen = False
        self.radius = AGENT_RADIUS
        
    def distance_to(self, other):
        """Calculate distance to another agent"""
        dx = other.x - self.x
        dy = other.y - self.y
        return math.sqrt(dx * dx + dy * dy)
    
    def update(self, agents):
        """Update agent position based on swarm intelligence rules"""
        if self.frozen:
            return
        
        # Acceleration components
        ax, ay = 0, 0
        
        if self.is_freezer:
            # Freezers are attracted to runners
            for agent in agents:
                if not agent.is_freezer and not agent.frozen:
                    dist = self.distance_to(agent)
                    if dist < ATTRACTION_RANGE and dist > 0:
                        # Attraction force
                        force = 0.05
                        dx = agent.x - self.x
                        dy = agent.y - self.y
                        ax += (dx / dist) * force
                        ay += (dy / dist) * force
        else:
            # Runners flee from freezers
            for agent in agents:
                if agent.is_freezer:
                    dist = self.distance_to(agent)
                    if dist < REPULSION_RANGE and dist > 0:
                        # Repulsion force (stronger when closer)
                        force = 0.08 * (REPULSION_RANGE / dist)
                        dx = self.x - agent.x
                        dy = self.y - agent.y
                        ax += (dx / dist) * force
                        ay += (dy / dist) * force
            
            # Runners are attracted to frozen runners
            for agent in agents:
                if not agent.is_freezer and agent.frozen:
                    dist = self.distance_to(agent)
                    if dist < ATTRACTION_RANGE and dist > 0:
                        # Attraction force to help frozen friends
                        force = 0.04
                        dx = agent.x - self.x
                        dy = agent.y - self.y
                        ax += (dx / dist) * force
                        ay += (dy / dist) * force
        
        # Update velocity
        self.vx += ax
        self.vy += ay
        
        # Limit speed
        speed = math.sqrt(self.vx * self.vx + self.vy * self.vy)
        if speed > MAX_SPEED:
            self.vx = (self.vx / speed) * MAX_SPEED
            self.vy = (self.vy / speed) * MAX_SPEED
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Bounce off walls
        if self.x < self.radius:
            self.x = self.radius
            self.vx = abs(self.vx)
        elif self.x > WIDTH - self.radius:
            self.x = WIDTH - self.radius
            self.vx = -abs(self.vx)
            
        if self.y < self.radius:
            self.y = self.radius
            self.vy = abs(self.vy)
        elif self.y > HEIGHT - self.radius:
            self.y = HEIGHT - self.radius
            self.vy = -abs(self.vy)
    
    def check_interactions(self, agents):
        """Check for freezing and unfreezing interactions"""
        if self.frozen:
            return
            
        for agent in agents:
            if agent == self:
                continue
                
            dist = self.distance_to(agent)
            
            # Freezers freeze runners
            if self.is_freezer and not agent.is_freezer and not agent.frozen:
                if dist < FREEZE_DISTANCE:
                    agent.frozen = True
                    agent.vx = 0
                    agent.vy = 0
            
            # Runners unfreeze frozen runners
            elif not self.is_freezer and not agent.is_freezer and agent.frozen:
                if dist < UNFREEZE_DISTANCE:
                    agent.frozen = False
                    # Give them some initial velocity to resume movement
                    agent.vx = random.uniform(-2, 2)
                    agent.vy = random.uniform(-2, 2)
    
    def draw(self, screen):
        """Draw the agent"""
        if self.is_freezer:
            color = RED
        elif self.frozen:
            color = LIGHT_BLUE
        else:
            color = BLUE
        
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
        
        # Draw outline for frozen agents
        if self.frozen:
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius + 2, 2)


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Freeze Tag Swarm Intelligence")
    clock = pygame.time.Clock()
    
    # Create agents
    agents = []
    
    # Create freezers
    for _ in range(FREEZER_COUNT):
        x = random.randint(50, WIDTH - 50)
        y = random.randint(50, HEIGHT - 50)
        agents.append(Agent(x, y, is_freezer=True))
    
    # Create runners
    for _ in range(RUNNER_COUNT):
        x = random.randint(50, WIDTH - 50)
        y = random.randint(50, HEIGHT - 50)
        agents.append(Agent(x, y, is_freezer=False))
    
    # Font for stats
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 24)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    # Reset simulation
                    agents.clear()
                    for _ in range(FREEZER_COUNT):
                        x = random.randint(50, WIDTH - 50)
                        y = random.randint(50, HEIGHT - 50)
                        agents.append(Agent(x, y, is_freezer=True))
                    for _ in range(RUNNER_COUNT):
                        x = random.randint(50, WIDTH - 50)
                        y = random.randint(50, HEIGHT - 50)
                        agents.append(Agent(x, y, is_freezer=False))
        
        # Update all agents
        for agent in agents:
            agent.update(agents)
        
        # Check interactions
        for agent in agents:
            agent.check_interactions(agents)
        
        # Draw everything
        screen.fill(BLACK)
        
        # Draw agents
        for agent in agents:
            agent.draw(screen)
        
        # Calculate and display stats
        frozen_count = sum(1 for agent in agents if not agent.is_freezer and agent.frozen)
        active_count = sum(1 for agent in agents if not agent.is_freezer and not agent.frozen)
        
        stats_text = font.render(f"Frozen: {frozen_count} | Active: {active_count}", True, WHITE)
        screen.blit(stats_text, (10, 10))
        
        instructions = small_font.render("Press R to reset | ESC to quit", True, WHITE)
        screen.blit(instructions, (10, HEIGHT - 30))
        
        legend_y = 50
        pygame.draw.circle(screen, RED, (20, legend_y), 8)
        legend_text = small_font.render("Freezers", True, WHITE)
        screen.blit(legend_text, (35, legend_y - 10))
        
        pygame.draw.circle(screen, BLUE, (20, legend_y + 30), 8)
        legend_text = small_font.render("Runners", True, WHITE)
        screen.blit(legend_text, (35, legend_y + 20))
        
        pygame.draw.circle(screen, LIGHT_BLUE, (20, legend_y + 60), 8)
        pygame.draw.circle(screen, WHITE, (20, legend_y + 60), 10, 2)
        legend_text = small_font.render("Frozen", True, WHITE)
        screen.blit(legend_text, (35, legend_y + 50))
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()


if __name__ == "__main__":
    main()
