# Fruit Ninja (Webcam Hand Tracking)

A small Fruit Ninja–style game that uses your webcam and hand tracking to control a slicing cursor. Move your index finger to slice flying fruit while avoiding bombs. The game runs for 10 minutes or ends immediately if you slice a bomb.

## How it works

- **Hand tracking**: Uses MediaPipe Hands (via OpenCV) to detect hand landmarks.
- **Cursor control**: The game uses the landmark index specified by `detect=8` (index fingertip) as the cursor position.
- **Fruit spawning**: Random fruit (and occasional bombs) spawn and drift across the screen.
- **Slicing**: A fruit is sliced when the cursor gets within a tolerance around the fruit.
- **Scoring**: Each sliced fruit increases the score. Slicing a bomb ends the game.
- **Visuals**: Pygame renders the background, fruit sprites, cursor trail, and splatter stains.

## Requirements

- Python 3.8+
- A webcam
- Python packages:
  - `opencv-python`
  - `mediapipe`
  - `pygame`

## Setup

Install dependencies:

- `pip install opencv-python mediapipe pygame`

## Run

From the project folder:

- `python fruitninja.py`

A webcam window will open alongside the game window.

## Gameplay

- Move your hand so the index fingertip is visible to the camera.
- Slice fruit by moving the cursor over them.
- Avoid bombs — slicing one ends the game.
- The game ends after 10 minutes.

## Project structure

- `fruitninja.py` — main game loop, rendering, and gameplay logic.
- `hand_tracking/HandTracking.py` — MediaPipe hand detection helper.
- `assets/` — sprites for fruit, cursor, background, and UI screens.

## Notes

- If tracking is unstable, ensure good lighting and keep your hand in view.
- Adjust `SCREEN_WIDTH`, `SCREEN_HEIGHT`, or the detection index if needed.
