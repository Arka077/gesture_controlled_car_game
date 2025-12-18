# Gesture Controlled Car Game

A car racing game that you control with hand gestures using your webcam!

## What is this?

This is a simple 3-lane car racing game where you control the car by moving your hand in front of your camera. Instead of using a keyboard or gamepad, you just swipe left and right to change lanes, and make a fist to brake.

## Game Features

### How to Control
- **Swipe Left**: Move your hand quickly to the left → Car changes to left lane
- **Swipe Right**: Move your hand quickly to the right → Car changes to right lane  
- **Make a Fist**: Close your hand into a fist → Car brakes/slows down
- **No Hand**: Remove your hand from camera → Car continues at normal speed

### Game Elements
- **3 Lanes**: Simple road with three lanes to drive on
- **Different Obstacles**: 
  - Cars (10 points to avoid)
  - Trucks (20 points to avoid) 
  - Construction barriers (5 points to avoid)
  - Golden stars (50 bonus points to collect)
- **Scoring**: Get points for distance traveled and avoiding obstacles
- **Multiplier**: Collecting bonus stars increases your score multiplier

### Visual Features
- Realistic car graphics with working headlights and brake lights
- Road texture with proper lane markings
- Particle effects for speed sensation
- Real-time camera view showing your hand gestures
- Score tracking and high score system

## Setup Instructions

You'll need Python 3.11 for this to work properly (MediaPipe doesn't work well with Python 3.13 yet).

### Install Python 3.11
If you don't have Python 3.11, download it from python.org

### Create Project Environment
```bash
# Make sure you're in the project folder
cd \"path\\to\\gesture controlled car\"

# Create virtual environment with Python 3.11
py -3.11 -m venv venv

# Activate the environment
.\\venv\\Scripts\\Activate.ps1

# Install required packages
pip install -r requirements.txt
```

### Run the Game
```bash
python main.py
```

## How to Play

1. **Start the game** - Run `python main.py`
2. **Position yourself** - Sit in front of your webcam with good lighting
3. **Practice gestures** - The camera window shows you what the game sees
4. **Drive!** - Swipe to change lanes, avoid obstacles, collect stars
5. **Game Over** - Press 'R' to restart or 'ESC' to quit

## Game Controls

The camera screen shows three zones and your current gesture:

```
Camera View:
┌─────────────────────────────┐
│   Your hand gestures here   │
│                             │
│👈 SWIPE ✋ READY 👉 SWIPE  │
│                             │
│    Shows: Current Command   │
└─────────────────────────────┘
```

## Tips for Best Experience

- **Good lighting** - Make sure your hand is clearly visible
- **Clear background** - Avoid busy patterns behind your hand  
- **Smooth movements** - Don't move your hand too quickly or jerkily
- **Practice swipes** - Get used to the swipe detection timing
- **Fist detection** - Make a clear, tight fist for reliable braking

## What's Included

- `main.py` - Main game loop and display
- `gesture_detector.py` - Hand tracking and gesture recognition
- `car.py` - Car physics and graphics  
- `road.py` - Road, obstacles, and scoring system
- `requirements.txt` - List of required Python packages

## Requirements

- Python 3.11
- Webcam
- Good lighting for hand detection
- Windows, Mac, or Linux

The game uses:
- **OpenCV** for camera input
- **MediaPipe** for hand tracking  
- **Pygame** for graphics and game engine
- **NumPy** for calculations

## Troubleshooting

**Camera not working?**
- Check if other apps are using your camera
- Try changing the camera index in main.py (line with `cv2.VideoCapture(0)`)

**Hand not detected?**
- Improve lighting in your room
- Make sure your hand is clearly visible against the background
- Check that your camera is working

**Game running slowly?**
- Close other applications to free up processing power
- Make sure you're using Python 3.11 in a virtual environment

**Gestures not working?**
- Practice making clear swipe motions
- Make sure your entire hand is visible in the camera
- Try adjusting the swipe sensitivity settings in gesture_detector.py

Have fun playing! 🚗✋