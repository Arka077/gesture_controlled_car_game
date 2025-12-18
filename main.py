import pygame
import cv2
import sys
from gesture_detector import GestureDetector
from car import Car
from road import Road

class GestureCarGame:
    def __init__(self):
        pygame.init()
        
        # Game window setup
        self.SCREEN_WIDTH = 600
        self.SCREEN_HEIGHT = 800
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Gesture Controlled Car Game - Swipe Control")
        
        # Camera window dimensions
        self.CAMERA_WIDTH = 100
        self.CAMERA_HEIGHT = 100
        
        # Game timing
        self.clock = pygame.time.Clock()
        self.FPS = 60
        
        # Game objects
        self.gesture_detector = GestureDetector()
        self.car = Car(200, 650, 45, 70)  # Position car near bottom of screen
        self.road = Road(self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
        
        # Camera setup
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 100)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 100)
        
        # Game state tracking
        self.game_state = "PLAYING"
        self.current_gesture = "NONE"
        self.last_score = 0
        self.high_score = 0
        
        # UI effects
        self.score_popup_timer = 0
        self.last_bonus_points = 0
        
        # Colors
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.RED = (255, 0, 0)
        self.GREEN = (0, 255, 0)
        self.YELLOW = (255, 255, 0)
        self.BLUE = (0, 100, 255)
        
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r and self.game_state == "GAME_OVER":
                    self.restart_game()
        return True
    
    def process_camera(self):
        """Process camera input for gesture detection"""
        ret, frame = self.cap.read()
        if not ret:
            return "NONE", None
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Process gesture
        gesture, annotated_frame = self.gesture_detector.process_frame(frame)
        
        return gesture, annotated_frame
    
    def update(self, dt):
        """Update game logic"""
        if self.game_state == "PLAYING":
            # Update car with current gesture
            self.car.update_controls(self.current_gesture)
            self.car.update(dt)
            
            # Update road with car's movement speed
            self.road.update(dt, self.car.velocity)
            
            # Check collisions and bonuses
            collision, bonus_points = self.road.check_collisions(self.car.get_rect())
            
            if collision:
                self.game_state = "GAME_OVER"
                if self.road.get_score() > self.high_score:
                    self.high_score = self.road.get_score()
            elif bonus_points > 0:
                # Show bonus points popup
                self.last_bonus_points = bonus_points
                self.score_popup_timer = 2.0  # Show for 2 seconds
            
            # Update score popup timer
            if self.score_popup_timer > 0:
                self.score_popup_timer -= dt
    
    def draw_camera_view(self, camera_frame):
        """Draw the camera view on screen"""
        if camera_frame is not None:
            # Resize frame to fit in corner
            resized_frame = cv2.resize(camera_frame, (self.CAMERA_WIDTH, self.CAMERA_HEIGHT))
            
            # Convert to pygame surface
            frame_rgb = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
            frame_surface = pygame.surfarray.make_surface(frame_rgb.swapaxes(0, 1))
            
            # Draw in bottom-right corner (outside game area)
            x = self.SCREEN_WIDTH - self.CAMERA_WIDTH - 10
            y = self.SCREEN_HEIGHT - self.CAMERA_HEIGHT - 10
            self.screen.blit(frame_surface, (x, y))
            
            # Draw border around camera view
            camera_rect = pygame.Rect(x, y, self.CAMERA_WIDTH, self.CAMERA_HEIGHT)
            pygame.draw.rect(self.screen, self.WHITE, camera_rect, 2)
    
    def draw_ui(self):
        """Draw UI elements with enhanced graphics"""
        # Create semi-transparent background for UI
        ui_surface = pygame.Surface((300, 250), pygame.SRCALPHA)
        pygame.draw.rect(ui_surface, (0, 0, 0, 100), (0, 0, 300, 250), border_radius=10)
        self.screen.blit(ui_surface, (10, 10))
        
        font_large = pygame.font.Font(None, 42)
        font_medium = pygame.font.Font(None, 32)
        font_small = pygame.font.Font(None, 24)
        
        y_offset = 25
        
        # Score display with glow effect
        score_text = f"Score: {self.road.get_score()}"
        for offset in [(2, 2), (1, 1), (0, 0)]:
            color = (50, 50, 50) if offset != (0, 0) else self.YELLOW
            score_surface = font_large.render(score_text, True, color)
            self.screen.blit(score_surface, (25 + offset[0], y_offset + offset[1]))
        y_offset += 45
        
        # Multiplier display
        multiplier = self.road.get_multiplier()
        if multiplier > 1.0:
            mult_text = f"Multiplier: {multiplier:.1f}x"
            mult_color = self.GREEN if multiplier < 2.0 else self.RED
            mult_surface = font_medium.render(mult_text, True, mult_color)
            self.screen.blit(mult_surface, (25, y_offset))
            y_offset += 35
        
        # Current gesture/command with color coding
        if self.current_gesture == "BRAKE":
            command_color = self.RED
            command_text = "🛑 BRAKING"
        elif self.current_gesture == "SWIPE_LEFT":
            command_color = self.BLUE
            command_text = "⬅️ LANE LEFT"
        elif self.current_gesture == "SWIPE_RIGHT":
            command_color = self.BLUE
            command_text = "➡️ LANE RIGHT"
        else:
            command_color = self.GREEN
            command_text = "✋ READY"
        
        command_surface = font_medium.render(command_text, True, command_color)
        self.screen.blit(command_surface, (25, y_offset))
        y_offset += 35
        
        # Speed and lane info
        speed_text = f"Speed: {int(self.car.velocity)}"
        speed_surface = font_small.render(speed_text, True, self.WHITE)
        self.screen.blit(speed_surface, (25, y_offset))
        y_offset += 25
        
        # Lane indicator with visual representation
        lane_names = ["LEFT", "CENTER", "RIGHT"]
        lane_text = f"Lane: {lane_names[self.car.lane]}"
        lane_surface = font_small.render(lane_text, True, self.WHITE)
        self.screen.blit(lane_surface, (25, y_offset))
        
        # Visual lane indicator
        lane_indicator_y = y_offset + 25
        for i in range(3):
            lane_rect = pygame.Rect(25 + i * 30, lane_indicator_y, 25, 15)
            if i == self.car.lane:
                pygame.draw.rect(self.screen, self.GREEN, lane_rect, border_radius=3)
            else:
                pygame.draw.rect(self.screen, (100, 100, 100), lane_rect, 2, border_radius=3)
        
        # High score display
        if self.high_score > 0:
            high_score_text = f"High Score: {self.high_score}"
            high_score_surface = font_small.render(high_score_text, True, self.YELLOW)
            self.screen.blit(high_score_surface, (25, lane_indicator_y + 35))
        
        # Bonus points popup
        if self.score_popup_timer > 0:
            popup_alpha = min(255, int(self.score_popup_timer * 127))
            popup_surface = pygame.Surface((150, 50), pygame.SRCALPHA)
            popup_color = (*self.YELLOW, popup_alpha)
            pygame.draw.rect(popup_surface, popup_color, (0, 0, 150, 50), border_radius=10)
            
            bonus_text = f"+{self.last_bonus_points} BONUS!"
            bonus_surface = font_medium.render(bonus_text, True, (255, 255, 255, popup_alpha))
            popup_surface.blit(bonus_surface, (10, 15))
            
            self.screen.blit(popup_surface, (self.SCREEN_WIDTH // 2 - 75, 100))
        
        # Enhanced controls info
        controls_y = self.SCREEN_HEIGHT - 140
        controls_bg = pygame.Surface((280, 130), pygame.SRCALPHA)
        pygame.draw.rect(controls_bg, (0, 0, 0, 120), (0, 0, 280, 130), border_radius=8)
        self.screen.blit(controls_bg, (10, controls_y))
        
        controls = [
            "SWIPE CONTROLS:",
            "Swipe Left: ← Change Lane",
            "Swipe Right: → Change Lane",
            "Fist: 🛑 Brake",
            "Collect ⭐ for bonus points!"
        ]
        
        for i, control in enumerate(controls):
            color = self.YELLOW if i == 0 else (220, 220, 220)
            font = font_small if i > 0 else font_medium
            control_text = font.render(control, True, color)
            self.screen.blit(control_text, (20, controls_y + 10 + i * 25))
    
    def draw_game_over(self):
        """Draw enhanced game over screen"""
        font_title = pygame.font.Font(None, 84)
        font_large = pygame.font.Font(None, 48)
        font_medium = pygame.font.Font(None, 36)
        
        # Semi-transparent overlay with gradient effect
        overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.SRCALPHA)
        for y in range(self.SCREEN_HEIGHT):
            alpha = int(150 * (y / self.SCREEN_HEIGHT))
            pygame.draw.line(overlay, (0, 0, 0, alpha), (0, y), (self.SCREEN_WIDTH, y))
        self.screen.blit(overlay, (0, 0))
        
        center_x = self.SCREEN_WIDTH // 2
        center_y = self.SCREEN_HEIGHT // 2
        
        # Game over text with glow effect
        game_over_texts = [("GAME OVER", self.RED, font_title)]
        for text, color, font in game_over_texts:
            # Glow effect
            for offset in [(3, 3), (2, 2), (1, 1), (0, 0)]:
                glow_color = (100, 0, 0) if offset != (0, 0) else color
                text_surface = font.render(text, True, glow_color)
                text_rect = text_surface.get_rect(center=(center_x + offset[0], center_y - 120 + offset[1]))
                self.screen.blit(text_surface, text_rect)
        
        # Final score with enhanced styling
        final_score = self.road.get_score()
        score_text = f"Final Score: {final_score}"
        score_surface = font_large.render(score_text, True, self.YELLOW)
        score_rect = score_surface.get_rect(center=(center_x, center_y - 50))
        self.screen.blit(score_surface, score_rect)
        
        # High score notification
        if final_score >= self.high_score and final_score > 0:
            new_high_text = "NEW HIGH SCORE!"
            high_surface = font_medium.render(new_high_text, True, self.GREEN)
            high_rect = high_surface.get_rect(center=(center_x, center_y - 10))
            self.screen.blit(high_surface, high_rect)
        elif self.high_score > 0:
            high_text = f"High Score: {self.high_score}"
            high_surface = font_medium.render(high_text, True, (200, 200, 200))
            high_rect = high_surface.get_rect(center=(center_x, center_y - 10))
            self.screen.blit(high_surface, high_rect)
        
        # Distance traveled
        distance_text = f"Distance: {int(self.road.distance_traveled)}m"
        distance_surface = font_medium.render(distance_text, True, self.WHITE)
        distance_rect = distance_surface.get_rect(center=(center_x, center_y + 30))
        self.screen.blit(distance_surface, distance_rect)
        
        # Restart instructions with better styling
        restart_bg = pygame.Surface((400, 80), pygame.SRCALPHA)
        pygame.draw.rect(restart_bg, (0, 0, 0, 150), (0, 0, 400, 80), border_radius=10)
        self.screen.blit(restart_bg, (center_x - 200, center_y + 70))
        
        restart_text = "Press R to Restart or ESC to Quit"
        restart_surface = font_medium.render(restart_text, True, self.WHITE)
        restart_rect = restart_surface.get_rect(center=(center_x, center_y + 110))
        self.screen.blit(restart_surface, restart_rect)
    
    def restart_game(self):
        """Restart the game"""
        self.car.reset_position(200, 650)  # Bottom of screen position
        self.road.reset()
        self.game_state = "PLAYING"
    
    def run(self):
        """Main game loop with enhanced graphics"""
        running = True
        
        while running:
            dt = self.clock.tick(self.FPS) / 1000.0  # Delta time in seconds
            
            # Handle events
            running = self.handle_events()
            
            # Process camera for gestures
            self.current_gesture, camera_frame = self.process_camera()
            
            # Update game
            self.update(dt)
            
            # Draw background gradient
            for y in range(self.SCREEN_HEIGHT):
                color_intensity = int(20 + 15 * (y / self.SCREEN_HEIGHT))
                pygame.draw.line(self.screen, (color_intensity, color_intensity, color_intensity + 5), 
                               (0, y), (self.SCREEN_WIDTH, y))
            
            # Draw road and car
            self.road.draw_road(self.screen)
            self.road.draw_obstacles(self.screen)
            self.car.draw(self.screen)
            
            # Draw UI
            self.draw_ui()
            
            # Display camera view in separate window
            if camera_frame is not None:
                cv2.imshow("Camera Feed - Gesture Detection", camera_frame)
            
            # Draw game over screen if needed
            if self.game_state == "GAME_OVER":
                self.draw_game_over()
            
            pygame.display.flip()
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = GestureCarGame()
    game.run()