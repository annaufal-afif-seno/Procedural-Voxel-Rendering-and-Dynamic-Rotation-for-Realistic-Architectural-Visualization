import numpy as np
import matplotlib.pyplot as plt
import os


# =====================================
# PARAMETER
# =====================================
name = "monas_voxel"
size = 800
cx = cy = cz = size // 2


alfa_start = 0
beta_start = 0

delta_alfa = 6       # 6 derajat per frame
delta_beta = 0
jumlah_frame = 60    # 360 / 6 = 60 frame

# =====================================
# TEMPLATE VOXEL
# =====================================
voxel = np.zeros((size, size, size, 3), dtype=np.uint8)
buffer = np.zeros_like(voxel)


xs = np.arange(size)
ys = np.arange(size)
xx, yy = np.meshgrid(xs, ys)


# =====================================
# 1. RUMPUT
# =====================================
grass_half = 200
mask_grass = (np.abs(xx - cx) <= grass_half) & (np.abs(yy - cy) <= grass_half)


grass_palette = np.array([
    [20,90,30],[25,120,40],[30,150,50],
    [40,170,60],[15,70,25]
])


rand_idx = np.random.randint(0, len(grass_palette), (size, size))
grass_layer = grass_palette[rand_idx]


for z in range(4):
    voxel[:,:,z][mask_grass] = grass_layer[mask_grass]


# =====================================
# 1B. JALAN ASPAL
# =====================================
asphalt_color = [35,35,35]
thick = 18


mask_asphalt = (
    (np.abs(xx - cx) <= grass_half) &
    (np.abs(yy - cy) <= grass_half) & (
        (np.abs(xx - cx) >= grass_half - thick) |
        (np.abs(yy - cy) >= grass_half - thick)
    )
)


for z in range(4):
    voxel[:,:,z][mask_asphalt] = asphalt_color


# =====================================
# 1C. LAMPU TAMAN – MENGHADAP TENGAH MONAS
# =====================================


edge = grass_half - 8


lamp_positions = [
    (cx - edge, cy - edge),
    (cx + edge, cy - edge),
    (cx - edge, cy + edge),
    (cx + edge, cy + edge),
]


lamp_z_base = 4


for lx, ly in lamp_positions:


    # ── arah ke pusat monas
    dx = cx - lx
    dy = cy - ly
    dist = np.sqrt(dx*dx + dy*dy) + 1e-6
    ux, uy = dx/dist, dy/dist


    # ── scaling perspektif (jauh → kecil)
    scale = np.clip(1.0 - dist / 600, 0.5, 1.1)


    pole_h = int(65 * scale)
    arm_len = int(18 * scale)
    light_z = lamp_z_base + pole_h


    # ── TIANG
    for z in range(lamp_z_base, light_z):
        voxel[lx, ly, z] = [70, 70, 75]


    # ── LENGAN LAMPU (mengarah ke tengah)
    for i in range(arm_len):
        x = int(lx + ux * i)
        y = int(ly + uy * i)
        voxel[x, y, light_z] = [85, 85, 90]


    # ── KEPALA LAMPU
    head_x = int(lx + ux * arm_len)
    head_y = int(ly + uy * arm_len)
    voxel[head_x, head_y, light_z] = [255, 240, 180]


    # =====================================
    # CAHAYA SPOTLIGHT (POP OUT)
    # =====================================
    for depth in range(1, int(22 * scale)):
        cx_l = int(head_x + ux * depth)
        cy_l = int(head_y + uy * depth)


        radius = int((depth * 0.7 + 2) * scale)
        intensity = max(255 - depth * 7, 160)


        mask = (xx - cx_l)**2 + (yy - cy_l)**2 <= radius*radius


        color = np.array([
            intensity,
            int(intensity * 0.9),
            int(intensity * 0.6)
        ])


        voxel[:,:,light_z][mask] = np.maximum(
            voxel[:,:,light_z][mask],
            color
        )


# =====================================
# 2. PODIUM / TANGGA (3D SHADING)
# =====================================
podium_sizes = [240,220,200,180,160,140,120]
z0 = 4
step_height = 10


for size_pod in podium_sizes:
    half = size_pod // 2
    mask = (np.abs(xx - cx) <= half) & (np.abs(yy - cy) <= half)


    for iz in range(z0, z0 + step_height):


        # ── Horizontal surface (top of step)
        if iz == z0 + step_height - 1:
            base_color = np.array([185, 185, 185])  # lebih terang
            noise_range = 6


        # ── Vertical surface (side of step)
        else:
            base_color = np.array([135, 135, 135])  # lebih gelap
            noise_range = 4


        noise = np.random.randint(
            -noise_range, noise_range + 1, (size, size, 3)
        )


        voxel[:, :, iz][mask] = np.clip(
            base_color + noise[mask], 0, 255
        )


    z0 += step_height


