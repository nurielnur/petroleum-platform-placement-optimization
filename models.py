from dataclasses import dataclass

class Well:
    _next_id = 0

    def __init__(self, x_coordinate : int, y_coordinate : int, recovery_rate : float = 1, colour : tuple = (255, 0, 0)) -> None:
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate
        self.recovery_rate = recovery_rate
        self.colour = colour
        self.well_id = Well._next_id
        Well._next_id += 1
        self.position = [self.x_coordinate, self.y_coordinate]

    def set_connected_platform_and_distance(self, platform_id, distance):
        self.connected_platform = platform_id
        self.distance_to_platform = round(distance, 2)

    def set_cost(self, pipe_cost):
        self.cost = self.distance_to_platform * pipe_cost

    def set_capacity(self, capacity):
        self.capacity = capacity

    @staticmethod
    def reset_id():
        Well._next_id = 0


class Platform:
    _next_id = 0

    def __init__(self, x_coordinate : int, y_coordinate : int, angle: int, colour : tuple) -> None:
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate
        self.angle = angle
        self.colour = colour
        self.platform_id = Platform._next_id
        Platform._next_id += 1
        self.position = [self.x_coordinate, self.y_coordinate]

    @staticmethod
    def reset_id():
        Platform._next_id = 0


@dataclass
class Area:
    height : int
    width : int
    colour : tuple
