from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QTableWidgetItem
from PyQt5.QtGui import QPixmap, QImage
from data_creation import generate_clustered_wells, euclidean_distance, prim_minimum_spanning_tree, calculate_cost_and_income
from models import Well, Platform, Area
import numpy as np
import cv2
from sklearn.cluster import KMeans
import pandas as pd

class PlatformPlacementWindow(QMainWindow):

    def __init__(self) :
        super(PlatformPlacementWindow, self).__init__()
        uic.loadUi("main_window.ui", self)
        self.show()

        self.pushButton_drawData.clicked.connect(self.draw_data)
        self.pushButton_findCenters.clicked.connect(self.find_centers)
        self.pushButton_calcCostIncome.clicked.connect(self.calculate_cost_income)
        self.pushButton_exportData.clicked.connect(self.export_data_to_excel)
        self.area_size = self.label_displayData.width()

    def export_data_to_excel(self):
        column_headers = []
        for i in range(self.tableWidget_costTable.model().columnCount()):
            column_headers.append(self.tableWidget_costTable.horizontalHeaderItem(i).text())

        df = pd.DataFrame(columns = column_headers)

        for row in range(self.tableWidget_costTable.rowCount()):
            for col in range(self.tableWidget_costTable.columnCount()):
                df.at[row, column_headers[col]] = self.tableWidget_costTable.item(row, col).text()

        df.to_excel("Platform Placement Data.xlsx", index = False)
        self.statusbar.showMessage("Exported data to 'Platform Placement Data.xlsx'.")


    def create_area_image(self, area_colour = (66, 206, 245)):
        area = Area(self.area_size, self.area_size, area_colour)
        self.area_image = np.ones(shape = (area.width, area.height, 3))
        self.area_image = (self.area_image * area.colour).astype(np.uint8)
        return self.area_image

    def calculate_cost_income(self):
        try:
            platform_cost = int(self.lineEdit_platformCost.text())
            pipe_cost = int(self.lineEdit_pipeCost.text())
            connection_cost = int(self.lineEdit_connectionCost.text())
            reservoir_capacity = int(self.lineEdit_reservoirCapacity.text())

        except ValueError:
            message = QMessageBox()
            message.setWindowTitle("Warning!")
            message.setText("Input has to be Integer")
            message.exec_()
            return

        cost, income = calculate_cost_and_income(self.platforms, self.wells,  self.minimum_spanning_tree, reservoir_capacity, platform_cost, pipe_cost, connection_cost)
        profit = income - cost
        self.label_totalCost.setText("{:,}".format(cost))
        self.label_totalIncome.setText("{:,}".format(income))
        self.label_profit.setText("{:,}".format(profit))
        self.label_profit.setStyleSheet("color: {};".format("#2e7d32" if profit >= 0 else "#c62828"))
        self.statusbar.showMessage("Calculation done. Profit = {:,}".format(profit))

        self.tableWidget_costTable.setRowCount(len(self.wells))
        for index, well in enumerate(self.wells):
            self.tableWidget_costTable.setItem(index, 0, QTableWidgetItem(str(well.well_id)))
            self.tableWidget_costTable.setItem(index, 1, QTableWidgetItem(str(well.position)))
            self.tableWidget_costTable.setItem(index, 2, QTableWidgetItem(str(well.connected_platform)))
            self.tableWidget_costTable.setItem(index, 3, QTableWidgetItem(str(self.platform_positions[well.connected_platform])))
            self.tableWidget_costTable.setItem(index, 4, QTableWidgetItem(str(well.distance_to_platform)))
            self.tableWidget_costTable.setItem(index, 5, QTableWidgetItem(str(well.cost)))
        self.tableWidget_costTable.resizeColumnsToContents()

    def find_centers(self):
        self.tableWidget_costTable.clearContents()
        Platform.reset_id()

        if self.comboBox_clusteringMethod.currentText() == "K-Means":
            try:
                num_platforms = int(self.lineEdit_numPlatforms.text())
                kmeans = KMeans(n_clusters = num_platforms)
                kmeans.fit(self.well_coords)

            except ValueError:
                message = QMessageBox()
                message.setWindowTitle("Warning!")
                message.setText("Centers has to be Integer")
                message.exec_()
                return
            except AttributeError:
                message = QMessageBox()
                message.setWindowTitle("Warning!")
                message.setText("First you need to create data")
                message.exec_()
                return

            cluster_centers = kmeans.cluster_centers_
            cluster_labels = kmeans.labels_

        if self.comboBox_startingPoint.currentText() == "Top-Left":
            start_point = [0, 0]

        elif self.comboBox_startingPoint.currentText() == "Bottom-Left":
            start_point = [0, self.area_image.shape[1]]

        elif self.comboBox_startingPoint.currentText() == "Top-Right":
            start_point = [self.area_image.shape[0], 0]

        elif self.comboBox_startingPoint.currentText() == "Bottom-Right":
            start_point = [self.area_image.shape[0], self.area_image.shape[1]]

        self.minimum_spanning_tree = prim_minimum_spanning_tree(cluster_centers, start_point)

        self.area_with_platforms = self.area_image.copy()

        self.platforms = []
        self.platform_positions = {}
        for index, center in enumerate(cluster_centers):
            self.platforms.append(Platform(int(center[0]), int(center[1]), 90, (0, 255, 0)))
            self.platform_positions[index] = self.platforms[index].position

        for platform in self.platforms:
            cv2.circle(self.area_with_platforms, (platform.x_coordinate, platform.y_coordinate), 5, platform.colour, -1)

        for point1, point2 in self.minimum_spanning_tree:
            cv2.line(self.area_with_platforms, point1, point2, (0, 0, 255), thickness = 2)

        for well, label in zip(self.wells, cluster_labels):
            well.set_connected_platform_and_distance(label, euclidean_distance(well.position, self.platform_positions[label]))
            cv2.line(self.area_with_platforms, well.position, self.platform_positions[label], (0, 0, 0), thickness = 1)


        self.set_image(self.area_with_platforms)
        self.statusbar.showMessage("Placed {} platforms.".format(len(self.platforms)))

    def draw_data(self):
        Well.reset_id()
        try:
            num_wells = int(self.lineEdit_numWells.text())
            num_well_clusters = int(self.lineEdit_numWellClusters.text())

        except ValueError:
            message = QMessageBox()
            message.setWindowTitle("Warning!")
            message.setText("Input has to be Integer")
            message.exec_()
            return

        self.well_coords = generate_clustered_wells(num_wells, num_well_clusters, 0, self.area_size)
        self.wells = []
        for coord in self.well_coords:
            self.wells.append(Well(coord[0], coord[1]))

        self.area_image = self.create_area_image()

        for well in self.wells:
            cv2.circle(self.area_image, (well.x_coordinate, well.y_coordinate), 2, well.colour, -1)

        self.set_image(self.area_image)
        self.statusbar.showMessage("Created {} wells around {} clusters.".format(num_wells, num_well_clusters))

    def set_image(self, area_image):
        bytesPerLine = 3 * area_image.shape[0]
        self.qimage = QImage(area_image, area_image.shape[0], area_image.shape[1], bytesPerLine, QImage.Format_RGB888)
        pixmap = QPixmap(self.qimage)
        self.label_displayData.setPixmap(pixmap)


def main():
    app = QApplication([])
    window = PlatformPlacementWindow()
    window.setWindowTitle("Petroleum Platform Placement Optimization")
    app.exec_()


if __name__ == "__main__":
    main()