# =====================================
# 3. CAWAN BESAR (3D SHADING)
# =====================================
sizes = np.linspace(70,130,4).astype(int)
cawan_step_h = 8


for i, s in enumerate(sizes):
    half = s // 2
    mask = (np.abs(xx - cx) <= half) & (np.abs(yy - cy) <= half)


    z_start = z0 + i * cawan_step_h
    z_end   = z_start + cawan_step_h


    for iz in range(z_start, z_end):


        # ── Permukaan horizontal (top layer)
        if iz == z_end - 1:
            base_color = np.array([235,235,235])  # lebih terang
            noise_range = 5


        # ── Dinding vertikal
        else:
            base_color = np.array([185,185,185])  # lebih gelap
            noise_range = 3


        noise = np.random.randint(
            -noise_range, noise_range + 1, (size, size, 3)
        )


        voxel[:,:,iz][mask] = np.clip(
            base_color + noise[mask], 0, 255
        )


z0 += len(sizes) * cawan_step_h


# =====================================
# 4. PILAR MONAS
# =====================================
pillar_height = 500
base_w = 50
top_w = 15


for iz in range(z0, z0 + pillar_height):
    w = int(base_w - (base_w - top_w) * (iz - z0) / pillar_height)
    half = w // 2


    for x in range(cx-half, cx+half+1):
        for y in range(cy-half, cy+half+1):
            if x == cx-half:
                color = [160,160,165]
            elif x == cx+half:
                color = [185,185,190]
            elif y == cy-half:
                color = [150,150,155]
            elif y == cy+half:
                color = [195,195,200]
            else:
                color = [170,170,175]


            noise = np.random.randint(-3, 4, 3)
            voxel[x,y,iz] = np.clip(np.array(color) + noise, 0, 255)


pilar_top_z = z0 + pillar_height


# =====================================
# 5. CAWAN KECIL (3D SHADING)
# =====================================
cawan_kecil_h = 12
half = 20


for iz in range(pilar_top_z, pilar_top_z + cawan_kecil_h):


    # ── Permukaan atas
    if iz == pilar_top_z + cawan_kecil_h - 1:
        base_color = np.array([245,245,245])  # paling terang
        noise_range = 4


    # ── Dinding vertikal
    else:
        base_color = np.array([195,195,195])  # lebih gelap
        noise_range = 3


    noise = np.random.randint(-noise_range, noise_range + 1, (2*half, 2*half, 3))


    voxel[
        cx-half:cx+half,
        cy-half:cy+half,
        iz
    ] = np.clip(
        base_color + noise, 0, 255
    )


# =====================================
# 6. API EMAS
# =====================================
api_base_z = pilar_top_z + 12
flame_palette = np.array([
    [255,230,140],
    [255,215,60],
    [255,200,40],
    [255,180,50],
])


sizes = np.linspace(27, 4, 10).astype(int)


for i, s in enumerate(sizes):
    half = s // 2
    mask = (np.abs(xx - cx) <= half) & (np.abs(yy - cy) <= half)
    rand = np.random.randint(0, len(flame_palette), (size, size))
    layer = flame_palette[rand]


    for iz in range(api_base_z + i*7, api_base_z + (i+1)*7):
        voxel[:,:,iz][mask] = layer[mask]


model_asli = voxel.copy()
os.makedirs("renders", exist_ok=True)

model_asli = voxel.copy()
os.makedirs("renders", exist_ok=True)

alfa = alfa_start
beta = beta_start

ty = tx = tz = 0

for m in range(jumlah_frame):
    buffer[:] = 0

    alfa_rad = alfa * np.pi / 180
    cos_a = np.cos(alfa_rad)
    sin_a = np.sin(alfa_rad)

    for i in range(size):
        print(
            'frame number', str(m),
            ', alfa beta =', alfa, beta,
            'voxels in row', i, '.'
        )

        for j in range(size):
            for k in range(size):
                if model_asli[i, j, k].sum() > 0:
                    
                    # ROTASI Z
                    x2 = int(cos_a*(j-cx) - sin_a*(i-cy) + cx)
                    y2 = int(sin_a*(j-cx) + cos_a*(i-cy) + cy)
                    z2 = k

                    if 0 <= y2 < size and 0 <= x2 < size and 0 <= z2 < size:
                        buffer[y2, x2, z2] = model_asli[i, j, k]


    print('Saving the result as a .npy file.')
    np.save(f"renders/{name}_{m:02d}.npy", buffer)
    alfa += delta_alfa

print("Selesai")
