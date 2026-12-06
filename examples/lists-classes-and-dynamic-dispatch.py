class Vector(object):
    items: [int] = None

    size: int = 0

    def __init__(self: Vector):
        self.items = [0]

    def append(self: Vector, item: int):
        if self.size == self.capacity():
            self.increase_capacity()

        self.items[self.size] = item

        self.size = self.size + 1

    def capacity(self: Vector) -> int:
        return len(self.items)

    def increase_capacity(self: Vector) -> int:
        self.items = self.items + [0]

        return self.capacity()


class DoublingVector(Vector):
    doubling_limit: int = 16

    def increase_capacity(self: DoublingVector) -> int:
        if self.capacity() <= self.doubling_limit // 2:
            self.items = self.items + self.items
        else:
            self.items = self.items + [0]

        return self.capacity()


number: int = 0

vector: Vector = None

vector = DoublingVector()

for number in [2, 4, 6, 8, 10, 12]:
    vector.append(number)

    print(vector.capacity())
