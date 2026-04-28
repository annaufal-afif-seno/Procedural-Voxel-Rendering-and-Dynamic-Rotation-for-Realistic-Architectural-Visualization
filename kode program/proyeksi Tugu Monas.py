
import numpy as np
import matplotlib.pyplot as plt
import os

# ======================================================
# Render 1 frame NPY
# ======================================================

def render_voxel_with_background(
    npy_path,
    save_path,
    bg_image,
    az=90,
    el=12,
    voxel_size=3,
    y_offset_ratio=0.10
):
    # ===== LOAD VOXEL =====
    voxel = np.load(npy_path)
    row, col, depth, _ = voxel.shape

    # ===== AMBIL VOXEL AKTIF =====
    filled = voxel[..., 0] > 0
    xs, ys, zs = np.where(filled)
    colors = voxel[xs, ys, zs] / 255.0

    
    fig = plt.figure(figsize=(5, 5))
    ax = fig.add_subplot(111, projection="3d")

    ax.scatter(xs, ys, zs, c=colors, s=voxel_size)

    ax.set_xlim(0, col)
    ax.set_ylim(0, row)
    ax.set_zlim(0, depth)

    ax.view_init(elev=el, azim=az)
    ax.set_axis_off()
    ax.set_box_aspect([1, 1, 1])

    fig.patch.set_alpha(0)
    ax.patch.set_alpha(0)

    tmp_path = "__temp.png"
    plt.savefig(tmp_path, dpi=200, bbox_inches="tight",
                pad_inches=0, transparent=True)
    plt.close()

    # ===== LOAD FOREGROUND =====
    fg = plt.imread(tmp_path)
    if fg.dtype != np.uint8:
        fg = (fg * 255).astype(np.uint8)

    # ===== FORCE RGB BACKGROUND =====
    bg = bg_image[..., :3].copy()

    h_bg, w_bg, _ = bg.shape
    h_fg, w_fg, _ = fg.shape

    # ===== RESIZE FG =====
    idx_h = (np.arange(h_bg) * (h_fg / h_bg)).astype(int).clip(0, h_fg - 1)
    idx_w = (np.arange(w_bg) * (w_fg / w_bg)).astype(int).clip(0, w_fg - 1)
    resized_fg = fg[idx_h[:, None], idx_w[None, :]]

    # ===== OFFSET KE BAWAH =====
    y_offset = int(h_bg * y_offset_ratio)

    y1 = max(0, y_offset)
    y2 = min(h_bg, y_offset + h_bg)

    fg_crop = resized_fg[0:(y2 - y1), :, :]

    # ===== ALPHA BLENDING =====
    if fg_crop.shape[2] == 4:
        alpha = fg_crop[..., 3] > 50
        bg[y1:y2][alpha] = fg_crop[..., :3][alpha]
    else:
        mask = np.sum(fg_crop, axis=2) > 0
        bg[y1:y2][mask] = fg_crop[mask]

    plt.imsave(save_path, bg)

    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    print(f"Saved: {save_path}")

# ======================================================
# Render SEMUA FRAME
# ======================================================

def render_all(
    npy_folder="renders",
    output_folder="frames_npy",
    bg_path="C:\\Users\\Pongo\\Downloads\\finaal komgraf projek bg\\background final.png"
):
    os.makedirs(output_folder, exist_ok=True)
    files = sorted([f for f in os.listdir(npy_folder) if f.endswith(".npy")])

    if not os.path.exists(bg_path):
        print("Background tidak ditemukan!")
        return

    background = plt.imread(bg_path)
    if background.dtype != np.uint8:
        background = (background * 255).astype(np.uint8)

    total_frames = len(files)

    for i, fname in enumerate(files):
        az = 90 + (360 / total_frames) * i

        render_voxel_with_background(
            npy_path=os.path.join(npy_folder, fname),
            save_path=os.path.join(output_folder, fname.replace(".npy", ".png")),
            bg_image=background,
            az=az,
            el=15,
            voxel_size=3,
            y_offset_ratio=0.10
        )

if __name__ == "__main__":
    render_all(
        npy_folder="renders",
        output_folder="frames_npy",
        bg_path="C:\\Users\\Pongo\\Downloads\\finaal komgraf projek bg\\background final.png"
    )
