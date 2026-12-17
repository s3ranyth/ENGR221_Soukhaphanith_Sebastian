"""speed_test.py - How much faster is the hash map than the list?

Times an exact-name lookup two ways:
  - hash map: registry.search_name(name)        (by_name dict)
  - list:     check every ship in all_ships      (one by one)

The real CSV only has a few dozen ships, so to see the difference at scale
the test makes numbered copies of the real ships ("Galactica #1234") until
the registry holds N ships. Run it from the project folder:  python speed_test.py
"""

import copy
import random
import time
from pathlib import Path

from registry import ShipRegistry
from ship import load_ships

SIZES = [100, 1_000, 10_000, 100_000]   # registry sizes to test
LOOKUPS = 2_000                         # random searches per test


def make_registry(real_ships, size):
    """A registry holding `size` ships: the real ones plus numbered copies."""
    registry = ShipRegistry()
    for i in range(size):
        ship = copy.copy(real_ships[i % len(real_ships)])
        ship.name = f"{ship.name} #{i}"          # every name stays unique
        registry.insert(ship)
    return registry


def list_search(ships, name):
    """Exact-name search without the hash map: check every ship."""
    for ship in ships:
        if ship.name == name:
            return ship
    return None


def time_per_lookup(search, names):
    """Average time of one search, in microseconds."""
    start = time.perf_counter()
    for name in names:
        search(name)
    return (time.perf_counter() - start) / len(names) * 1_000_000


if __name__ == "__main__":
    real_ships = load_ships(Path(__file__).parent / "ships.csv")
    print(f"{'Ships':>8} | {'Hash map (µs)':>14} | {'List (µs)':>10} | Speedup")
    print("-" * 52)
    for size in SIZES:
        registry = make_registry(real_ships, size)
        names = [random.choice(registry.all_ships).name for _ in range(LOOKUPS)]
        hash_time = time_per_lookup(registry.search_name, names)
        list_time = time_per_lookup(lambda n: list_search(registry.all_ships, n), names)
        print(f"{size:>8,} | {hash_time:>14.3f} | {list_time:>10.1f} | {list_time / hash_time:,.0f}x")