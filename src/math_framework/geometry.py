import math

from math_framework.tolerance import is_close, is_zero

class Point:
    """Represent a point in 2D Cartesian space."""

    def __init__(self, x: float, y: float) -> None:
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

    def distance_to(self, other: 'Point') -> float:
        """Calculate the Euclidean distance between two points."""
        dx = self.__x - other.x
        dy = self.__y - other.y
        return math.hypot(dx, dy)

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
        if r < 0 or is_zero(r):
            raise ValueError('Radius must be positive.')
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
        if p1 == p2:
            raise ValueError("Segment endpoints must be distinct points.")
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

class Line:
    """Represent a line in 2D Cartesian space by its equation: ax + by + c = 0."""

    def __init__(self, a: float, b: float, c: float):

        norm = math.sqrt(a * a + b * b)
        if is_zero(norm):
            raise ValueError("Line coefficients a and b cannot both be zero.")

        a, b, c = a / norm, b / norm, c / norm

        # Fix a canonical sign so (a, b, c) and (-a, -b, -c) store identically
        if (not is_zero(a) and a < 0) or (is_zero(a) and b < 0):
            a, b, c = -a, -b, -c

        self.__a = a
        self.__b = b
        self.__c = c

    @property
    def a(self) -> float:
        """Return the coefficient of x in the line equation."""
        return self.__a

    @property
    def b(self) -> float:
        """Return the coefficient of y in the line equation."""
        return self.__b

    @property
    def c(self) -> float:
        """Return the constant term in the line equation."""
        return self.__c

    def __eq__(self, value) -> bool:
        """Compare lines using the configured floating-point tolerance."""
        if isinstance(value, Line):
            return (is_close(self.__a, value.a) and
                    is_close(self.__b, value.b) and
                    is_close(self.__c, value.c))
        return NotImplemented

    def __repr__(self) -> str:
        """Return a readable representation of the line."""
        return f'Line({self.__a}, {self.__b}, {self.__c})'

    def __str__(self):
        """Return a human-readable representation of the line equation."""
        return f'{self.__a}x + {self.__b}y + {self.__c} = 0'

    @classmethod
    def from_points(cls, p1: Point, p2: Point) -> 'Line':
        """Create a line from two distinct points."""
        if p1 == p2:
            raise ValueError("Cannot create a line from two identical points.")

        a = p2.y - p1.y
        b = p1.x - p2.x
        c = -(a * p1.x + b * p1.y)

        return cls(a, b, c)

    @classmethod
    def from_segment(cls, segment: Segment) -> 'Line':
        """Create a line from a segment."""
        p1, p2 = segment.points
        return cls.from_points(p1, p2)

    def distance_to_point(self, point: Point) -> float:
        """Calculate the perpendicular distance from the line to a point."""
        return abs(self.__a * point.x + self.__b * point.y + self.__c)

    def intersection_with(self, other: 'Line') -> Point | None:
        """Calculate the intersection point of two lines, if it exists."""
        determinant = self.__a * other.b - other.a * self.__b

        if is_zero(determinant):
            return None  # Lines are parallel or coincident

        x = (other.b * -self.__c - self.__b * -other.c) / determinant
        y = (self.__a * -other.c - other.a * -self.__c) / determinant

        return Point(x, y)

    def is_parallel_to(self, other: 'Line') -> bool:
        """Determine if two lines are parallel."""
        return self.intersection_with(other) is None and other != self

    def is_perpendicular_to(self, other: 'Line') -> bool:
        """Determine if two lines are perpendicular."""
        return is_zero(self.__a * other.a + self.__b * other.b)

