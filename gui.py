from PyQt5.QtWidgets import *
from PyQt5 import QtWidgets
from PyQt5 import QtCore, uic
from PyQt5 import QtGui
from PyQt5.QtGui import QPixmap, QImage
from data_creation import create_centered_well_data, prim_MST2, calc_euclidian_distance, calculate_cost_and_income
from objects import *
import numpy as np
import cv2
from sklearn.cluster import KMeans
import pandas as pd

class MyGui(QMainWindow):
    
    def __init__(self) :
        super(MyGui, self).__init__()
        uic.loadUi("MainWindow2.ui", self)
        self.show()
        
        # self.push_button_drawData.clicked.connect(lambda : self.create_data(num_of_centers, num_of_centers))
        self.pushButton_drawData.clicked.connect(self.create_data)
        self.pushButton_findCenters.clicked.connect(self.find_centers)
        self.pushButton_calcCostIncome.clicked.connect(self.calculate_cost_income)
        self.pushButton_exportData.clicked.connect(self.export_data_to_excel)
        self.bound = self.label_displayData.width()
        
    def export_data_to_excel(self):
        column_headers = []
        for i in range(self.tableWidget_costTable.model().columnCount()):
            column_headers.append(self.tableWidget_costTable.horizontalHeaderItem(i).text())

        df = pd.DataFrame(columns = column_headers)

        for row in range(self.tableWidget_costTable.rowCount()):
            for col in range(self.tableWidget_costTable.columnCount()):
                df.at[row, column_headers[col]] = self.tableWidget_costTable.item(row, col).text()

        df.to_excel("Platform Placement Data.xlsx", index = False)
    

    def create_area(self, area_colour = (66, 206, 245)):
        # area_colour = (66, 206, 245) # Light Blue
        area = Area(self.bound, self.bound, area_colour)
        self.area_image = np.ones(shape = (area.width, area.height, 3))
        self.area_image = (self.area_image * area.colour).astype(np.uint8)
        return self.area_image
    
    def calculate_cost_income(self):
        try:
            platform_cost = int(self.lineEdit_platformCost.text())
            pipe_cost = int(self.lineEdit_pipeCost.text())
            connection_cost = int(self.lineEdit_connectionCost.text())
            reservoir_capacity = int(self.lineEdit_reservoirCap.text())

        except ValueError:
            message = QMessageBox()
            message.setWindowTitle("Warning!")
            message.setText("Input has to be Integer")
            message.exec_()
            return
        
        cost, income = calculate_cost_and_income(self.platforms, self.wells,  self.minimum_spanning_tree, reservoir_capacity, platform_cost, pipe_cost, connection_cost)
        message = QMessageBox()
        message.setWindowTitle("Warning!")
        message.setText("Cost of Operation = {:,}\nTotal Income = {:,}\n Profit = {:,}".format(cost, income, income - cost))
        message.exec_()
        
        self.tableWidget_costTable.resizeColumnsToContents()
        self.tableWidget_costTable.setRowCount(len(self.wells))
        for index, well in enumerate(self.wells):
            self.tableWidget_costTable.setItem(index, 0, QtWidgets.QTableWidgetItem(str(well.reservoir_id)))
            self.tableWidget_costTable.setItem(index, 1, QtWidgets.QTableWidgetItem(str(well.center)))
            self.tableWidget_costTable.setItem(index, 2, QtWidgets.QTableWidgetItem(str(well.connected_platform)))
            self.tableWidget_costTable.setItem(index, 3, QtWidgets.QTableWidgetItem(str(self.platform_centers[well.connected_platform])))
            self.tableWidget_costTable.setItem(index, 4, QtWidgets.QTableWidgetItem(str(well.distance_to_platform)))
            self.tableWidget_costTable.setItem(index, 5, QtWidgets.QTableWidgetItem(str(well.cost)))

    def find_centers(self):
        # self.is_clustered = 0
        self.tableWidget_costTable.clearContents()
        Platform.reset_id()

        if self.comboBox_clusteringMethod.currentText() == "K-Means":
            try:
                centers = int(self.lineEdit_clusterCenters.text())
                kmeans = KMeans(n_clusters = centers)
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
            starting_point = [0, 0]

        elif self.comboBox_startingPoint.currentText() == "Bottom-Left":
            starting_point = [0, self.area_image.shape[1]]
            
        elif self.comboBox_startingPoint.currentText() == "Top-Right":
            starting_point = [self.area_image.shape[0], 0]

        elif self.comboBox_startingPoint.currentText() == "Bottom-Right":
            starting_point = [self.area_image.shape[0], self.area_image.shape[1]]
        
        # print(starting_point)
        self.minimum_spanning_tree = prim_MST2(cluster_centers, starting_point)

        self.area_wplatform = self.area_image.copy()
        
        self.platforms = []
        self.platform_centers = {}
        for index, center in enumerate(cluster_centers):
            self.platforms.append(Platform(int(center[0]), int(center[1]), 90, (0, 255, 0)))
            self.platform_centers[index] = self.platforms[index].center
        
        for platform in self.platforms:
            cv2.circle(self.area_wplatform, (platform.x_coordinate, platform.y_coordinate), 5, platform.colour, -1)

        for point1, point2 in self.minimum_spanning_tree:
            cv2.line(self.area_wplatform, point1, point2, (0, 0, 255), thickness = 2)
        
        for well, label in zip(self.wells, cluster_labels):
            well.set_connected_platform_and_distance(label, calc_euclidian_distance(well.center, self.platform_centers[label]))
            cv2.line(self.area_wplatform, well.center, self.platform_centers[label], (0, 0, 0), thickness = 1)

        
        self.set_image(self.area_wplatform)
        
    def create_data(self):
        Reservoir.reset_id()
        try:
            num_wells = int(self.lineEdit_numWells.text())
            num_centers = int(self.lineEdit_numCenters.text())
            # res_cap = int(self.lineEdit_resCap.text())
            # print("Number of Wells to be Created = ", num_wells)
            # print("Number of Centers to be Created = ", num_centers)
            # print("Reservoir Capacity = ", res_cap)

        except ValueError:
            message = QMessageBox()
            message.setWindowTitle("Warning!")
            message.setText("Input has to be Integer")
            message.exec_()
            return
        
        self.well_coords = create_centered_well_data(num_wells, num_centers, 0, self.bound)
        self.wells = []
        for coord in self.well_coords:
            self.wells.append(Reservoir(coord[0], coord[1]))
        
        self.area_image = self.create_area()

        for well in self.wells:
            cv2.circle(self.area_image, (well.x_coordinate, well.y_coordinate), 2, well.colour, -1)

        self.set_image(self.area_image)

    def set_image(self, area_image):
        bytesPerLine = 3 * area_image.shape[0]
        self.qimage = QImage(area_image, area_image.shape[0], area_image.shape[1], bytesPerLine, QImage.Format_RGB888)
        pixmap = QPixmap(self.qimage)
        self.label_displayData.setPixmap(pixmap)
        

def main():
    app = QApplication([])
    window = MyGui()
    window.setWindowTitle("Petroleum Platform Placement Optimization")
    app.exec_()


if __name__ == "__main__":
    main()