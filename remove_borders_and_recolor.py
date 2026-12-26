"""
remove_borders_and_recolor.py
-----------------------------

Given a black/white map (white territories separated by black outlines),
this script removes the outlines, expands the white blobs so they touch,
and assigns each region a unique color from its neighbors.

Requires: scikit-image, numpy, matplotlib
"""

import numpy as np
import matplotlib.pyplot as plt
from skimage import io, color, morphology, measure
from skimage.segmentation import relabel_sequential
import random
import logging

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s | %(levelname)s | %(message)s")


def remove_borders_and_recolor(image_path, min_region_size=50, debug=True):
    # Step 1. Load and binarize
    logging.info(f"Loading image: {image_path}")
    img = io.imread(image_path)
    if img.ndim == 3:
        gray = color.rgb2gray(img)
    else:
        gray = img / 255.0

    binary = gray > 0.5  # white = True
    logging.debug(f"Binary map created with shape {binary.shape}")

    # Step 2. Label the white blobs
    labels = measure.label(binary, connectivity=1)
    logging.info(f"Initial regions found: {labels.max()}")

    # Step 3. Remove very small regions (noise)
    props = measure.regionprops(labels)
    for p in props:
        if p.area < min_region_size:
            labels[labels == p.label] = 0
    labels = relabel_sequential(labels)[0]
    logging.info(f"Regions remaining after cleanup: {labels.max()}")

    # Step 4. Dilate regions to fill the black borders
    logging.info("Dilating each region to close gaps between them")
    filled = np.zeros_like(labels)
    for region_label in range(1, labels.max() + 1):
        mask = labels == region_label
        dilated = morphology.binary_dilation(mask, morphology.disk(1))
        filled[dilated] = region_label

    labels = filled
    logging.info("All black borders removed and regions expanded")



    # Step 5. Build adjacency list
    logging.info("Computing adjacency between regions")
    adjacencies = set()
    h, w = labels.shape
    for y in range(h - 1):
        for x in range(w - 1):
            current = labels[y, x]
            if current == 0:
                continue
            for nx, ny in [(x + 1, y), (x, y + 1)]:
                neighbor = labels[ny, nx]
                if neighbor != 0 and neighbor != current:
                    a, b = sorted((current, neighbor))
                    adjacencies.add((a, b))
    logging.info(f"Total adjacency pairs: {len(adjacencies)}")

    # Step 6. Graph coloring (simple greedy)
    logging.info("Assigning distinct colors to adjacent regions")
    adjacency_dict = {i: set() for i in range(1, labels.max() + 1)}
    for a, b in adjacencies:
        adjacency_dict[a].add(b)
        adjacency_dict[b].add(a)

    color_map = {}
    for region in sorted(adjacency_dict.keys()):
        neighbor_colors = {color_map.get(n) for n in adjacency_dict[region] if n in color_map}
        c = 1
        while c in neighbor_colors:
            c += 1
        color_map[region] = c
        logging.debug(f"Region {region} -> Color {c}")

    num_colors = max(color_map.values())
    logging.info(f"Used {num_colors} colors total")

    # Step 7. Convert to RGB image
    rng = np.random.default_rng(42)
    palette = np.array([rng.integers(0, 255, 3) for _ in range(num_colors + 1)])
    rgb = np.zeros((*labels.shape, 3), dtype=np.uint8)
    for region, c in color_map.items():
        rgb[labels == region] = palette[c]

    if debug:
        plt.figure(figsize=(10, 8))
        plt.imshow(rgb)
        plt.axis("off")
        plt.title("Recolored Map (Borders Removed)")
        plt.show()

    return rgb, labels, color_map, adjacencies


