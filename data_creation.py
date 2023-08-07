import numpy as np
from objects import Reservoir, Area, Platform
import cv2
from sklearn.cluster import KMeans


height = width = 1000
area_colour = (245, 206, 66)
area = Area(height, width, area_colour)

number_of_wells = 75
well_potential = 200
well_recovery_rate = 1
centers = 5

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

    return np.array(wells)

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


def simulate():

    # well_coords = create_random_well_data(number_of_wells, 0, 500)
    well_coords = create_centered_well_data(number_of_wells, centers, 0, height)
    wells = []
    for coord in well_coords:
        wells.append(Reservoir(coord[0], coord[1], well_potential, well_recovery_rate, radius = 2))

    cv2.namedWindow("Area", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Area", (height, width))

    area_image = np.ones(shape = (area.width, area.height, 3), dtype = np.float16) * area.colour
    for well in wells:
        cv2.circle(area_image, (well.x_coordinate, well.y_coordinate), well.radius, well.colour, -1)

    kmeans = KMeans(n_clusters = centers)
    kmeans.fit(well_coords)
    cluster_centers = kmeans.cluster_centers_
    print("centers = ", cluster_centers)
    distances = shortest_path(cluster_centers, [0, 0])
    print("distances = ", distances)

    platforms = []
    for center in cluster_centers:
        platforms.append(Platform(int(center[0]), int(center[1]), 90, (0, 255, 0)))

    for platform in platforms:
        # cv2.rectangle(area_image, (platform.x_coordinate - 1, platform.y_coordinate - 1, platform.x_coordinate + 1, platform.y_coordinate + 1), 
        #               platform.colour, thickness = -1)
        cv2.circle(area_image, (platform.x_coordinate, platform.y_coordinate), 5, platform.colour, -1)

    for point1, point2, distance in distances:
        cv2.line(area_image, point1, point2, (255, 0, 0), thickness = 1)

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