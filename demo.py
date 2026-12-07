"""Standalone OpenCV demo of the placement pipeline (no GUI).

Run with `python demo.py`. In the window press `n` for a new scenario and `q` to quit.
"""
import numpy as np
import cv2
from sklearn.cluster import KMeans
from models import Well, Area, Platform
from data_creation import generate_clustered_wells, euclidean_distance, prim_minimum_spanning_tree, calculate_cost_and_income

height = width = 1000
area_colour = (245, 206, 66)
area = Area(height, width, area_colour)


def simulate():
    number_of_wells = 100
    well_capacity = 200
    well_recovery_rate = 1
    num_clusters = 5

    well_coords = generate_clustered_wells(number_of_wells, num_clusters, 0, height)
    wells = []
    for index, coord in enumerate(well_coords):
        wells.append(Well(coord[0], coord[1], well_recovery_rate))
        wells[index].set_capacity(well_capacity)
        print(wells[index].well_id)

    Well.reset_id()

    cv2.namedWindow("Area", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Area", (height, width))

    area_image = np.ones(shape = (area.width, area.height, 3), dtype = np.float16) * area.colour
    for well in wells:
        cv2.circle(area_image, (well.x_coordinate, well.y_coordinate), 3, (0, 0, 255), -1)

    kmeans = KMeans(n_clusters = num_clusters)
    kmeans.fit(well_coords)
    cluster_centers = kmeans.cluster_centers_
    cluster_labels = kmeans.labels_

    minimum_spanning_tree = prim_minimum_spanning_tree(cluster_centers, [0, 0])

    platforms = []
    platform_positions = {}
    for index, center in enumerate(cluster_centers):
        platforms.append(Platform(int(center[0]), int(center[1]), 90, (0, 255, 0)))
        print(platforms[index].platform_id)
        platform_positions[index] = platforms[index].position

    Platform.reset_id()

    for platform in platforms:
        cv2.circle(area_image, (platform.x_coordinate, platform.y_coordinate), 7, platform.colour, -1)

    for index, (point1, point2) in enumerate(minimum_spanning_tree):
        cv2.line(area_image, point1, point2, (255, 0, 0), thickness = 2)

    for well, label in zip(wells, cluster_labels):
        well.set_connected_platform_and_distance(label, euclidean_distance(well.position, platform_positions[label]))
        cv2.line(area_image, well.position, platform_positions[label], (0, 0, 0), thickness = 1)

    platform_cost = 100_000_000
    pipe_cost = 10_000
    connection_cost = 100_000
    reservoir_capacity = 10_000_000
    cost, income = calculate_cost_and_income(platforms, wells, minimum_spanning_tree, reservoir_capacity, platform_cost, pipe_cost, connection_cost)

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
