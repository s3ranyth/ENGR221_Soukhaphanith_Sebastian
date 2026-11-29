""" Defines the Treenode class, a general tree node used to represent the school of Engineering
faculty structure. Each node stores a name, a node type (School, Program, or Faculty), optional data
(such as a Professor object), a reference to its parent, and a list of children. The class supports adding
and removing children, checking whether a node is a leaf, finding a node's depth and height,
searching the tree by name, and printing the tree with indentation. """

from enum import Enum


class TreeNode:
    def __init__(self, name, node_type, data=None):
        self.name = name
        self.node_type = node_type
        self.data = data
        self.parent = None
        self.children = []


    def add_child(self, child) -> None:
        """ Add a child node set parent """
        self.children.append(child)
        child.parent = self


    def remove_child(self, child) -> None:
        """ Remove a child nodeif it exists """
        if child in self.children:
            self.children.remove(child)
            child.parent = None


    def is_leaf(self) -> bool:
        """ Return true if node doesn't have children """
        return len(self.children) == 0


    def depth(self) -> int:
        """ Return to the number of edges from the root to this node """
        if self.parent is None: 
            return 0
        else:
            return 1 + self.parent.depth()


    def height(self) -> int:
        """ Return the longest distance from this node to leaf """
        if self.is_leaf():
            return 0
        else:
            return 1 + max(child.height() for child in self.children)


    def find(self, name):
        """ Search tree for node with given name. """
        if self.name == name: 
            return self
        for child in self.children:
            result = child.find(name)
            if result is not None: 
                return result
        return None


    def print_tree(self, indent=0):
        """ Prints the tree with indentation. """
        print("    " * indent + str(self))

        for child in self.children:
            child.print_tree(indent + 1)


    def __str__(self):
        return self.name
    

    class NodeType(Enum):
        SCHOOL = "School"
        PROGRAM = "Program"
        FACULTY = "Faculty"

        @classmethod
        def init_from_str(cls, node_type):
            return cls[node_type.strip().upper()]

if __name__ == "__main__":
    root = TreeNode("Engineering", TreeNode.NodeType.SCHOOL)

    comp_e = TreeNode("CompE", TreeNode.NodeType.PROGRAM)
    root.add_child(comp_e)

    ee = TreeNode("EE", TreeNode.NodeType.PROGRAM)
    root.add_child(ee)

    kubota = TreeNode("Kubota", TreeNode.NodeType.FACULTY)
    comp_e.add_child(kubota)

    qin = TreeNode("Qin", TreeNode.NodeType.FACULTY)
    comp_e.add_child(qin)

    root.print_tree()