def remove_borders_and_recolor_random(
    image_path,
    save_path="roman_map_colored.png",
    min_region_size=50,
    dilate_radius=1,
    dilations=5,
    seed=None,
    debug=True
):
    """
    Load a black-outline / white-territory image, remove borders by dilating regions,
    then assign a random color to each region and save the RGB image.

    Parameters:
      - image_path: path to input b/w map (white territories, black outlines)
      - save_path: path to save the recolored RGB image
      - min_region_size: drop connected components smaller than this (noise filter)
      - dilate_radius: how much to dilate each region (morphology.disk(dilate_radius))
      - seed: optional integer seed for reproducible random colors
      - debug: if True, verbose logging

    Returns:
      (rgb_image (uint8), labeled_regions (2D int array), palette (N x 3 uint8 array))
    """
    logger = logging.getLogger("remove_borders_and_recolor")
    logger.setLevel(logging.DEBUG if debug else logging.INFO)

    logger.info(f"Loading image: {image_path}")
    img = io.imread(image_path)
    if img.ndim == 3:
        gray = color.rgb2gray(img)
    else:
        # assume already grayscale in 0..255 or 0..1
        if img.dtype == np.uint8:
            gray = img.astype(np.float32) / 255.0
        else:
            gray = img.astype(np.float32)

    # Binarize: white territories -> True
    binary = gray > 0.5
    logger.debug(f"Binary map created with shape {binary.shape}")

    # Label connected white regions
    labels = measure.label(binary, connectivity=1)
    logger.info(f"Initial regions found: {labels.max()}")

    # Remove small regions (noise)
    if min_region_size > 0:
        props = measure.regionprops(labels)
        removed = 0
        for p in props:
            if p.area < min_region_size:
                labels[labels == p.label] = 0
                removed += 1
        if removed:
            logger.info(f"Removed {removed} small regions (area < {min_region_size})")
        labels = relabel_sequential(labels)[0]
        logger.info(f"Regions after cleanup: {labels.max()}")

    # Step 4: Dilate each region so borders (thin black lines) are filled
    logger.info(f"Dilating each region with radius {dilate_radius} to remove borders")
    for dilation_count in range(dilations):
        h, w = labels.shape
        filled = np.zeros_like(labels, dtype=np.int32)
        struct = morphology.disk(dilate_radius)

        #shuffle so each territory gets visited in random order each time.
        region_labels = list(range(1, labels.max() + 1))
        random.shuffle(region_labels)

        for region_label in region_labels:

            mask = (labels == region_label)
            if not mask.any():
                continue
            dilated = morphology.binary_dilation(mask, struct)
            filled[dilated] = region_label
        labels = relabel_sequential(filled)[0]  # re-index to compact labels
        n_regions = labels.max()
        logger.info(f"After dilation/relabel: {n_regions} regions present")

        if n_regions == 0:
            logger.error("No regions found after dilation. Check your input image and threshold.")
            raise RuntimeError("No regions found")

    # -----------------------------
    # New: assign random colors to each region (simple approach)
    # -----------------------------
    logger.info("Assigning random colors to each region (no adjacency or graph-coloring)")

    rng = np.random.default_rng(seed)  # deterministic if seed given
    # Create a palette: index 0 reserved for background (white)
    palette = np.zeros((n_regions + 1, 3), dtype=np.uint8)
    palette[0] = np.array([255, 255, 255], dtype=np.uint8)  # background white

    # Generate random colors for region indices 1..n_regions
    # Avoid colors too dark or too close to white by sampling in [40, 220]
    for i in range(1, n_regions + 1):
        r, g, b = rng.integers(40, 221, size=3)
        palette[i] = np.array([r, g, b], dtype=np.uint8)
        if debug and (i <= 10 or i % 100 == 0):
            logger.debug(f"Region {i} -> color {palette[i].tolist()}")

    # Build RGB image by mapping label -> palette color
    rgb = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(1, n_regions + 1):
        rgb[labels == i] = palette[i]

    # Save result (headless)
    io.imsave(save_path, rgb)
    logger.info(f"Saved recolored map to {save_path}")

    return rgb, labels, palette

if __name__ == "__main__":
    image_path = r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD_two_colors.png"  # <-- your black/white map file
    save_path=r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\roman_map_colored.png"
    #rgb, labels, color_map, adj = remove_borders_and_recolor(image_path)
   # io.imsave(save_path, rgb)
    logging.info("Saved: roman_map_colored.png")

    rgb, labels, palette = remove_borders_and_recolor_random(
        image_path,
        save_path=save_path,
        min_region_size=20,
        dilate_radius=1,
        dilations=10,
        seed=42,
        debug=True )
