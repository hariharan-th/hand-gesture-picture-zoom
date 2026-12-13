# Hand Gesture Picture Zoom

Control a picture with simple two-hand gestures using **Python**, **OpenCV**, and **MediaPipe** hand tracking.

Both hands must make a thumb-to-index pinch to activate control. While pinching, move the hands apart or together to zoom. Move both hands in the same direction to reposition the picture. Release either pinch to lock the picture in place.

## Features

- Live webcam hand tracking
- Two-hand pinch gesture as an activation switch
- Zoom control based on the distance between hands
- Picture movement based on the midpoint between hands
- Built-in sample image, so no image file is required to start
- Optional support for a user-supplied image
- On-screen gesture and zoom status

## Requirements

- Windows, macOS, or Linux
- Python 3.10 or newer (Python 3.10 is a suitable choice for this setup)
- A webcam

Python packages are listed in [`requirements.txt`](requirements.txt).

## Setup on Windows

Open this project folder in VS Code. Open **Terminal → New Terminal** and run these commands one at a time:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
python -m pip install --upgrade pip
```

```powershell
pip install -r requirements.txt
```

If PowerShell blocks virtual environment activation, you can install packages without activating it:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If the `python` command is unavailable, install Python and select it as the interpreter in VS Code.

## Run

Start with the included sample image:

```powershell
python main.py
```

Use your own image by passing its path:

```powershell
python main.py "C:\path\to\your\picture.jpg"
```

If you have more than one camera, choose a device number:

```powershell
python main.py --camera 1
```

Press **Q** or **Esc** to close the application. Allow camera access if your operating system asks.

## Gesture controls

| Gesture | Result |
| --- | --- |
| Touch thumb and index fingertip on both hands | Activate control |
| Move hands apart | Zoom in |
| Move hands together | Zoom out |
| Move both pinched hands left, right, up, or down | Move the picture |
| Release either pinch | Lock the picture in place |

Keep both hands visible and use steady, even lighting. The on-screen **PINCH ACTIVE** message confirms that the gesture was recognized.

## How it works

1. OpenCV reads and mirrors frames from the webcam.
2. `cvzone` hand tracking identifies hand landmarks and hand centers.
3. The distance between the thumb and index fingertips is compared with palm width to recognize a pinch.
4. When both hands are pinched, the distance between hand centers controls zoom, and their midpoint controls the picture position.
5. OpenCV resizes the picture and overlays it on the live camera frame. Zoom changes are smoothed to reduce jitter.

## Troubleshooting

- **Webcam does not open:** Close other apps using the camera. Try another device with `python main.py --camera 1`.
- **Pinch is not recognized:** Keep both hands fully visible, touch thumb and index fingertips on both hands, and improve the lighting. Look for **PINCH ACTIVE** on screen.
- **Package installation fails:** Confirm that VS Code opened this project folder and that its selected Python interpreter matches the environment where packages were installed.
- **Image path fails:** Use a valid image path in quotes, such as `python main.py "C:\Users\YourName\Pictures\sample.jpg"`.

## Hand-gesture video player

The separate `video_player.py` program controls a local video with one hand. Hold the gesture briefly for it to register:

| Gesture | Result |
| --- | --- |
| Raise index and middle fingers (2 fingers) | Play |
| Raise all 5 fingers | Pause |

Run it with a video file:

```powershell
python video_player.py "C:\path\to\your\video.mp4"
```

Choose another webcam if needed:

```powershell
python video_player.py "C:\path\to\your\video.mp4" --camera 1
```

The video plays at its recorded frame rate and loops when it reaches the end. Press **Q** or **Esc** to quit.

## Project scope

This is a learning demo for webcam input, hand landmarks, gesture recognition, image transformations, and local video control. It is not an industrial inspection or production-control system.

## Acknowledgements

Built with [OpenCV](https://opencv.org/), [cvzone](https://github.com/cvzone/cvzone), and [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/guide).

