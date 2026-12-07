import numpy as np


def generate_random_wells(number_of_wells : int, lower_bound : int, upper_bound : int):
    well_coords = np.random.randint(lower_bound, upper_bound, (number_of_wells, 2))
    return well_coords


def generate_clustered_wells(number_of_wells : int, num_clusters : int, lower_bound : int = 0, upper_bound : int = 600):
    cluster_centers = np.random.randint(lower_bound + upper_bound*0.05, upper_bound*0.95, (num_clusters, 2))
    wells = []
    for num in range(number_of_wells):
        rnd = np.random.uniform(-0.1, 0.1, (2))
        ind = num % num_clusters
        margin = upper_bound * rnd

        new_well_point_x = int(min(cluster_centers[ind, 0] + margin[0], upper_bound))
        new_well_point_y = int(min(cluster_centers[ind, 1] + margin[1], upper_bound))
        wells.append([new_well_point_x, new_well_point_y])

    wells = np.array(wells)
    np.random.shuffle(wells)
    return wells


def euclidean_distance(point1, point2):
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def shortest_path(centers : list, first_point : tuple):
    all_points = [first_point] + centers.tolist()
    print("all points", all_points)
    distances = []

    for i in range(len(all_points) - 1):
        for j in range(i+1, len(all_points)):
            distances.append([np.int16(all_points[i]), np.int16(all_points[j]), euclidean_distance(all_points[i], all_points[j])])

    distances.sort(key = lambda x : x[2])
    return distances[:len(centers)]


def prim_minimum_spanning_tree(platform_centers : list, start_point : tuple):
    all_points = [start_point] + platform_centers.tolist()
    distances = np.ones(shape = (len(all_points), len(all_points))) * np.inf
    for i in range(len(all_points)):
        for j in range(len(all_points)):
            if i == j:
                continue
            distances[i,j] = euclidean_distance(all_points[i], all_points[j])

    max_val = np.max(distances)
    included_indexes = []
    arg_mins = []
    for i in range(len(all_points) - 1):
        if not included_indexes:
            arg_min = np.unravel_index(distances.argmin(), distances.shape)
            arg_mins.append(arg_min)
            distances[arg_min[0], arg_min[1]] = max_val
            distances[arg_min[1], arg_min[0]] = max_val
            included_indexes.append(arg_min[0])
            included_indexes.append(arg_min[1])

        else:
            arg_min = np.unravel_index(distances[included_indexes].argmin(), distances[included_indexes].shape)
            arg_mins.append((included_indexes[arg_min[0]], arg_min[1]))
            included_indexes.append(arg_min[1])

        for i in included_indexes:
            for j in included_indexes:
                distances[i, j] = max_val
                distances[j, i] = max_val

    result = []
    for points in arg_mins:
        result.append([np.int16(all_points[points[0]]), np.int16(all_points[points[1]])])
    return result


def calculate_cost_and_income(platforms, wells, minimum_spanning_tree, reservoir_capacity, platform_cost, pipe_cost, connection_cost):

    total_cost = 0

    for i in platforms:
        total_cost += platform_cost

    for well in wells:
        total_cost += well.distance_to_platform * pipe_cost
        well.set_cost(pipe_cost)

    for point1, point2 in minimum_spanning_tree:
        dist = euclidean_distance(point1, point2)
        total_cost += dist * connection_cost

    return int(total_cost), reservoir_capacity*len(wells)
