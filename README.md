# Shooter Game

A 2D shooter game built with Python and Pygame. You control a soldier, move around the map, aim with your mouse, and fight enemies across three levels. Each level gets more challenging, so you need to manage your movement, weapon choice, and health carefully.

This project started as a way to practise Python and game development while working with classes, sprites, collision detection, events, and game loops.

## Features

- **Three levels:** Each level has a different number of enemies, health, movement speed, and shooting behaviour.
- **Two weapons:** Switch between a pistol and an assault rifle, each with its own damage and firing rate.
- **Mouse aiming:** The soldier rotates towards the mouse pointer.
- **Enemy AI:** Enemies move around the map, avoid obstacles, and shoot towards the player.
- **Health system:** Your health decreases when enemy bullets or enemies hit you.
- **Shield ability:** A protective shield becomes available when you reach Level 3. Hold the right mouse button to use it.
- **Obstacles:** A text-based map determines where obstacles appear.
- **HUD:** Displays your health, current level, remaining enemies, weapon information, and the Level 3 timer.
- **Audio:** Includes weapon sounds, hit effects, shield and level-transition sounds, plus background music.

## Controls

| Control | Action |
| --- | --- |
| `W` | Move up |
| `A` | Move left |
| `S` | Move down |
| `D` | Move right |
| Mouse movement | Aim |
| Left mouse button | Shoot |
| `F` | Switch weapon |
| Right mouse button | Activate shield (after unlocking) |
| `Enter` | Continue to the next level or start Level 3 |

## Requirements

- Python 3
- Pygame

Install Pygame with:

```bash
python -m pip install pygame
```

## Getting Started

1. Clone the repository:

   ```bash
   git clone <your-repository-url>
   ```

2. Move into the project folder:

   ```bash
   cd <your-project-folder>
   ```

3. Install the dependency:

   ```bash
   python -m pip install pygame
   ```

4. Run the Python file containing the game:

   ```bash
   python main.py
   ```

   If your Python file has a different name, replace `main.py` with that filename.

## Project Files

Keep the game code and its required assets together. The asset loader checks the project folder and its `assets` folder, while the game images are referenced from the `serene` directory.

A typical layout for the paths used by the code is:

```text
project-folder/
│
├── main.py
├── gamegrid.txt
│
└── serene/
    ├── soldier.png
    ├── enemy.png
    ├── bullet1.png
    ├── bullet2.png
    ├── obstacles.png
    └── Background.png
```

The audio files are optional: the game can continue without them, although the sound effects and background music will not be available. The code looks for these filenames:

```text
pistol.mp3
assault_riffle.mp3
gun_hit.wav   (or gun_hit.mp3)
shield.mp3
transition.mp3
background.mp3
```

Place audio files in the project folder or in an `assets` folder so the asset loader can find them.

`gamegrid.txt` is used to build the obstacle layout. Each `x` represents an obstacle, and other characters are treated as empty spaces. The grid is positioned using the grid settings near the top of the Python file.

## Levels

The game uses a configuration dictionary, so level settings can be adjusted in one place.

| Setting | Level 1 | Level 2 | Level 3 |
| --- | ---: | ---: | ---: |
| Enemies | 3 | 5 | 8 |
| Enemy health | 50 | 75 | 100 |
| Enemy speed | 120 | 180 | 240 |
| Enemy bullet speed | 300 | 350 | 400 |
| Time limit | No limit | No limit | 120 seconds |

Level 3 also introduces the shield ability and a time limit. You need to eliminate the enemies before the timer runs out.

## Weapons

| Weapon | Damage | Bullet speed | Firing delay |
| --- | ---: | ---: | ---: |
| Pistol | 25 HP | 600 | 0.35 seconds |
| Assault Rifle | 10 HP | 800 | 0.12 seconds |

The pistol deals more damage per hit, while the assault rifle fires more frequently. You can switch between them with `F`.

## A Few Notes

- Make sure the image and audio filenames match the names used in the code. Filenames are case-sensitive on Linux.
- Keep `gamegrid.txt` in the same folder as the main Python file.
- The game uses a 1280 × 720 window and targets 60 FPS.
- If an audio file is missing or cannot be loaded, the game prints a message and continues without that sound.

## Built With

- Python
- Pygame

---

Thanks for checking out the project. Feel free to explore the code, adjust the level settings, or add new features.