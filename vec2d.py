from PyQt5.QtCore import QPoint

class Vec2D:
    """if point is not None, it will be used for x and y"""
    def __init__(self, x=0, y=0, point:QPoint = None):
        if point:
            self.x = point.x()
            self.y = point.y()
        else:
            self.x = x
            self.y = y
    
    def toQpoint(self) -> QPoint:
        return QPoint(int(self.x), int(self.y))

    def get_x(self) -> int:
        return self.x
    
    def get_y(self) -> int:
        return self.y

    def set_y(self, y:int):
        self.y = y

    def set_x(self, x:int):
        self.x = x

    def get_y_only(self):
        """Return Vec2D(0, y)"""
        return Vec2D(0, self.y)
    def get_x_only(self):
        """Return Vec2D(x, 0)"""
        return Vec2D(self.x, 0)
    
    def length(self) -> int:
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __add__(self, vec):
        return Vec2D(self.x + vec.get_x(), self.y + vec.get_y())

    def __sub__(self, vec):
        return Vec2D(self.x - vec.get_x(), self.y - vec.get_y())
    
    def __truediv__(self, x):
        return Vec2D(self.x / x, self.y / x)

    def __str__(self):
        return f"x: {self.x}, y: {self.y}"