# Lab 2: Antartic Survival 

## Overview 
This project implements a Pygame-based grid game called Antarctic Survival. The player controls a penguin navigating the grid to eat finish (food) while avoiding seas (enemies).

## File Descriptions 
* **`gameData.py`**: Contains the core game logic, board state, player movement, food generation/eating mechanics, and enemy interactions.
* **`part1.txt`**: Written responses to the conceptual background questions for Lab 2.
* **`controller.py`**: Manages event handling, user keyboard inputs, and game updates.
* **`boardDisplay.py`**: Handles rendering the grid layout, sprites, and score display.
* **`cell.py`**: Represents individual board cells and their active states (empty, player, food, enemy).
* **`preferences.py`**: Stores constant configurations such as board dimensions and movement limits.

## Changes Made
* Implemented written Q&A responses in `part1.txt`.
* Added step-by-step pseudocode comments for all required helper, movement, food, and enemy functions.
* Fully implemented neighbor retrieval, player directional movement, food spawning/eating, and enemy movement logic inside `gameData.py`.

## How to Run
Run the controller script using your terminal:
```bash
python controller.py