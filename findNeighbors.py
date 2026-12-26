
import random


import cv2
import numpy as np
import xml.etree.ElementTree as ET
from scipy import ndimage
import logging

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s | %(levelname)s | %(message)s")


def first_attempt():
    # 1. Load the image
    input_path = "input_map.png"  # black & white image with black borders
    img = cv2.imread(input_path, cv2.IMREAD_GRAYSCALE)

    # 2. Threshold to make sure it's binary (0 = border, 255 = territory)
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)

    # 3. Invert so territories are 1, borders are 0
    inverted = cv2.bitwise_not(binary)

    # 4. Label connected regions (territories)
    labeled, num_labels = ndimage.label(inverted)
    print(f"Detected {num_labels} regions")

    # 5. Assign random colors to each region initially
    colors = {}
    for label in range(1, num_labels + 1):
        colors[label] = [random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)]

    # --- Build adjacency map ---
    print("Building adjacency map...")
    adjacency = {i: set() for i in range(1, num_labels + 1)}

    # Use a 3x3 kernel to look at neighbors
    kernel = np.ones((3, 3), np.uint8)
    for label in range(1, num_labels + 1):
        mask = (labeled == label).astype(np.uint8)
        dilated = cv2.dilate(mask, kernel, iterations=1)
        border_pixels = np.logical_and(dilated, labeled != label)
        neighbor_labels = np.unique(labeled[border_pixels])
        for n in neighbor_labels:
            if n != 0 and n != label:
                adjacency[label].add(int(n))
                adjacency[int(n)].add(label)

    # --- Collision-fix pass ---
    print("Checking for adjacent color conflicts...")
    for label, neighbors in adjacency.items():
        for n in neighbors:
            if np.array_equal(colors[label], colors[n]):
                # Conflict: reassign this label a new color
                new_color = [random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)]
                # ensure it's different from neighbors' colors
                while any(np.array_equal(new_color, colors[n2]) for n2 in adjacency[label]):
                    new_color = [random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)]
                colors[label] = new_color
                print(f"Fixed color collision between {label} and {n}")

    # --- Create output image ---
    colored = np.zeros((img.shape[0], img.shape[1], 3), dtype=np.uint8)
    for label in range(1, num_labels + 1):
        colored[labeled == label] = colors[label]

    # 6. Save the result
    output_path = "colored_map_no_borders.png"
    cv2.imwrite(output_path, colored)
    print(f"Saved result to {output_path}")


