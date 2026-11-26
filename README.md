# Petroleum Platform Placement Optimization

A desktop tool for deciding where to place offshore petroleum platforms over a field of wells, how to connect them, and what the resulting setup costs and earns.

This project is being developed as part of a PhD (doctoral) thesis.
<!-- TODO: add thesis title, university and advisor -->

## Overview

Given a set of wells scattered over an offshore area, the tool:

1. Groups the wells into clusters and places one platform at each cluster center.
2. Connects every well to its platform with a pipeline.
3. Links the platforms (and a chosen starting point, such as a shore facility) into a network with a **minimum spanning tree**.
4. Estimates the total **cost**, **income** and **profit** of the configuration.

Everything is shown on an interactive map in a PyQt5 GUI, and the per-well results can be exported to Excel.

## Features

- **Synthetic well data:** generates clustered well locations with a configurable number of wells and cluster centers.
- **Platform placement:** uses K-Means clustering, with the cluster centers becoming platform locations.
- **Platform network:** builds a minimum spanning tree (Prim's algorithm) from a selectable starting corner (Top-Left, Bottom-Left, Top-Right or Bottom-Right).
- **Economic model:** calculates the cost of operation, total income and profit from user-defined unit costs.
- **Results table:** shows each well's ID, position, connected platform, platform position, distance and pipeline cost.
- **Excel export:** saves the results table to `Platform Placement Data.xlsx`.

## Screenshot

<!-- TODO: add a screenshot of the application to docs/screenshot.png -->
![Application screenshot](docs/screenshot.png)

## Method

### 1. Well data generation
`create_centered_well_data` in `data_creation.py` picks random cluster centers within 5–95% of the area size. It then generates wells around them, offsetting each well by up to ±10% of the area size in each axis. The wells are spread evenly across the centers and shuffled.

### 2. Platform placement (clustering)
The well coordinates are clustered with scikit-learn's `KMeans`. Each cluster center becomes a platform, and each well is assigned to the platform of its cluster. The well-to-platform distance is the Euclidean distance between them.

### 3. Platform network (minimum spanning tree)
`prim_MST2` builds a minimum spanning tree over the starting point plus all platform centers, with Euclidean distance as the edge weight. The tree is the shortest total length of connection pipeline that links every platform to the network.

### 4. Cost and income model
`calculate_cost_and_income` computes:

```
Total Cost = N_platforms × C_platform
           + Σ_wells  d(well, platform) × C_pipe
           + Σ_MST    d(edge)           × C_connection

Income     = Reservoir Capacity × N_wells
Profit     = Income − Total Cost
```

| Symbol | GUI field | Default |
|---|---|---|
| `C_platform` | Platform Cost (per platform) | 100,000,000 |
| `C_pipe` | Pipe Cost (per unit distance) | 100,000 |
| `C_connection` | Connection Cost (per unit distance) | 50,000 |
| Reservoir Capacity | Reservoir Capacity (per well) | 10,000,000 |

## Installation

The project was developed with **Python 3.8** on Windows.

```bash
git clone https://github.com/nurielnur/petroleum-platform-placement-optimization.git
cd petroleum-platform-placement-optimization

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / macOS

pip install -r requirements.txt
```

> `requirements.txt` includes `pywin32`, which only installs on Windows. On other platforms, remove that line first.

Main dependencies: PyQt5, NumPy, OpenCV, scikit-learn, pandas, openpyxl.

## Usage

Start the GUI:

```bash
python gui.py
```

The three panels at the top follow the workflow from left to right:

1. **Data Creation:** enter the *Number of Wells* and *Number of Well Clusters*, then click **Draw Data**.
2. **Clustering:** choose the *Method* (K-Means), the *Number of Platforms* and the *Starting Point*, then click **Find Centers**. Wells (red), platforms (green), the MST network (blue) and the well-to-platform pipelines (black) are drawn on the map. The legend explains the colors.
3. **Costs & Income:** adjust the unit costs and reservoir capacity, then click **Calculate**. The *Results* panel shows the cost of operation, total income and profit (green if positive, red if negative), and the per-well table fills in.
4. **Export Data:** saves the table to `Platform Placement Data.xlsx` in the project folder.

The status bar at the bottom confirms each step.

There is also a standalone OpenCV demo without the GUI:

```bash
python data_creation.py
```

In the demo window, press `n` to generate a new scenario and `q` to quit.

## Project Structure

| File | Description |
|---|---|
| `gui.py` | Main application: PyQt5 window, event handlers, drawing and export |
| `data_creation.py` | Well data generation, Euclidean distance, Prim's MST, cost/income model, standalone demo |
| `objects.py` | `Reservoir` (well), `Platform` and `Area` classes |
| `MainWindow2.ui` | Qt Designer layout used by the GUI |
| `MainWindow.ui`, `MainWindow.py` | Earlier UI layout and its generated Python code (not used by `gui.py`) |
| `requirements.txt` | Python dependencies |

## Roadmap

- [ ] Implement **Weighted K-Means** (already listed in the GUI, not implemented yet)
- [ ] Add more clustering and placement methods for comparison
- [ ] Base income on per-well reservoir capacity and recovery rate
- [ ] Optimize the number of platforms automatically for maximum profit
- [ ] Load real well coordinates from a file
- [ ] Trim `requirements.txt` to runtime dependencies only

## Author

**Elnur** — [@nurielnur](https://github.com/nurielnur)
