from PyQt5.QtWidgets import *
from PyQt5 import QtCore, uic
from PyQt5 import QtGui
from PyQt5.QtGui import QPixmap, QImage
from data_creation import create_centered_well_data
from objects import *
import numpy as np
import cv2
# import PIL

class MyGui(QMainWindow):
    
    def __init__(self) :
        super(MyGui, self).__init__()
        uic.loadUi("MainWindow2.ui", self)
        self.show()
        
        # self.push_button_drawData.clicked.connect(lambda : self.create_data(num_of_centers, num_of_centers))
        self.pushButton_drawData.clicked.connect(self.create_data)
        
        self.bound = self.label_displayData.width()
        area_colour = (66, 206, 245) # Light Blue
        area = Area(self.bound, self.bound, area_colour)
        self.area_image = np.ones(shape = (area.width, area.height, 3))
        self.area_image = (self.area_image * area.colour).astype(np.uint8)

        
    def create_data(self):
        try:
            num_wells = int(self.lineEdit_numWells.text())
            num_centers = int(self.lineEdit_numCenters.text())
            res_cap = int(self.lineEdit_resCap.text())
            print("Number of Wells to be Created = ", num_wells)
            print("Number of Centers to be Created = ", num_centers)
            print("Reservoir Capacity = ", res_cap)

        except ValueError:
            message = QMessageBox()
            message.setWindowTitle("Warning!")
            message.setText("Input has to be Integer")
            message.exec_()
            return
        
        well_coords = create_centered_well_data(num_wells, num_centers, 0, self.bound)
        wells = []
        for coord in well_coords:
            wells.append(Reservoir(coord[0], coord[1], res_cap))

        for well in wells:
            cv2.circle(self.area_image, (well.x_coordinate, well.y_coordinate), 2, well.colour, -1)

        bytesPerLine = 3 * self.area_image.shape[0]
        self.qimage = QImage(self.area_image, self.area_image.shape[0], self.area_image.shape[1], bytesPerLine, QImage.Format_RGB888)
        pixmap = QPixmap(self.qimage)
        self.label_displayData.setPixmap(pixmap)
        

def main():
    app = QApplication([])
    window = MyGui()
    window.setWindowTitle("Petroleum Platform Placement Optimization")
    app.exec_()


if __name__ == "__main__":
    main()