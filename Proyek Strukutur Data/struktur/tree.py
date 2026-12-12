
class TreeNode:
    def __init__(self, name):
        self.name = name
        self.children = []

    def add_child(self, child):
        self.children.append(child)


class BuildingTree:
    def __init__(self, root_name):
        self.root = TreeNode(root_name)

    def add_floor(self, floor_name):
        floor = TreeNode(floor_name)
        self.root.add_child(floor)
        return floor

    def add_room(self, floor, room_name):
        room = TreeNode(room_name)
        floor.add_child(room)

    def display(self, node=None, level=0):
        if node is None:
            node = self.root

        print("  " * level + "- " + node.name)

        for child in node.children:
            self.display(child, level + 1)
