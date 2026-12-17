"""

ship.py - The Ship class and CSV loader. 

Purpose: 
    Turns the raw rows of ships.csv into clean Ship objects. The CSV is written by hand from fan wikis, so it is messy: cells can be blank,
    numbers can contain commas ("1,600"), and weapons are written as text ("Ion cannons (60); Missiles(40)"). This file essentially cleans all of that once, 
    so every other file can work with simple and consistent objects. 

What is in this file: 
    to_number(text)     - turns "1,600" into 1600 into 1600, and a blank cell into None
    parse_weapons(text) - turns "Name (count); Name (count)" into a dict 
    Ship                - one starship and its 14 attributes
        from_row(row)   - builds a Ship from one CSV row 
        total_weapons() - adds up every weapon count 
        profile()       - a plain-text summary (used by test below; the GUI draws its own profile page)
    
    load_ships(path)    - reads the entire CSV and returns a list of Ships 

How it fits in this project: 
    ships.csv -> ship.py -> registry.py (list, hash maps, tree)
                         - > rankings.py (heap) -> gui.py
    Every data structure in the project stores Ship objects, so this file is the foundation for everything else.
    It does not import any other project file. 

Data structure / Big-O: 
    Each Ship keeps its weapons in a dictionary ({weapon: count}).
    load_ships reads the file once, in O(n) for n ships. 

How to test: 
    Run "python.py". It loads ship.csv and prints every ship's 
    profile, which shows that the loader and parsing work. 

"""
import csv


def to_number(text): 
    """Turn a CSV cell into a number, or none if the cell is blank. 
    
    Many ships are missing some stats, so blank cells are normal.
    """
    text = text.strip().replace(",", "")
    if text == "":
        return None
    return float(text) if "." in text else int(text)

def parse_weapons(text): 
    """Turn 'Ion canonns (60); Missiles (40)' into {'Ion cannons': 60, 'Missiles': 40}.
    Also accepts the 'name:count' style."""
    weapons = {}
    for part in text.split(";"):
        part = part.strip()
        if ":" in part: 
            kind, count = part.split(":", 1)
        elif part.endswith(")") and "(" in part:
            kind, count = part[:-1].rsplit("(", 1)
        else:
            continue
        count = count.replace(",", "").strip()
        if count.isdigit():
            weapons[kind.strip()] = int(count)
    return weapons

class Ship: 
    """One starship and all of its attributes."""

    def __init__(self, name, family, franchise, affiliation, role, ship_class="",
                  length_m=None, crew=None, weapons=None, manufacturer="", built_at="",
                  appearances="", bio="", notes="", image_url=""):
        self.name = name                 # e.g. "USS Enterprise (NCC-1701-D)"
        self.family = family             # the shared name, e.g. "Enterprise"
        self.franchise = franchise       # e.g. "Star Trek"
        self.affiliation = affiliation
        self.role = role                 # e.g. "Main battleship", "Battlestar"
        self.length_m = length_m         # number or None 
        self.crew = crew                 # number or None
        self.weapons = weapons or {}     # {category: count}
        self.manufacturer = manufacturer
        self.built_at = built_at
        self.appearances = appearances 
        self.bio = bio 
        self.notes = notes               # e.g. where Legends differs from canon 
        self.image_url = image_url

    @classmethod 
    def from_row(cls, row): 
        """Build a ship from one frow of the CSV file (a dictionary)."""
        return cls(
            name=row["name"].strip(),
            family=row["family"].strip(),
            franchise=row["franchise"].strip(),
            affiliation=row["affiliation"].strip(),
            role=row["role"].strip(),
            length_m=to_number(row["length_m"]),
            crew=to_number(row["crew"]),
            weapons=parse_weapons(row["weapons"]),
            manufacturer=row["manufacturer"].strip(),
            built_at=row["built_at"].strip(),
            appearances=row["appearances"].strip(),
            bio=row["bio"].strip(),
            notes=row["notes"].strip(),
            image_url=row["image_url"].strip(),
        )

    def total_weapons(self):
        """Total number of weapons across all categories."""
        return sum(self.weapons.values())

    def profile(self):
        """A multi-line summary for the ship's profile screen."""
        def show(value, unit=""): 
            return "unknown" if value is None else f"{value:,}{unit}"
            

        lines = [
            self.name,
            f"  Franchise: {self.franchise}   Affiliation: {self.affiliation}",
            f"  Role: {self.role}   Family: {self.family}",
            f"  Length: {show(self.length_m, ' m')}   Crew: {show(self.crew)}",
        ]
        if self.weapons:
            listed = ", ".join(f"{kind} x{n}" for kind, n in self.weapons.items())
            lines.append(f"  Weapons: {listed}")
        if self.bio: 
            lines.append(f"  Bio: {self.bio}")
        if self.notes: 
            lines.append("  Notes:")
            for note in self.notes.splitlines():
                lines.append(f"    - {note.strip()}")
        return "\n".join(lines)
    
    def __repr__(self):
        return f"Ship({self.name!r}, {self.franchise!r})"


def load_ships(path):
    """Read the CSV file and return a list of Ship objects."""
    with open(path, newline="", encoding="utf-8") as f: 
        return [Ship.from_row(row) for row in csv.DictReader(f)
                if (row.get("name") or "").strip()]     # skip blank rows 


# Running this file directly is a quick test to ensure that the loader works. 
if __name__ == "__main__":
    from pathlib import Path
    ships = load_ships(Path(__file__).parent / "ships.csv")
    print(f"Loaded {len(ships)} ships\n")
    for ship in ships: 
        print(ship.profile())
        print()