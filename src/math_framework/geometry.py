import math

from math_framework.tolerance import is_close

class Point:
    """Represent a point in 2D Cartesian space."""

    def __init__(self, x: float, y: float) -> None:
        """Initialize the point with its coordinates."""
        self.__x = x
        self.__y = y

    @property
    def x(self) -> float:
        """Return the coordinate value on the horizontal axis."""
        return self.__x

    @property
    def y(self) -> float:
        """Return the coordinate value on the vertical axis."""
        return self.__y

    def __eq__(self, value) -> bool:
        """Compare points using the configured floating-point tolerance."""
        if isinstance(value, Point):
            return is_close(self.__x, value.x) and is_close(self.__y, value.y)
        return NotImplemented

    def __repr__(self) -> str:
        """Return a readable representation of the point."""
        return f'Point({self.__x}, {self.__y})'

class Circle:
    """Represent a circle in 2D Cartesian space by center point and radius."""

    def __init__(self, p: Point, r: float) -> None:
        """Initialize the circle with its center and radius."""
        self.__p = p
        self.__r = r

    @property
    def center(self) -> Point:
        """Return the center of the circle."""
        return self.__p

    @property
    def radius(self) -> float:
        """Return the radius of the circle."""
        return self.__r

    @property
    def circumference(self) -> float:
        """Return the circumference of the circle."""
        return 2 * math.pi * self.__r

    @property
    def area(self) -> float:
        """Return the area of the circle."""
        return math.pi * self.__r * self.__r

    def __eq__(self, value) -> bool:
        """Compare circles using the configured floating-point tolerance."""
        if isinstance(value, Circle):
            return value.center == self.__p and is_close(value.radius, self.__r)
        return NotImplemented

    def __repr__(self) -> str:
        """Return a readable representation of the circle."""
        return f'Circle({self.__p}, {self.__r})'

class Segment:
    """Represent a segment in 2D Cartesian space by its extremities."""

    def __init__(self, p1: Point, p2: Point) -> None:
        """Initialize the segment with its two endpoints."""
        if is_close(p1.x, p2.x) and p1.y > p2.y or p1.x > p2.x:
            p1, p2 = p2, p1

        self.__p1 = p1
        self.__p2 = p2


    @property
    def points(self) -> tuple[Point, Point]:
        """Return the points of the segment, ordered by x and y."""
        return self.__p1, self.__p2

    @property
    def length_squared(self) -> float:
        """Return the square of the length of the segment."""
        x1, x2 = self.__p1.x, self.__p2.x
        y1, y2 = self.__p1.y, self.__p2.y
        return (x1 - x2) ** 2 + (y1 - y2) ** 2

    @property
    def length(self) -> float:
        """Return the length of the segment."""
        return math.sqrt(self.length_squared)

    def __eq__(self, value) -> bool:
        """Compare endpoints using the configured floating-point tolerance."""
        if isinstance(value, Segment):
            return (self.__p1, self.__p2) == value.points
        return NotImplemented

    def __repr__(self) -> str:
        """Return a readable representation of the segment."""
        return f'Segment({self.__p1}, {self.__p2})'