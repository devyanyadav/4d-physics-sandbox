import numpy as np
import itertools
from functions import edge_list,half_side,apply_walls


class Tesseract():

    def __init__(self,x,y,z,w):
        self.position = np.array([x,y,z,w]) 
        self.vertices = np.array(list(itertools.product([-1,1],repeat=4)))

# tesseract = Tesseract(1.0,3.0,1.0,6.0)
# half_side = half_side(tesseract.vertices)

# positions = np.array([tesseract.position], dtype=float)   # shape (1, 4)
# velocities = np.array([[1, 4, 1, 6]], dtype=float)        # shape (1, 4)
# half_sides = np.array([half_side])                        # shape (1,)

# print(apply_walls(positions, velocities, half_sides))