""" 
Author: Sebastian Soukhaphanith 
Date: 10/8/2026
Description: Custom Stack and Queue search structures for BFS and DFS traversal
"""

class Queue():
    def __init__(self):
        self.items = []

    def add(self, item) -> None:
        """ "Enqueue" the item to the end of the queue """
        # Append new item to the back of the queue 
        self.items.append(item)

    def remove(self):
        """ Dequeue" the item from the queue and return it """
        if not self.is_empty():
            # Remove and return the first item in line (FIFO)
            return self.items.pop(0)
            
    def is_empty(self) -> bool:
        """ Returns whether or not the queue is empty """
        # Returns True if no items remain in the queue 
        return len(self.items) == 0

    

class Stack():
    def __init__(self):
        # Initiliaze an empty list to hold stack items 
        self.items = []

    def add(self, item) -> None:
        """ Push an item to the top of the stack """
        # Push new item onto the top of the stack 
        self.items.append(item)

    def remove(self):
        """ Pop an item from the stack and return it """
        if not self.is_empty():
        # Remove and return the most recently added item (FILO)
            return self.items.pop()

    def is_empty(self) -> bool:
        """ Returns whether or not the stack is empty """
        # Returns True if no items remain on the stack 
        return len(self.items) == 0