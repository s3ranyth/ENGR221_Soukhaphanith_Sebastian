"""
Author: Sebastian Soukhaphanith
Date: 9/23/2026
Description: This module contains the GameData class, which manages the core state and logic
for the Antarctic Survival game. It tracks the game board grid, player location, score, food positions,
and enemy positions, while providing methods for neighbor cell retrieval, player movement, food spawning/eating, and enemy interactions.
"""

import random

from cell import Cell
from preferences import Preferences

class GameData:
    def __init__(self):
        # The current state of the board
        self.board = [[Cell(row, col) for col in range(Preferences.NUM_COLS)]
                                      for row in range(Preferences.NUM_ROWS)]

        # Whether or not the game is over
        self.gameover = False

        # The current cell containing the player
        self.player = self.board[0][0]    # Start at the top left
        self.player.become_player()

        # The number of empty cells on the board, accounting for the player cell
        self.num_empty_cells = Preferences.NUM_CELLS - 1

        # A list of cells containing food
        self.food = []
        # Number of food eaten
        self.score = 0

        # A list of cells containing enemies
        self.enemies = []


    #######################
    # Game Limits Methods #
    #######################

    def at_max_food(self) -> bool:
        """ Check whether we can add more food """
        return len(self.food) / self.num_empty_cells > Preferences.MAX_FOOD

    def at_max_enemies(self) -> bool:
        """ Check whether we can add more enemies """
        return len(self.enemies) / self.num_empty_cells > Preferences.MAX_ENEMIES

    def set_game_over(self) -> None:
        """ Turn on the game over flag """
        self.gameover = True


    ##############################
    # Neighbor Retrieval Methods #
    ##############################

    def get_west_neighbor(self, cell: Cell) -> Cell:
        """ Returns the cell immediately to the left of the given cell.
            If we are at the edge of the map, return None. """
        # Pseudocode:
        # 1. Check if the cell's column is greater than 0 (not on the left boundary).
        # 2. If this holds true, return the cell at board[cell.get_row()][cell.get_col() - 1].
        # 3. Otherwise, return None.
        if cell.get_col() > 0:
            return self.board[cell.get_row()][cell.get_col() - 1]
        return None

    def get_east_neighbor(self, cell: Cell) -> Cell:
        """ Returns the cell immediately to the right of the given cell.
            If we are at the edge of the map, return None. """
        # Pseudocode:
        # 1. Check if the cell's column is less than NUM_COLS - 1 (not on the right boundary).
        # 2. If this holds true, return the cell at board[cell.get_row()][cell.get_col() + 1].
        # 3. Otherwise, return None.
        if cell.get_col() < Preferences.NUM_COLS - 1:
            return self.board[cell.get_row()][cell.get_col() + 1]
        return None


    def get_north_neighbor(self, cell: Cell) -> Cell:
        """ Returns the cell immediately above the given cell.
            If we are at the edge of the map, return None. """
        # Pseudocode:
        # 1. Check if the cell's row is greater than 0 (not on the top boundary).
        # 2. If this holds true, return the cell at board[cell.get_row() - 1][cell.get_col()].
        # 3. Otherwise, return None.
        if cell.get_row() > 0:
            return self.board[cell.get_row() - 1][cell.get_col()]
        return None

    def get_south_neighbor(self, cell: Cell) -> Cell:
        """ Returns the cell immediately below the given cell.
            If we are at the edge of the map, return None. """
        # Pseudocode:
        # 1. Check if the cell's row is less than NUM_ROWS - 1 (not on the bottom boundary).
        # 2. If this holds true, return the cell at board[cell.get_row() + 1][cell.get_col()].
        # 3. Otherwise, return None.
        if cell.get_row() < Preferences.NUM_ROWS - 1:
            return self.board[cell.get_row() + 1][cell.get_col()]
        return None


    ###########################
    # Player Movement Methods #
    ###########################

    def move_player_right(self) -> None:
        """ Move the player one cell to the right if it is empty """
        # Pseudocode:
        # 1. Get the east neighbor of self.player.
        # 2. If the neighbor exists (is not None), move the player to that cell.
        target = self.get_east_neighbor(self.player)
        if target is not None:
            self.move_player_to_cell(target)


    def move_player_left(self) -> None:
        """ Move the player one cell to the left if it is empty """
        # Pseudocode:
        # 1. Get the west neighbor of self.player.
        # 2. If the neighbor exists (is not None), move the player to that cell.
        target = self.get_west_neighbor(self.player)
        if target is not None:
            self.move_player_to_cell(target)

    def move_player_up(self) -> None:
        """ Move the player one cell up if it is empty """
        # Pseudocode:
        # 1. Get the north neighbor of self.player.
        # 2. If the neighbor exists (is not None), move the player to that cell.
        target = self.get_north_neighbor(self.player)
        if target is not None:
            self.move_player_to_cell(target)

    def move_player_down(self) -> None:
        """ Move the player one cell down if it is empty """
        # Pseudocode:
        # 1. Get the south neighbor of self.player.
        # 2. If the neighbor exists (is not None), move the player to that cell.
        target = self.get_south_neighbor(self.player)
        if target is not None:
            self.move_player_to_cell(target)

    def move_player_to_cell(self, cell: Cell) -> None:
        """ Move the player to the given cell """

        # If there is food in this cell, eat it
        if cell.is_food():
            self.eat_food(cell)
            self.update_player_cell(cell)
        # If there is an enemy in this cell, game over!
        elif cell.is_enemy():
            self.player.become_empty()
            self.set_game_over()
        # Otherwise, update the player location
        else:
            self.update_player_cell(cell)

    def update_player_cell(self, new_cell: Cell) -> None:
        """ Move the player to the new cell """

        # Empty the cell the player just moved away from
        self.player.become_empty()
        # Update the player to the new cell
        self.player = new_cell
        # Change the new cell to be the player type
        self.player.become_player()


    ########################
    # Food Related Methods #
    ########################

    def add_food(self) -> None:
        """ Adds food to a random open spot on the board """
        # Pseudocode:
        # 1. Find a random row and column on the board.
        # 2. Access the target cell at self.board[row][col].
        # 3. If the cell is currently empty, make it a food cell, append it to self.food,
        #    and decrease the number of empty cells by 1.

        # Find a row on the board
        row = random.randrange(0, Preferences.NUM_ROWS)

        # Find a col on the board
        col = random.randrange(0, Preferences.NUM_COLS)
        target_cell = self.board[row][col]

        # Only add food to an empty cell
        if target_cell.is_empty():
            target_cell.become_food()
            self.food.append(target_cell)
            self.num_empty_cells -= 1


    def eat_food(self, cell: Cell) -> None:
        """ Behavior for when the player eats food """
        # Pseudocode:
        # 1. Increment the score by 1.
        # 2. If the cell is in self.food, remove it from the list.
        # 3. Change the cell type to empty and increase the number of empty cells by 1.
        self.score += 1
        if cell in self.food:
            self.food.remove(cell)
        cell.become_empty()
        self.num_empty_cells += 1


    ##########################
    # Enemy Movement Methods #
    ##########################

    def add_enemy(self) -> None:
        """ Adds an enemy to the bottom right corner of the board """
        # Pseudocode:
        # 1. Get the bottom-right cell at board[NUM_ROWS - 1][NUM_COLS - 1].
        # 2. If the cell contains the player, set gameover to True.
        # 3. Otherwise, if the cell is empty, set the cell as an enemy, add it to self.enemies,
        #    and decrease the number of empty cells by 1.
        target_cell = self.board[Preferences.NUM_ROWS - 1][Preferences.NUM_COLS - 1]
        if target_cell.is_player():
            self.set_game_over()
        elif target_cell.is_empty():
            target_cell.become_enemy()
            self.enemies.append(target_cell)
            self.num_empty_cells -= 1

    def move_enemy_to_cell(self, enemy_cell: Cell, cell: Cell, idx: int) -> None:
        """ Moves the enemy cell to a new location. idx is index of that enemy in the enemies list. """
        # Pseudocode:
        # 1. Check if the destination cell has the player -> if so, the game is over.
        # 2. Otherwise, if the destination is empty, update the current enemy cell to be empty,
        #    set the destination cell to be an enemy, and update self.enemies[idx] to be the new cell.
        if cell.is_player():
            enemy_cell.become_empty()
            self.set_game_over()
        elif cell.is_empty():
            enemy_cell.become_empty()
            cell.become_enemy()
            self.enemies[idx] = cell

    def move_enemy_left(self, idx: int) -> None:
        """ Move the enemy at index idx left one cell """
        # Pseudocode:
        # 1. Retrieve the enemy cell at self.enemies[idx].
        # 2. Find its west neighbor.
        # 3. If the neighbor exists, call move_enemy_to_cell.
        enemy_cell = self.enemies[idx]
        target = self.get_west_neighbor(enemy_cell)
        if target is not None:
            self.move_enemy_to_cell(enemy_cell, target, idx)

    def move_enemy_right(self, idx: int) -> None:
        """ Move the enemy at index idx right one cell """
        # Pseudocode:
        # 1. Retrieve the enemy cell at self.enemies[idx].
        # 2. Find its east neighbor.
        # 3. If the neighbor exists, call move_enemy_to_cell.
        enemy_cell = self.enemies[idx]
        target = self.get_east_neighbor(enemy_cell)
        if target is not None:
            self.move_enemy_to_cell(enemy_cell, target, idx)

    def move_enemy_up(self, idx: int) -> None:
        """ Move the enemy at index idx up one cell """
        # Pseudocode:
        # 1. Retrieve the enemy cell at self.enemies[idx].
        # 2. Find its north neighbor.
        # 3. If the neighbor exists, call move_enemy_to_cell.
        enemy_cell = self.enemies[idx]
        target = self.get_north_neighbor(enemy_cell)
        if target is not None:
            self.move_enemy_to_cell(enemy_cell, target, idx)

    def move_enemy_down(self, idx: int) -> None:
        """ Move the enemy at index idx down one cell """
        # Pseudocode:
        # 1. Retrieve the enemy cell at self.enemies[idx].
        # 2. Find its south neighbor.
        # 3. If the neighbor exists, call move_enemy_to_cell.
        enemy_cell = self.enemies[idx]
        target = self.get_south_neighbor(enemy_cell)
        if target is not None:
            self.move_enemy_to_cell(enemy_cell, target, idx)



if __name__ == "__main__":
    gd = GameData()

    # Test East Neighbor (Should print the Cell object at row, col 1)
    print("East neighbor: ", gd.get_east_neighbor(gd.player))

    # Test Moving Player Right
    gd.move_player_right()
    print("New player position column:", gd.player.get_col()) # Should print 1