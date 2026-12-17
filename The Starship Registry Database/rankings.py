"""

rankings.py - Use a heap to find the k biggest ships by any stat.

Purpose: 
    Powers the "Top 10 biggest" button. Finds the k largest ships without 
    sorting the whole list, by keeping only the best k seen so far. 

What's in this file: 
    top_k(ships, get_value, k) - returns the k ships with the largest value, 
                                 biggest first. get_value picks the stat,
                                 e.g. lambda s: s.length_m

How it fits in the project: 
    gui.py calls top_k(registry.all_ships, lambda s: s.length_m, 10).
    Uses ship.py only for the test below. 

Data structures / Big-O (n  ships, k = how many to keep): 
    A min-heap that never holds more than k ships. Its smallest ship sits 
    on top, so when a bigger ship arrives, the smallest is thrown out. 
    Each push or pop costs O(log k), so the whole search is O(n log k).
    Sorting everything instead would be O(n log n). Ships with an 
    unknown value (None) are skipped. 

How to test: 
    Run "python rankings.py". It prints the 3 longest ships. 

"""

import heapq
from pathlib import Path

from ship import load_ships


def top_k(ships, get_value, k): 
    """Return the k ships with the largest value, biggest first."""
    heap = []                                         # start with an empty heap
    for i, ship in enumerate(ships):                  # look at every ship (i = its position)
        value = get_value(ship)                       # get its stat, e.g. length
        if value is None:                             # unknown stat? skip this ship 
            continue             
        heapq.heappush(heap, (-value, i, ship))       # negative puts biggest on top; i breaks ties
    results = []                                      # the ships we'll return
    while heap and len(results) < k:                  # until the heap is empty or we have k ships
        biggest = heapq.heappop(heap)                 # take the top item: (-value, i, ship)
        results.append(biggest[2])                    # keep just the chip (position 2)
    return results


# Test: run "python rankings.py"
if __name__ == "__main__":
    ships = load_ships(Path(__file__).parent / "ships.csv")
    for ship in top_k(ships, lambda s: s.length_m, 3):      # expect your 3 longest ships 
        print(f"{ship.name}: {ship.length_m:,} m") 