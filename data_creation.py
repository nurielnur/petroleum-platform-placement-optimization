import numpy as np
from objects import Reservoir, Area, Platform
import cv2
from sklearn.cluster import KMeans
from collections import defaultdict

height = width = 1000
area_colour = (245, 206, 66)
area = Area(height, width, area_colour)


def create_random_well_data(number_of_wells : int, lower_bound : int, upper_bound : int):
    well_coords = np.random.randint(lower_bound, upper_bound, (number_of_wells, 2))
    return well_coords


def create_centered_well_data(number_of_wells : int, centers : int, lower_bound : int = 0, upper_bound : int = 600):
    well_centers = np.random.randint(lower_bound + upper_bound*0.05, upper_bound*0.95, (centers, 2))
    wells = []
    for num in range(number_of_wells):
        rnd = np.random.uniform(-0.1, 0.1, (2))
        ind = num % centers
        margin = upper_bound * rnd

        # new_well_point = np.int16(well_centers[ind] + margin[0])
        new_well_point_x = int(min(well_centers[ind, 0] + margin[0], upper_bound))
        new_well_point_y = int(min(well_centers[ind, 1] + margin[1], upper_bound))
        # x_coord = int(min(well_centers[ind, 0] * rnd[0], upper_bound))
        # y_coord = int(min(well_centers[ind, 1] * rnd[1], upper_bound))
        # wells.append([x_coord, y_coord])
        wells.append([new_well_point_x, new_well_point_y])

    wells = np.array(wells)
    np.random.shuffle(wells)
    return wells


def calc_euclidian_distance(point1, point2):
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def shortest_path(centers : list, first_point : tuple):
    all_points = [first_point] + centers.tolist()
    print("all points", all_points)
    distances = []
    # distances = {}
    # for i in range(len(all_points) - 1):
    #     for j in range(i+1, len(all_points)):
    #         # distances.append(calc_euclidian_distance(all_points[i], all_points[j]))    
    #         distances[f"{i}to{j}"] = calc_euclidian_distance(all_points[i], all_points[j])

    for i in range(len(all_points) - 1):
        for j in range(i+1, len(all_points)):
            distances.append([np.int16(all_points[i]), np.int16(all_points[j]), calc_euclidian_distance(all_points[i], all_points[j])])
    
    distances.sort(key = lambda x : x[2])
    return distances[:len(centers)]


def prim_MST2(centers : list, first_point : tuple):
    all_points = [first_point] + centers.tolist()
    # print("all points = ", all_points)
    distances = np.ones(shape = (len(all_points), len(all_points))) * np.inf
    for i in range(len(all_points)):
        for j in range(len(all_points)):
            if i == j:
                continue
            distances[i,j] = calc_euclidian_distance(all_points[i], all_points[j])

    max_val = np.max(distances)
    included_indexes = []
    arg_mins = []
    # print("dist = \n", distances)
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
                
        # print("arg mins = ",arg_mins)
        # print("included indexes = ", included_indexes)
        
        for i in included_indexes:
            for j in included_indexes:
                distances[i, j] = max_val
                distances[j, i] = max_val
        # print(distances)

    result = []
    for points in arg_mins:
        result.append([np.int16(all_points[points[0]]), np.int16(all_points[points[1]])])
    return result


def calculate_cost_and_income(platforms, wells, minimum_spanning_tree, well_capacity, platform_cost, pipe_cost, connection_cost):

    total_cost = 0

    for i in platforms:
        total_cost += platform_cost

    for well in wells:
        total_cost += well.distance_to_platform * pipe_cost
        well.set_cost(pipe_cost)

    for point1, point2 in minimum_spanning_tree:
        dist = calc_euclidian_distance(point1, point2)
        total_cost += dist * connection_cost

    print("total cost = ", int(total_cost))
    print("total income = ", well_capacity*len(wells))
    print("Difference = ", well_capacity*len(wells) - int(total_cost))

    return int(total_cost), well_capacity*len(wells)
    


def simulate():
    number_of_wells = 100
    well_capacity = 200
    well_recovery_rate = 1
    centers = 5
    # well_coords = create_random_well_data(number_of_wells, 0, 500)
    well_coords = create_centered_well_data(number_of_wells, centers, 0, height)
    # print(well_coords)
    wells = []
    for index, coord in enumerate(well_coords):
        wells.append(Reservoir(coord[0], coord[1], well_recovery_rate))
        wells[index].set_reservoir_capacity(well_capacity)
        print(wells[index].reservoir_id)

    Reservoir.reset_id()

    cv2.namedWindow("Area", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Area", (height, width))

    area_image = np.ones(shape = (area.width, area.height, 3), dtype = np.float16) * area.colour
    for well in wells:
        cv2.circle(area_image, (well.x_coordinate, well.y_coordinate), 3, (0, 0, 255), -1)

    kmeans = KMeans(n_clusters = centers)
    kmeans.fit(well_coords)
    cluster_centers = kmeans.cluster_centers_
    cluster_labels = kmeans.labels_
    print("centers = ", cluster_centers)
    print("labels = ", cluster_labels)

    minimum_spanning_tree = prim_MST2(cluster_centers, [0, 0])
    # print("minimum_spanning_tree = ", minimum_spanning_tree)

    platforms = []
    platform_centers = {}
    for index, center in enumerate(cluster_centers):
        platforms.append(Platform(int(center[0]), int(center[1]), 90, (0, 255, 0)))
        print(platforms[index].platform_id)
        platform_centers[index] = platforms[index].center

    Platform.reset_id()

    # for well, label in zip(wells, cluster_labels):
    #     well.set_platform(label)    

    for platform in platforms:
        # cv2.rectangle(area_image, (platform.x_coordinate - 1, platform.y_coordinate - 1, platform.x_coordinate + 1, platform.y_coordinate + 1), 
        #               platform.colour, thickness = -1)
        cv2.circle(area_image, (platform.x_coordinate, platform.y_coordinate), 7, platform.colour, -1)

    for index, (point1, point2) in enumerate(minimum_spanning_tree):
        cv2.line(area_image, point1, point2, (255, 0, 0), thickness = 2)
        # cv2.putText(area_image, f"{index}", point1 + [10, 25], cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 2, cv2.LINE_AA)

    for well, label in zip(wells, cluster_labels):
        well.set_connected_platform_and_distance(label, calc_euclidian_distance(well.center, platform_centers[label]))
        # well.distance_to_platform = calc_euclidian_distance(well.center, platform_centers[label])
        cv2.line(area_image, well.center, platform_centers[label], (0, 0, 0), thickness = 1)
        # print(well.distance_to_platform)
        # print(well.connected_platform)

    platform_cost = 100_000_000
    pipe_cost = 10_000
    connection_cost = 100_000
    well_capacity = 10_000_000
    cost, income = calculate_cost_and_income(platforms, wells, minimum_spanning_tree, well_capacity, platform_cost, pipe_cost, connection_cost)


    while True:
        cv2.imshow("Area", area_image/255)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("n"):
            simulate()
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    simulate()