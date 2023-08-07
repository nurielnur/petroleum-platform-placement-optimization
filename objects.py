from dataclasses import dataclass


@dataclass
class Reservoir:
    x_coordinate : int
    y_coordinate : int
    capacity : int
    recovery_rate : float = 1
    colour : tuple = (0, 0, 255)

@dataclass
class Platform:
    x_coordinate : int
    y_coordinate : int
    angle : int
    colour : tuple


@dataclass
class Area:
    height : int
    width : int
    colour : tuple