class Angle:
    """Represent an angle in 2D Cartesian space by its vertex and two points"""

    def __init__(self, p1: Point, vertex: Point, p2: Point) -> None:
        """Initialize an angle from two points and its vertex."""
        if vertex == p1 or vertex == p2:
            raise ValueError('All points must be distinct to define an angle.')
        self.__vertex = vertex
        self.__p1 = p1
        self.__p2 = p2

        m = self.measure
        if is_close(m, 0.0) or is_close(m, math.pi):
            raise ValueError("Degenerate angles (0 and 180 degrees) are not allowed.")

    @property
    def measure(self) -> float:
        """Return the angle measure in radians in (0, pi)."""
        ux, uy = self.__p1.x - self.__vertex.x, self.__p1.y - self.__vertex.y
        vx, vy = self.__p2.x - self.__vertex.x, self.__p2.y - self.__vertex.y
        dot = ux * vx + uy * vy
        cross = ux * vy - uy * vx
        return math.atan2(abs(cross), dot)

    @property
    def is_right_angle(self) -> bool:
        """Return True if the angle is a right angle (90 degrees)."""
        return is_close(self.measure, math.pi / 2)

    @property
    def is_obtuse_angle(self) -> bool:
        """Return True if the angle is strictly between 90 and 180 degrees."""
        m = self.measure
        return m > math.pi / 2 and not is_close(m, math.pi / 2)

    @property
    def is_acute_angle(self) -> bool:
        """Return True if the angle is strictly between 0 and 90 degrees."""
        m = self.measure
        return m < math.pi / 2 and not is_close(m, math.pi / 2)


    def __eq__(self, value: 'Angle') -> bool:
        """Compare angles by their values"""
        if isinstance(value, Angle):
            return is_close(self.measure, value.measure)
        return NotImplemented

    @property
    def p1(self) -> Point:
        """Return the first point defining the angle."""
        return self.__p1

    @property
    def vertex(self) -> Point:
        """Return the vertex of the angle."""
        return self.__vertex

    @property
    def p2(self) -> Point:
        """Return the second point defining the angle."""
        return self.__p2


class Triangle:
    """Represent a non-degenerate triangle defined by three points."""

    def __init__(self, p1: Point, p2: Point, p3: Point) -> None:
        """Initialize a triangle from three non-collinear vertices."""
        try:
            a1 = Angle(p2, p1, p3)
            a2 = Angle(p1, p2, p3)
            a3 = Angle(p1, p3, p2)
        except ValueError as err:
            raise ValueError(
                "Vertices must be distinct and non-collinear."
            ) from err

        self.__p1, self.__p2, self.__p3 = p1, p2, p3
        self.__angles = (a1, a2, a3)

    @property
    def vertices(self) -> tuple[Point, Point, Point]:
        """Return the vertices of the triangle."""
        return self.__p1, self.__p2, self.__p3

    @property
    def angles(self) -> tuple[Angle, Angle, Angle]:
        """Return the angles of the triangle."""
        return self.__angles

    @property
    def sides(self) -> tuple[Segment, Segment, Segment]:
        """Return the sides of the triangle as segments."""
        return (
            Segment(self.__p1, self.__p2),
            Segment(self.__p2, self.__p3),
            Segment(self.__p3, self.__p1),
        )

    @property
    def perimeter(self) -> float:
        """Return the perimeter of the triangle."""
        return sum(side.length for side in self.sides)

    @property
    def area(self) -> float:
        """Return the area of the triangle using Heron's formula."""
        a, b, c = (side.length for side in self.sides)
        s = (a + b + c) / 2
        return math.sqrt(s * (s - a) * (s - b) * (s - c))

    @property
    def is_equilateral(self) -> bool:
        """Return True if the triangle is equilateral."""
        a, b, c = (side.length for side in self.sides)
        return is_close(a, b) and is_close(b, c) and is_close(a, c)

    @property
    def is_isosceles(self) -> bool:
        """Return True if the triangle is isosceles."""
        a, b, c = (side.length for side in self.sides)
        return is_close(a, b) or is_close(b, c) or is_close(a, c)

    def is_congruent(self, other: 'Triangle') -> bool:
        """Compare side lengths independent of position and vertex ordering."""
        self_sides = sorted(side.length for side in self.sides)
        other_sides = sorted(side.length for side in other.sides)
        return all(
            is_close(first, second)
            for first, second in zip(self_sides, other_sides)
        )

    def __eq__(self, value: object) -> bool:
        """Return True if both triangles share the same vertices in any order."""
        if not isinstance(value, Triangle):
            return NotImplemented
        return all(
            any(p == q for q in value.vertices)
            for p in self.vertices
        )
