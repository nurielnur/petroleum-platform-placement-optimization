from dataclasses import dataclass



class Reservoir:
    reservoir_id = 0
    def __init__(self, x_coordinate : int, y_coordinate : int, recovery_rate : float = 1, colour : tuple = (255, 0, 0)) -> None:
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate
        # self.capacity = capacity
        self.recovery_rate = recovery_rate
        self.colour = colour
        self.reservoir_id = Reservoir.reservoir_id
        self.increment_id()
        self.center = [self.x_coordinate, self.y_coordinate]
        # self.connected_platform = None
        # self.distance_to_platform = None
    
    def set_connected_platform_and_distance(self, platform_id, distance):
        self.connected_platform = platform_id
        self.distance_to_platform = round(distance, 2)

    def set_cost(self, pipe_cost):
        self.cost = self.distance_to_platform * pipe_cost
    
    def set_reservoir_capacity(self, capacity):
        self.capacity = capacity

    def increment_id(self):
        Reservoir.reservoir_id += 1

    def reset_id():
        Reservoir.reservoir_id = 0
    

class Platform:
    platform_id = 0
    def __init__(self, x_coordinate : int, y_coordinate : int, angle: int, colour : tuple) -> None:
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate 
        self.angle = angle
        self.colour = colour
        self.platform_id = Platform.platform_id
        self.increment_id()
        self.center = [self.x_coordinate, self.y_coordinate]
    
    def increment_id(self):
        Platform.platform_id += 1
    
    def reset_id():
        Platform.platform_id = 0
    
    # @property
    # def center(self):
    #     return [self.x_coordinate, self.y_coordinate]

@dataclass
class Area:
    height : int
    width : int
    colour : tuple
