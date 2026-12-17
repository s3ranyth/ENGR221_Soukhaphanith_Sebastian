"""

registry.py - The ship database: stores every ship and finds them fast. 

Purpose: 
    Keeps every Ship in several data structures simultaneously, each chosen for 
    one kind of search. Exact-name lookups are instant, partial searches still work, and
    the browse tree stays in sync with everything else. 

What's in this file: 
    ShipRegistry          - the database itself
        insert(ship)      - adds a ship to every structure
        delete(name)      - removes a ship from every structure
        search_name()     - exact name lookup
        search_family()   - every variant in a family (e.g. all Enterprises)
        search_role()     - every ship with a role (e.g. Capital ship, Flagship, Star Dreadnought)
        search_partial()  - names containing some text, any capitalization
    build_registry(path)  - loads ships.csv and inserts every ship

How it fits in the project: 
    ship.py (loads_ships) -> registry.py -> gui.py
    Uses tree.py for browse the tree. gui.py talks to the ships through this file. 

Data structures / Big-O (n = number of ships): 
    all_ships   (list)
    by_name     (hash map)
    by_family   (hash map)
    by_role     (hasp map)
    tree        (ShipTree)
    
    insert is O(1). delete is O(n), because removing from a list has to search it. 
    Partial search stays a list because a hash map only works with the exact key. 

How to test: 
    Run "python.registry.py". It builds the registry from ships.csv and checks 
    insert, every search, and delete.

"""

from pathlib import Path
from ship import load_ships
from tree import ShipTree


class ShipRegistry: 
    def __init__(self): 
        self.all_ships = []      # list: every ship (partial_name search)
        self.by_name = {}        # hash map: exact name -> Ship 
        self.by_family = {}      # hash map: family -> list of Ships (variants)
        self.by_role = {}        # hash map: role -> list of Ships 
        self.tree = ShipTree()   # NEW: tree for browsing  

    def insert(self, ship): 
        """Add one ship to every structure."""
        self.all_ships.append(ship)
        self.by_name[ship.name] = ship
        if ship.family not in self.by_family:
            self.by_family[ship.family] = []
        self.by_family[ship.family].append(ship)
        if ship.role not in self.by_role: 
            self.by_role[ship.role] = []
        self.by_role[ship.role].append(ship)
        self.tree.add(ship)      # NEW: also place it in the tree 

    def search_name(self, name): 
        """Return the Ship with this exact name, or None."""
        return self.by_name.get(name)

    def search_family(self, family): 
        """ Return every variant in a family, e.g. all Enterprises."""
        return self.by_family.get(family, [])

    def search_role(self, role): 
        """Return every ship with this role."""
        return self.by_role.get(role, [])

    def search_partial(self, text): 
        """Return ships whose name contains the text (any capitalization)."""
        results = []                                  # 1. start with an empty list
        for ship in self.all_ships:                   # 2. look at every ship, one by one
            if text.lower() in ship.name.lower():     # 3. does the name contain the text? 
                results.append(ship)                  # 4. if yes, keep it 
        return results                                # hand back everything we kept 

    def delete(self, name):
        "Remove a ship from every structure. Return True if it existed."
        ship = self.search_name(name)
        if ship is None: 
            return False                       # not in the registry 

        self.all_ships.remove(ship)
        del self.by_name[ship.name]
        self.by_family[ship.family].remove(ship)
        if not self.by_family[ship.family]:    # family list is now empty?   
            del self.by_family[ship.family]
        self.by_role[ship.role].remove(ship)   # 1. take the ship out of its role's list
        if not self.by_role[ship.role]:        # 2. is that role's list now empty? 
            del self.by_role[ship.role]        # 3. if so, remove the empty role entirely 
        self.tree.remove(ship)                 # NEW: also take it out of the tree 

        return True 

        
def build_registry(path): 
    """Load the CSV  and insert every ship."""
    registry = ShipRegistry()
    for ship in load_ships(path):
        registry.insert(ship)
    return registry 


# Test: run "python registry.py" to check your work. 
if __name__ == "__main__": 
    reg = build_registry(Path(__file__).parent / "ships.csv")
    print(len(reg.all_ships))                       # expect 10
    print(reg.search_name("Galactica"))             # expect Ship('Galactica', ...)
    print(len(reg.search_family("Enterprise")))     # expect 3 
    print(len(reg.search_role("Explorer")))         # expect 2 
    print(reg.search_partial("star destroyer"))     # expect the 2 Imperial classes 
    print(reg.delete("Chimaera"))
    print(len(reg.search_family("Star Destroyer"))) # expect 2 
    print(reg.delete("Chimaera"))                   # expect False 
