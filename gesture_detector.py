import cv2
import mediapipe as mp
import numpy as np
import time

class GestureDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.frame_width = 640
        self.frame_height = 480
        
        # Track hand positions for swipe detection
        self.hand_positions = []
        self.last_swipe_time = 0
        self.swipe_cooldown = 0.5
        self.swipe_threshold = 0.15
        self.position_history_size = 10
        
    def detect_swipe(self, current_pos):
        """Check if user made a left or right swipe gesture"""
        current_time = time.time()
        
        # Keep track of recent hand positions
        self.hand_positions.append((current_pos, current_time))
        
        # Only keep positions from the last half second
        cutoff_time = current_time - 0.5
        self.hand_positions = [(pos, t) for pos, t in self.hand_positions if t > cutoff_time]
        
        # Need enough data points to detect a swipe
        if len(self.hand_positions) < 5:
            return None
            
        # Don't detect swipes too frequently
        if current_time - self.last_swipe_time < self.swipe_cooldown:
            return None
        
        # Compare start and end positions
        start_pos = self.hand_positions[0][0]
        end_pos = self.hand_positions[-1][0]
        
        horizontal_movement = end_pos - start_pos
        
        # Check if movement is big enough to be a swipe
        if horizontal_movement > self.swipe_threshold:
            self.last_swipe_time = current_time
            self.hand_positions.clear()
            return "SWIPE_RIGHT"
        elif horizontal_movement < -self.swipe_threshold:
            self.last_swipe_time = current_time
            self.hand_positions.clear()
            return "SWIPE_LEFT"
            
        return None
    
    def is_finger_extended(self, landmarks, finger_tip_id, finger_pip_id):
        """Check if a finger is extended by comparing tip and PIP joint positions"""
        return landmarks[finger_tip_id].y < landmarks[finger_pip_id].y
    
    def detect_fist(self, landmarks):
        """Detect if hand is making a fist (all fingers closed)"""
        # Check if all fingers are closed
        index_extended = self.is_finger_extended(landmarks, 8, 6)
        middle_extended = self.is_finger_extended(landmarks, 12, 10)
        ring_extended = self.is_finger_extended(landmarks, 16, 14)
        pinky_extended = self.is_finger_extended(landmarks, 20, 18)
        
        # Fist if no fingers are extended
        return not (index_extended or middle_extended or ring_extended or pinky_extended)
    
    def detect_gesture(self, landmarks):
        """Detect gestures based on hand position and fist detection"""
        # Get wrist position for swipe detection
        wrist = landmarks[0]
        hand_x = wrist.x  # Normalized coordinate (0-1)
        
        # Check for fist first
        if self.detect_fist(landmarks):
            return "BRAKE"
        
        # Check for swipe gesture
        swipe = self.detect_swipe(hand_x)
        if swipe:
            return swipe
            
        # Default state - no specific gesture
        return "NONE"
    
    def draw_swipe_trail(self, frame):
        """Draw hand movement trail for visual feedback"""
        if len(self.hand_positions) > 1:
            height, width = frame.shape[:2]
            
            # Draw trail of hand movement
            for i in range(1, len(self.hand_positions)):
                pos1 = self.hand_positions[i-1][0]
                pos2 = self.hand_positions[i][0]
                
                # Convert normalized coordinates to pixel coordinates
                x1, x2 = int(pos1 * width), int(pos2 * width)
                y1, y2 = height // 2, height // 2  # Draw at center height
                
                # Fade color based on age of trail
                alpha = i / len(self.hand_positions)
                color_intensity = int(255 * alpha)
                cv2.line(frame, (x1, y1), (x2, y2), (0, color_intensity, 255), 3)
    
    def process_frame(self, frame):
        """Process a frame and return gesture and annotated frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        gesture = "NONE"
        height, width = frame.shape[:2]
        
        # Draw swipe trail
        self.draw_swipe_trail(frame)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks with better styling
                self.mp_drawing.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing.DrawingSpec(color=(0, 255, 255), thickness=2, circle_radius=3),
                    self.mp_drawing.DrawingSpec(color=(255, 0, 255), thickness=2)
                )
                
                # Detect gesture
                gesture = self.detect_gesture(hand_landmarks.landmark)
                
                # Get hand center for visualization
                wrist = hand_landmarks.landmark[0]
                hand_center_x = int(wrist.x * width)
                hand_center_y = int(wrist.y * height)
                
                # Draw hand center with pulsing effect
                pulse_radius = int(15 + 5 * abs(time.time() % 2 - 1))
                cv2.circle(frame, (hand_center_x, hand_center_y), pulse_radius, (0, 255, 0), 2)
        
        # Enhanced status display
        self.draw_status_overlay(frame, gesture, height, width)
        
        return gesture, frame
    
    def draw_status_overlay(self, frame, gesture, height, width):
        """Draw enhanced status overlay"""
        # Create semi-transparent overlay for text
        overlay = frame.copy()
        
        # Status box
        status_box = ((10, 10), (width - 10, 120))
        cv2.rectangle(overlay, status_box[0], status_box[1], (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Draw gesture text with better styling
        if gesture == "BRAKE":
            color = (0, 0, 255)
            text = "🛑 BRAKING"
        elif gesture == "SWIPE_LEFT":
            color = (255, 255, 0)
            text = "← SWIPE LEFT"
        elif gesture == "SWIPE_RIGHT":
            color = (255, 255, 0)
            text = "SWIPE RIGHT →"
        else:
            color = (0, 255, 0)
            text = "✋ READY"
        
        cv2.putText(frame, text, (20, 40), 
                   cv2.FONT_HERSHEY_DUPLEX, 1.2, color, 2)
        
        # Instructions
        cv2.putText(frame, "Swipe left/right to change lanes", (20, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.putText(frame, "Make fist to brake", (20, 95), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)