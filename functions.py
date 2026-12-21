import numpy as np

def project(vertices, w_dist, z_dist,ESP):#w_dist and z_dist are distance from camera
    w = vertices[:, 3]
    if (w_dist-vertices[:,3] >= ESP).all() :
        xyz = vertices[:, :3] / (w_dist/(w_dist - w))[:, None] # projection math for w
        z = xyz[:, 2]
        if (z_dist-vertices[:,2] >=ESP).all():
            xy = xyz[:, :2] / (z_dist/(z_dist - z))[:, None]
            return xy
        else : 
            return None # projection math for z
    else : 
        return None


def edge_list(vertices): 
    edges= []
    for j in range(16): 
        for i in range(16): 
            if  (i,j) in edges or  (j,i) in edges : 
                continue
            diff = vertices[i] - vertices[j]
            diff_count = np.count_nonzero(diff)
            if diff_count == 1 :
                edges.append((i,j))
            

    return edges

def change_view_position(camera_position,tesseract_position): 
    tesseract_position = tesseract_position - camera_position
    camera_position = camera_position - camera_position
    return tesseract_position,camera_position

def change_view_orientation(camera_orientation,tesseract_vertices,tesseract_position): 
    tesseract_vertices = tesseract_vertices @ camera_orientation.T
    view_tesseract_position = tesseract_position @ camera_orientation.T
    return view_tesseract_position,tesseract_vertices

def half_side(vertices):
    vertices = np.asarray(vertices)
    return (vertices[:, 0].max() - vertices[:, 0].min()) / 2

def apply_walls(positions, velocities, half_sides,LO,HI):
    positions = positions.copy()
    velocities = velocities.copy()
    hits = []
    for i in range(len(positions)):
        for a in range(4):
            # lower wall: the lower face has crossed
            if positions[i][a] - half_sides[i] < LO:
                positions[i][a] = LO + half_sides[i]
                velocities[i][a] = abs(velocities[i][a])
                hits.append((i,a,-1))
            # upper wall: the upper face has crossed
            if positions[i][a] + half_sides[i] > HI:
                positions[i][a] = HI - half_sides[i]
                velocities[i][a] = -abs(velocities[i][a])
                hits.append((i,a,1))
    return positions, velocities,hits

def can_resize(positions, half_sides, new_lo, new_hi, tolerance=1e-9):
    lowest_face = (positions - half_sides[:, None]).min()
    highest_face = (positions + half_sides[:, None]).max()
    return bool(lowest_face >= new_lo - tolerance and highest_face <= new_hi + tolerance)

def resolve_collisions(positions, velocities, masses, half_sides):
    # Axis-aligned boxes. Velocities swap on the hit axis; overlapping boxes are pushed apart.
    positions = positions.copy()         
    velocities = velocities.copy()
    hits = []
    n = len(positions)
    for i in range(n):
        for j in range(i + 1, n):
            d = positions[j] - positions[i]
            penetration = (half_sides[i] + half_sides[j]) - np.abs(d)
            # boxes overlap only if they overlap on all four axes
            if (penetration <= 0).any():
                continue
            a = int(np.argmin(penetration))  # least penetration = the face they most likely just met

            # push apart along axis a, by half the overlap each
            direction = 1.0 if d[a] >= 0 else -1.0   # +1 means j is on the + side of i
            shift = penetration[a] / 2
            positions[i][a] -= direction * shift
            positions[j][a] += direction * shift

            # approaching: the gap on this axis is closing
            if d[a] * (velocities[i][a] - velocities[j][a]) <= 0:
                continue
            m1, m2 = masses[i], masses[j]
            v1, v2 = velocities[i][a], velocities[j][a]
            velocities[i][a] = ((m1 - m2) * v1 + 2 * m2 * v2) / (m1 + m2)
            velocities[j][a] = ((m2 - m1) * v2 + 2 * m1 * v1) / (m1 + m2)
            hits.append((i, j, a))
    return positions, velocities, hits    