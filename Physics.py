import pygame
import random
import math
import numpy as np
pygame.init()
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
R = 8.314  # Gas constant (J/(mol·K))
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)

class Particle:
    def __init__(self, x, y, vx, vy, radius=3):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.mass = 1.0
    def update(self, dt, box_width, box_height, box_x, box_y):
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.x - self.radius <= box_x:
            self.x = box_x + self.radius
            self.vx = abs(self.vx)
        elif self.x + self.radius >= box_x + box_width:
            self.x = box_x + box_width - self.radius
            self.vx = -abs(self.vx)
            
        if self.y - self.radius <= box_y:
            self.y = box_y + self.radius
            self.vy = abs(self.vy)
        elif self.y + self.radius >= box_y + box_height:
            self.y = box_y + box_height - self.radius
            self.vy = -abs(self.vy) 
    def draw(self, screen):
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.radius)
class GasSimulation:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Ideal Gas Law Simulation")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 20)
        self.temperature = 300  # SET TEMP HERE
        self.volume = 0.1 # SET VOLUME HERE
        self.n_moles = 1.0  # SET MOLES HERE FOR MIN
        self.pressure = self.calculate_pressure()
        
        self.box_x = 50
        self.box_y = 50
        self.update_box_size()
        
     
        self.particles = []
        self.create_particles()
    
        self.sliders = {
            'temperature': {'value': 300, 'min': 100, 'max': 1000, 'pos': (850, 100)},
            'volume': {'value': 0.1, 'min': 0.05, 'max': 0.3, 'pos': (850, 200)},
            'moles': {'value': 1.0, 'min': 0.1, 'max': 3.0, 'pos': (850, 300)},
            'pressure': {'value': self.pressure, 'min': 1000, 'max': 100000, 'pos': (850, 400)}
        }
        self.dragging = None
        
    def update_box_size(self):
      
        base_area = 300 * 300 
        scale_factor = self.volume / 0.1
        area = base_area * scale_factor
        
        side_length = math.sqrt(area)
        self.box_width = max(100, min(500, side_length))
        self.box_height = max(100, min(500, side_length))
        
    def calculate_pressure(self):
    
        return (self.n_moles * R * self.temperature) / self.volume
    
    def calculate_particle_speed(self):
        return math.sqrt(self.temperature / 300) * 50
    
    def create_particles(self):
        self.particles = []
        num_particles = int(self.n_moles * 30)  
        avg_speed = self.calculate_particle_speed()
        
        for _ in range(num_particles):
       
            x = random.uniform(self.box_x + 10, self.box_x + self.box_width - 10)
            y = random.uniform(self.box_y + 10, self.box_y + self.box_height - 10)
            angle = random.uniform(0, 2 * math.pi)
            speed = random.gauss(avg_speed, avg_speed * 0.3)
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
            self.particles.append(Particle(x, y, vx, vy))
    def update_from_pressure(self):
        self.volume = (self.n_moles * R * self.temperature) / self.pressure
        self.volume = max(0.05, min(0.3, self.volume))
        self.sliders['volume']['value'] = self.volume
        self.update_box_size()
    
    def update_simulation(self, dt):
        #THIS UPDATES IT LIVE
        avg_speed = self.calculate_particle_speed()
        for particle in self.particles:
            current_speed = math.sqrt(particle.vx**2 + particle.vy**2)
            if current_speed > 0:
                speed_ratio = avg_speed / current_speed
                particle.vx *= 0.99 + 0.01 * speed_ratio
                particle.vy *= 0.99 + 0.01 * speed_ratio

        for particle in self.particles:
            particle.update(dt, self.box_width, self.box_height, self.box_x, self.box_y)
    
    def draw_slider(self, name, slider_info):
        x, y = slider_info['pos']
        min_val, max_val = slider_info['min'], slider_info['max']
        value = slider_info['value']
     
        pygame.draw.rect(self.screen, GRAY, (x, y, 200, 20))
        
        # Slider handle
        handle_x = x + (value - min_val) / (max_val - min_val) * 200
        pygame.draw.circle(self.screen, BLUE, (int(handle_x), y + 10), 10)
        
        # Labels
        label = self.font.render(f"{name.title()}: {value:.3f}", True, BLACK)
        self.screen.blit(label, (x, y - 25))
        
        min_label = self.small_font.render(f"{min_val}", True, BLACK)
        max_label = self.small_font.render(f"{max_val}", True, BLACK)
        self.screen.blit(min_label, (x - 20, y + 25))
        self.screen.blit(max_label, (x + 180, y + 25))
    
    def handle_slider_click(self, pos):
        for name, slider_info in self.sliders.items():
            sx, sy = slider_info['pos']
            if sx <= pos[0] <= sx + 200 and sy <= pos[1] <= sy + 20:
                # Calculate new vallue
                ratio = (pos[0] - sx) / 200
                min_val, max_val = slider_info['min'], slider_info['max']
                new_value = min_val + ratio * (max_val - min_val)
                
                if name == 'temperature':
                    self.temperature = new_value
                    self.pressure = self.calculate_pressure()
                    self.sliders['pressure']['value'] = self.pressure
                elif name == 'volume':
                    self.volume = new_value
                    self.pressure = self.calculate_pressure()
                    self.sliders['pressure']['value'] = self.pressure
                    self.update_box_size()
                elif name == 'moles':
                    old_moles = self.n_moles
                    self.n_moles = new_value
                    self.pressure = self.calculate_pressure()
                    self.sliders['pressure']['value'] = self.pressure
                    
                    # Adjust number of particles
                    if self.n_moles != old_moles:
                        self.create_particles()
                elif name == 'pressure':
                    self.pressure = new_value
                    self.update_from_pressure()
                
                slider_info['value'] = new_value
                return name
        return None
    
    def draw_info(self):
        equation_text = self.font.render("PV = nRT", True, BLACK)
        self.screen.blit(equation_text, (850, 50))
        info_y = 500
        info_texts = [
            f"P = {self.pressure:.1f} Pa",
            f"V = {self.volume:.3f} m³",
            f"n = {self.n_moles:.1f} mol",
            f"R = {R:.3f} J/(mol·K)",
            f"T = {self.temperature:.1f} K",
            "",
            f"Particles: {len(self.particles)}",
            f"Box: {self.box_width:.0f}×{self.box_height:.0f} px"
        ]
        
        for i, text in enumerate(info_texts):
            if text:
                rendered = self.small_font.render(text, True, BLACK)
                self.screen.blit(rendered, (850, info_y + i * 20))
    
    def run(self):
        running = True
        
        while running:
            dt = self.clock.tick(FPS) / 1000.0  # Convert to seconds
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.dragging = self.handle_slider_click(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging = None
                elif event.type == pygame.MOUSEMOTION:
                    if self.dragging:
                        self.handle_slider_click(event.pos)
            
            # Update simulation
            self.update_simulation(dt)
            
            # Draw EVERYTHIG
            self.screen.fill(WHITE)
            
            # Draw thebox
            pygame.draw.rect(self.screen, BLACK, 
                           (self.box_x, self.box_y, self.box_width, self.box_height), 3)
            
            # Draw particles
            for particle in self.particles:
                particle.draw(self.screen)
    
            for name, slider_info in self.sliders.items():
                self.draw_slider(name, slider_info)
            
            self.draw_info()
            
            # Instructions
            instructions = [
                "Drag sliders to change parameters:",
                "• Temperature affects particle speed",
                "• Volume changes box size", 
                "• Moles changes particle count",
                "• Pressure adjusts volume (P∝1/V)"
            ]
            
            for i, instruction in enumerate(instructions):
                text = self.small_font.render(instruction, True, BLACK)
                self.screen.blit(text, (50, WINDOW_HEIGHT - 120 + i * 20))
            
            pygame.display.flip()
        
        pygame.quit()

if __name__ == "__main__":
    simulation = GasSimulation()
    simulation.run()