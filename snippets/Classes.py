
"""
CLASSES & OOP BASICS
"""

# ================================================================
# Creating a class
# ================================================================
class Person:
    species = "human"              # class attribute (shared)

    def __init__(self, name, age): # constructor
        self.name = name           # instance attribute
        self.age = age

    def greet(self):               # instance method
        return f"Hello, I'm {self.name}"


# ================================================================
# Creating an object (instance)
# ================================================================
p = Person("Alice", 20)
p.name
p.greet()


# ================================================================
# Class vs instance attributes
# ================================================================
Person.species        # accessed via class
p.species             # instance can access class attributes
p.name                # instance attribute, unique for each object


# ================================================================
# Methods
# ================================================================
class Example:
    def method(self):     # instance method (most common)
        return "instance"

    @classmethod
    def cmethod(cls):     # class method
        return "class"

    @staticmethod
    def smethod():        # static method (no access to class/instance)
        return "static"


# ================================================================
# Inheritance
# ================================================================
class Animal:
    def speak(self):
        return "?"

class Dog(Animal):        # Dog inherits from Animal
    def speak(self):
        return "Woof!"    # override method


d = Dog()
d.speak()                 # "Woof!"


# ================================================================
# super() — call parent methods
# ================================================================
class A:
    def say(self):
        return "A"

class B(A):
    def say(self):
        return "B" + super().say()

B().say()                 # "BA"


# ================================================================
# __str__ and __repr__
# ================================================================
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def __str__(self):
        return f"({self.x}, {self.y})"

# repr() → developer-friendly
# str() → user-friendly


# ================================================================
# Operator overloading
# ================================================================
class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __add__(self, other):      # v1 + v2
        return Vector(self.x + other.x, self.y + other.y)


# ================================================================
# @property — computed attributes and validating setters
# ================================================================
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius     # goes through the setter below

    @property
    def celsius(self):             # read: t.celsius
        return self._celsius

    @celsius.setter
    def celsius(self, value):      # write: t.celsius = 25
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self):          # read-only (no setter)
        return self._celsius * 9 / 5 + 32


t = Temperature(25)
t.fahrenheit              # 77.0
t.celsius = 30
t.fahrenheit              # 86.0

try:
    t.celsius = -300
except ValueError as e:
    print("Error:", e)    # Error: below absolute zero


# ================================================================
# @dataclass — classes that mainly hold data
# ================================================================
from dataclasses import dataclass, field, asdict

@dataclass
class Item:
    name: str
    price: float = 0.0                        # default value
    tags: list = field(default_factory=list)  # mutable default -> factory

i = Item("pen", 2.5)
i                         # Item(name='pen', price=2.5, tags=[])
i == Item("pen", 2.5)     # True  (__eq__ generated)
asdict(i)                 # {'name': 'pen', 'price': 2.5, 'tags': []}


@dataclass(frozen=True)   # immutable + hashable
class Coord:
    lat: float
    lon: float

c = Coord(52.2, 21.0)
try:
    c.lat = 0
except AttributeError as e:               # FrozenInstanceError subclasses AttributeError
    print("frozen:", type(e).__name__)    # frozen: FrozenInstanceError
{c: "Warsaw"}[Coord(52.2, 21.0)]          # "Warsaw"


@dataclass(order=True)    # generates <, <=, >, >= (compares fields in order)
class Version:
    major: int
    minor: int

sorted([Version(1, 4), Version(0, 9), Version(1, 0)])
# [Version(major=0, minor=9), Version(major=1, minor=0), Version(major=1, minor=4)]
Version(1, 4) > Version(1, 0)             # True


# ================================================================
# Comparisons — __eq__, __lt__ + functools.total_ordering
# ================================================================
from functools import total_ordering

@total_ordering           # fills in <=, >, >= from __eq__ and __lt__
class Money:
    def __init__(self, amount):
        self.amount = amount

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount < other.amount

Money(5) == Money(5)      # True
Money(3) < Money(5)       # True
Money(7) >= Money(5)      # True  (generated by total_ordering)
max([Money(3), Money(9), Money(1)]).amount   # 9


# ================================================================
# Container protocol — __len__, __getitem__, __contains__, __iter__
# ================================================================
class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)

    def __len__(self):             # len(p)
        return len(self._songs)

    def __getitem__(self, index):  # p[0], p[1:3]
        return self._songs[index]

    def __contains__(self, song):  # "x" in p
        return song in self._songs

    def __iter__(self):            # for s in p
        return iter(self._songs)

p = Playlist(["intro", "verse", "chorus"])
len(p)                    # 3
p[0]                      # "intro"
p[-2:]                    # ['verse', 'chorus']
"verse" in p              # True
list(p)                   # ['intro', 'verse', 'chorus']


# ================================================================
# Abstract base classes — abc.ABC / @abstractmethod
# ================================================================
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):                # subclasses MUST implement this
        ...

    def describe(self):            # normal method, inherited
        return f"{type(self).__name__} with area {self.area()}"

class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

Square(3).describe()      # "Square with area 9"

try:
    Shape()               # cannot instantiate an abstract class
except TypeError as e:
    print("TypeError:", e)


# ================================================================
# Class-based context manager — __enter__ / __exit__
# ================================================================
import time

class Timer:
    def __enter__(self):           # runs at the start of "with"
        self.start = time.perf_counter()
        return self                # bound to the name after "as"

    def __exit__(self, exc_type, exc, tb):   # runs at the end, even on error
        self.elapsed = time.perf_counter() - self.start
        return False               # False -> exceptions are NOT swallowed

with Timer() as timer:
    total = sum(range(100_000))

print(f"took {timer.elapsed:.4f} s")


# ================================================================
# Introspection — isinstance, issubclass, getattr, hasattr, setattr
# ================================================================
class Animal:
    pass

class Cat(Animal):
    sound = "meow"

kitty = Cat()
isinstance(kitty, Cat)            # True
isinstance(kitty, Animal)         # True  (works with parents too)
isinstance(3, (int, float))       # True  (tuple = any of these)
issubclass(Cat, Animal)           # True

hasattr(kitty, "sound")           # True
getattr(kitty, "sound")           # "meow"
getattr(kitty, "legs", 4)         # 4  (default when attribute is missing)
setattr(kitty, "name", "Tom")     # same as kitty.name = "Tom"
kitty.name                        # "Tom"
