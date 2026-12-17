"""

tree.py - A tree for browsing: All ships -> franchise -> family -> ship.

Purpose: 
    Organizes the ships into a hierarchy, the same way folders work on a computer. 
    This is what the browse panel on the left side of the app shows: open a franchise, 
    then a family, then pick a ship. 

What's in this file: 
    TreeNode             - one node: a label, a dict of its children, 
                           and a Ship (only on ship nodes at the bottom); folders 
                           have None)
    ShipTree             - the whole tree, starting at the "All ships" root 
        add(ship)        - creates any missing folders, then adds the ship 
        remove(ship)     - removes the ship and any folder left empty
        children_of()    - lists what's inside one folder, A to Z 
        traverse()       - visits every node recursively and retruns an 
                           indented outline

How it fits int the project: 
    registry.py calls add() on insert and remove() on delete, so the tree 
    always matches the hasp maps. gui.py copies the tree into the browse 
    panel (add_rows). Uses ship.py only for the test below.

Data structures / Big-O (n = number of ships)
    Each node keeps it children in a dictionary, so stepping down one 
    level is O(1). The tree is always 3 levels deep, so add and remove 
    are O(1). traverse visits every node once: O(n), plus sorting each 
    folder's children. 

How to test: 
    Run "python tree.py". It prints the full outline, browses a 
    few folders, removes Galactica, and check its empty folders are gone.

"""

from pathlib import Path 

from ship import load_ships 


class TreeNode: 
    """One 'folder' in the tree."""
    def __init__(self, label, ship=None): 
        self.label = label # text shown, e.g. "Star Wars"
        self.ship = ship   # the Ship object (only set on the bottom level)
        self.children = {} # label -> Treenode, one per folder/ship inside


class ShipTree: 
    """Groups ship into folders: All ships -> franchise -> family -> ship."""
    def __init__(self):
        self.root = TreeNode("All ships")  # the top folder

    def add(self, ship): 
        """ Place a ship at: root -> franchise -> family -> ship."""
        node = self.root                                      # 1. start at the top
        for label in (ship.franchise, ship.family):           # 2. go down two levels
            if label not in node.children:                    #    folder missing?
                node.children[label] = TreeNode(label)        #    create it 
            node = node.children[label]                       #    step down into it 
        node.children[ship.name] = TreeNode(ship.name, ship)  # 3. add the ship at the bottom 


    def remove(self, ship): 
        """Take a ship out, and clean up any folder left empty."""
        franchise = self.root.children[ship.franchise]        # find its franchise
        family = franchise.children[ship.family]              # find its family
        del family.children[ship.name]                        # remove the ship 
        if not family.children: 
            del franchise.children[ship.family]
        if not franchise.children: 
            del self.root.children[ship.franchise]

    def children_of(self, *path): 
        """Browse one level. () -> franchises, ("Star Wars,) -> families."""
        node = self.root 
        for label in path:                 # walk down the path you clicked
            node = node.children[label]
        return sorted(node.children)       # list what's inside, A to Z 

    def traverse(self, node=None, depth=0): 
        """Visit every node and return an indented outline (uses recursion)."""
        if node is None: 
            node = self.root                         # start at the top
        lines = ["    " * depth + node.label]        # this node, indented by depth 
        for label in sorted(node.children):          # for each child folder...
            lines += self.traverse(node.children[label], depth + 1)  # ...visit it too
        return lines


# Test: run "python tree.py"
if __name__ == "__main__":
    ships = load_ships(Path(__file__).parent / "ships.csv")
    tree = ShipTree()
    for ship in ships: 
       tree.add(ship)
    print("\n".join(tree.traverse()))                 # the full outline
    print(tree.children_of())                         # 5 franchises
    print(tree.children_of("Star Trek"))              # ['Enterprise']
    print(tree.children_of("Star Trek", "Enterprise"))  # every Enterprise ship 
    galactica = [s for s in ships if s.name == "Galactica"][0]
    tree.remove(galactica)
    print(tree.children_of())                         # 4 franchises (BSG gone) 