def build_adjacency_from_image(image_path, xml_path, output_path=None, radius=3):
    """
    Build adjacency map for territories based on labeled regions in an image and centroid coordinates in XML.

    Args:
        image_path (str): Path to the labeled territory image.
        xml_path (str): Path to the XML file with <territory> elements.
        output_path (str, optional): If given, saves adjacency data to this path as XML.
        radius (int): Pixel radius around centroid to search for valid territory labels.

    Returns:
        dict[int, set[int]]: adjacency map {tid: set(neighbor_tids)}
    """

    # ---- Load XML ----
    logging.info(f"Loading XML: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()

    territories = []
    for t in root.findall("territory"):
        tid = int(t.get("tid"))
        xpos = int(t.get("xpos"))
        ypos = int(t.get("ypos"))
        name = t.get("name")
        territories.append({"tid": tid, "x": xpos, "y": ypos, "name": name})
    logging.info(f"Loaded {len(territories)} territories from XML")

    # ---- Load image ----
    logging.info(f"Loading image: {image_path}")
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    # Convert to binary (white = territory, black = borders)
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    inverted = cv2.bitwise_not(binary)
    labeled, num_labels = ndimage.label(inverted)
    logging.info(f"Detected {num_labels} connected regions in the map")

    # ---- Match XML centroids to image labels ----
    territory_labels = {}
    for t in territories:
        x, y = t["x"], t["y"]
        if y >= labeled.shape[0] or x >= labeled.shape[1]:
            logging.warning(f"Skipping {t['name']} (centroid out of bounds)")
            continue

        label = labeled[y, x]
        if label == 0:
            # Try expanding search radius to find nearby valid label
            found_label = None
            for r in range(1, radius + 1):
                y_min, y_max = max(0, y - r), min(labeled.shape[0], y + r + 1)
                x_min, x_max = max(0, x - r), min(labeled.shape[1], x + r + 1)
                region = labeled[y_min:y_max, x_min:x_max]
                candidates = np.unique(region[region > 0])
                if len(candidates) > 0:
                    found_label = int(candidates[0])
                    logging.debug(f"{t['name']} (tid={t['tid']}) found nearby label {found_label} at radius {r}")
                    break
            if found_label:
                label = found_label
            else:
                logging.warning(f"No label found for {t['name']} (tid={t['tid']}) near ({x},{y})")
                continue

        # Map label → tid
        if label in territory_labels.values():
            logging.warning(f"Label {label} already mapped; possible overlap.")
        territory_labels[t["tid"]] = label

    logging.info(f"Matched {len(territory_labels)} of {len(territories)} territories to labels")

    # ---- Build adjacency map ----
    logging.info("Building adjacency relationships...")
    adjacency = {tid: set() for tid in territory_labels.keys()}

    kernel = np.ones((3, 3), np.uint8)
    for tid, label in territory_labels.items():
        mask = (labeled == label).astype(np.uint8)
        dilated = cv2.dilate(mask, kernel, iterations=1)
        border_pixels = np.logical_and(dilated, labeled != label)
        neighbor_labels = np.unique(labeled[border_pixels])
        for n_label in neighbor_labels:
            if n_label == 0:
                continue
            neighbor_tids = [tid2 for tid2, l2 in territory_labels.items() if l2 == n_label]
            for nt in neighbor_tids:
                if nt != tid:
                    adjacency[tid].add(nt)

    logging.info("Adjacency computation complete.")
    total_links = sum(len(v) for v in adjacency.values()) // 2
    logging.info(f"Found {total_links} unique adjacency connections")

    # ---- Optional: Save as XML ----
    if output_path:
        logging.info(f"Writing adjacency XML: {output_path}")
        adj_root = ET.Element("borders")
        for tid, neighbors in adjacency.items():
            for n in neighbors:
                border = ET.SubElement(adj_root, "border", t1=str(tid), t2=str(n))
        ET.ElementTree(adj_root).write(output_path)
        logging.info("Adjacency XML saved successfully.")

    return adjacency


def build_wargear_borders(image_path, xml_path, output_path=None, radius=3):
    """
    Build a <borders> section for a Wargear XML file by detecting adjacency from a labeled map image.

    Args:
        image_path (str): Path to black/white map image.
        xml_path (str): Path to existing Wargear XML file.
        output_path (str, optional): Where to save updated XML with borders.
        radius (int): Search radius in pixels for finding a valid label around a centroid.

    Returns:
        dict[int, set[int]]: adjacency map {tid: set(neighbor_tids)}
    """

    # ---- Load and parse the XML ----
    logging.info(f"Loading Wargear XML: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()
    terr_root = root.find("territories")
    if terr_root is None:
        raise ValueError("No <territories> section found in XML")

    territories = []
    for t in terr_root.findall("territory"):
        tid = int(t.get("tid"))
        xpos = int(t.get("xpos"))
        ypos = int(t.get("ypos"))
        name = t.get("name")
        territories.append({"tid": tid, "x": xpos, "y": ypos, "name": name})
    logging.info(f"Loaded {len(territories)} territories")

    # ---- Load image ----
    logging.info(f"Loading image: {image_path}")
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not open {image_path}")

    # Convert to binary (white = territories)
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    inverted = cv2.bitwise_not(binary)
    labeled, num_labels = ndimage.label(inverted)
    logging.info(f"Detected {num_labels} connected regions")

    # ---- Match centroids to labels ----
    territory_labels = {}
    for t in territories:
        x, y = t["x"], t["y"]
        if y >= labeled.shape[0] or x >= labeled.shape[1]:
            logging.warning(f"{t['name']} (tid={t['tid']}) centroid out of bounds ({x},{y})")
            continue

        label = labeled[y, x]
        if label == 0:
            # expand search
            found_label = None
            for r in range(1, radius + 1):
                y_min, y_max = max(0, y - r), min(labeled.shape[0], y + r + 1)
                x_min, x_max = max(0, x - r), min(labeled.shape[1], x + r + 1)
                region = labeled[y_min:y_max, x_min:x_max]
                candidates = np.unique(region[region > 0])
                if len(candidates) > 0:
                    found_label = int(candidates[0])
                    logging.debug(f"Found nearby label {found_label} for {t['name']} at radius {r}")
                    break
            if found_label:
                label = found_label
            else:
                logging.warning(f"No valid label found for {t['name']} (tid={t['tid']})")
                continue
        territory_labels[t["tid"]] = label

    logging.info(f"Matched {len(territory_labels)} of {len(territories)} territories")

    # ---- Build adjacency map ----
    adjacency = {tid: set() for tid in territory_labels.keys()}
    kernel = np.ones((3, 3), np.uint8)
    logging.info("Building adjacency map...")

    for tid, label in territory_labels.items():
        mask = (labeled == label).astype(np.uint8)
        dilated = cv2.dilate(mask, kernel, iterations=1)
        border_pixels = np.logical_and(dilated, labeled != label)
        neighbor_labels = np.unique(labeled[border_pixels])
        for n_label in neighbor_labels:
            if n_label == 0:
                continue
            # find tid corresponding to n_label
            neighbor_tids = [t2 for t2, l2 in territory_labels.items() if l2 == n_label]
            for nt in neighbor_tids:
                if nt != tid:
                    adjacency[tid].add(nt)

    total_links = sum(len(v) for v in adjacency.values()) // 2
    logging.info(f"Found {total_links} unique adjacencies")

    # ---- Create <borders> element ----
    borders_elem = root.find("borders")
    if borders_elem is not None:
        logging.warning("Existing <borders> found — replacing it")
        root.remove(borders_elem)

    borders_elem = ET.SubElement(root, "borders")
    for tid, neighbors in adjacency.items():
        for n in sorted(neighbors):
            if tid < n:  # prevent duplicate bidirectional entries
                ET.SubElement(borders_elem, "border", t1=str(tid), t2=str(n))

    # ---- Save new XML ----
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        tree.write(output_path, encoding="utf-8", xml_declaration=True)
        logging.info(f"Updated Wargear XML with borders saved to {output_path}")

    return adjacency

import cv2
import numpy as np
import xml.etree.ElementTree as ET
import logging
import os

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s | %(levelname)s | %(message)s")

def build_wargear_borders_from_colored_map(image_path, xml_path, output_path=None, radius=3):
    """
    Given a color-filled territory map and a Wargear XML file, build adjacency based on color boundaries.

    Args:
        image_path (str): Path to colored map image.
        xml_path (str): Path to Wargear XML file.
        output_path (str, optional): Path to save updated XML with <borders>.
        radius (int): Radius around centroid to search for valid color if exact pixel doesn't match.

    Returns:
        dict[int, set[int]]: adjacency map {tid: set(neighbor_tids)}
    """

    # ---- Load XML ----
    logging.info(f"Loading Wargear XML: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()
    terr_root = root.find("territories")
    if terr_root is None:
        raise ValueError("No <territories> section found in XML")

    territories = []
    for t in terr_root.findall("territory"):
        tid = int(t.get("tid"))
        x, y = int(t.get("xpos")), int(t.get("ypos"))
        name = t.get("name")
        territories.append({"tid": tid, "x": x, "y": y, "name": name})
    logging.info(f"Loaded {len(territories)} territories")

    # ---- Load colored image ----
    logging.info(f"Loading image: {image_path}")
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not open {image_path}")
    h, w, _ = img.shape
    logging.info(f"Image size: {w}x{h}")

    # ---- Convert image to unique color labels ----
    reshaped = img.reshape((-1, 3))
    colors, inverse = np.unique(reshaped, axis=0, return_inverse=True)
    label_map = inverse.reshape((h, w))
    num_labels = len(colors)
    logging.info(f"Detected {num_labels} unique color regions")

    # ---- Match each XML territory to a color ----
    territory_colors = {}
    for t in territories:
        x, y = t["x"], t["y"]
        if not (0 <= x < w and 0 <= y < h):
            logging.warning(f"{t['name']} (tid={t['tid']}) centroid out of bounds ({x},{y})")
            continue

        label = label_map[y, x]
        if label == 0 and radius > 0:
            # Try searching nearby
            found_label = None
            for r in range(1, radius + 1):
                y_min, y_max = max(0, y - r), min(h, y + r + 1)
                x_min, x_max = max(0, x - r), min(w, x + r + 1)
                region = label_map[y_min:y_max, x_min:x_max]
                vals, counts = np.unique(region, return_counts=True)
                vals = vals[counts > 10]  # avoid noise
                if len(vals) > 0:
                    found_label = int(vals[0])
                    logging.debug(f"{t['name']} (tid={t['tid']}) found nearby label {found_label}")
                    break
            if found_label is not None:
                label = found_label
            else:
                logging.warning(f"{t['name']} (tid={t['tid']}) could not find valid region near centroid")
                continue

        if label in territory_colors.values():
            logging.warning(f"Color label {label} already mapped — possible overlap")
        territory_colors[t["tid"]] = label

    logging.info(f"Matched {len(territory_colors)} of {len(territories)} territories to color regions")

    # ---- Build adjacency map by checking neighboring pixels ----
    adjacency = {tid: set() for tid in territory_colors.keys()}
    logging.info("Building adjacency relationships...")

    # Shift arrays to find color boundaries
    shifts = [(1,0), (-1,0), (0,1), (0,-1)]
    for dy, dx in shifts:
        shifted = np.roll(label_map, shift=(dy, dx), axis=(0,1))
        mask = label_map != shifted
        y_idx, x_idx = np.where(mask)
        for y, x in zip(y_idx, x_idx):
            a, b = label_map[y, x], shifted[y, x]
            if a == b or a == 0 or b == 0:
                continue
            # map color labels to TIDs
            t1 = next((tid for tid, lbl in territory_colors.items() if lbl == a), None)
            t2 = next((tid for tid, lbl in territory_colors.items() if lbl == b), None)
            if t1 is not None and t2 is not None and t1 != t2:
                adjacency[t1].add(t2)
                adjacency[t2].add(t1)

    total_links = sum(len(v) for v in adjacency.values()) // 2
    logging.info(f"Found {total_links} unique adjacency pairs")

    # ---- Write new <borders> section ----
    borders_elem = root.find("borders")
    if borders_elem is not None:
        logging.warning("Replacing existing <borders> section")
        root.remove(borders_elem)

    borders_elem = ET.SubElement(root, "borders")
    for tid, neighbors in adjacency.items():
        for n in sorted(neighbors):
            if tid < n:
                ET.SubElement(borders_elem, "border", t1=str(tid), t2=str(n))

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        tree.write(output_path, encoding="utf-8", xml_declaration=True)
        logging.info(f"Updated XML saved to {output_path}")

    return adjacency


# if main
adj_map = build_wargear_borders_from_colored_map(
    image_path=r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\roman_map_colored.png",
    xml_path=r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD-out.xml",
    output_path=r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD-out-out.xml",
    radius=3
)
