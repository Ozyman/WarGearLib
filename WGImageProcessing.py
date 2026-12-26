import os
import cv2
import xml.etree.ElementTree as ET
import numpy as np
import datetime
import logging
import time
from pathlib import Path
from collections import defaultdict



"""
Usage example:
  extract_borders_from_outline(
      image_path="A_black_and_white_2D_digital_illustration_map_disp.png",
      territory_xml_in="roman_447_territories_wargear.xml",
      territory_xml_out="roman_447_with_borders_wargear.xml",
      debug=True,
      save_labeled_image="debug_labeled.png",
      save_adjacency_image="debug_adjacency.png",
      max_search_radius=12
  )
"""

def extract_borders_from_outline(
    image_path,
    territory_xml_in,
    territory_xml_out,
    debug=True,
    save_labeled_image=None,
    save_adjacency_image=None,
    max_search_radius=12,
    progress_every_n_rows=200,
    min_component_area=20,
    log_to_file=None
):
    """
    Detect adjacent territories (share a border) from a black-outline / white-territories image,
    using territory centroids in the input XML to map image components to XML territory 'tid's.
    Writes the input XML back out with a <borders> element containing <border t1=".." t2=".."/> items.

    Parameters:
      - image_path: path to black-outline map (white territories, black lines)
      - territory_xml_in: path to XML with territory elements containing tids and xpos,ypos
      - territory_xml_out: path to save XML with borders added
      - debug: if True, prints/logs verbose debug statements
      - save_labeled_image: optional path to save a colored labeled-territories visualization
      - save_adjacency_image: optional path to save adjacency visualization (borders/centroids)
      - max_search_radius: if an XML centroid falls on a border pixel, search outward this many pixels
      - progress_every_n_rows: how often to emit progress update while scanning the image
      - min_component_area: ignore tiny connected components smaller than this (optional)
      - log_to_file: optional path to write a debug log file

    Returns:
      - adjacency_list: sorted list of (tid1, tid2) adjacency pairs
    """

    # ---------------------------
    # Logging setup
    # ---------------------------
    logger = logging.getLogger("extract_borders")
    logger.setLevel(logging.DEBUG if debug else logging.INFO)
    logger.handlers = []  # reset handlers to avoid duplicate logs

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    stream_h = logging.StreamHandler()
    stream_h.setFormatter(formatter)
    logger.addHandler(stream_h)
    if log_to_file:
        fh = logging.FileHandler(log_to_file, mode="w")
        fh.setFormatter(formatter)
        logger.addHandler(fh)

    start_time = time.time()
    logger.info("Starting border extraction")
    logger.debug(f"Parameters: image_path={image_path}, xml_in={territory_xml_in}, xml_out={territory_xml_out}, "
                 f"save_labeled_image={save_labeled_image}, save_adjacency_image={save_adjacency_image}, "
                 f"max_search_radius={max_search_radius}")

    # ---------------------------
    # 1) Load image
    # ---------------------------
    img_path = Path(image_path)
    if not img_path.exists():
        logger.error(f"Image file not found: {image_path}")
        raise FileNotFoundError(image_path)

    img_gray = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
    if img_gray is None:
        logger.error("cv2.imread returned None; file may be unreadable or path is wrong")
        raise RuntimeError("Image load failed")

    H, W = img_gray.shape[:2]
    logger.info(f"Loaded image: {image_path} (width={W}, height={H})")
    logger.debug(f"Image dtype: {img_gray.dtype}, min/max pixel values: {int(img_gray.min())}/{int(img_gray.max())}")

    # ---------------------------
    # 2) Threshold to binary territories
    #    White territories -> 255, black borders -> 0
    # ---------------------------
    # Use a high threshold because outlines are near-black and territories/sea are white.
    _, bw = cv2.threshold(img_gray, 250, 255, cv2.THRESH_BINARY)
    logger.debug("Applied binary threshold at 250 (white -> 255, black -> 0)")

    # Optional: small morphological closing to fix tiny gaps in outlines (commented out by default)
    # If you have tiny artifact gaps in the outlines that cause components to merge with the outside,
    # set close_kernel_size > 0 and uncomment the lines below.
    # close_kernel_size = 1
    # if close_kernel_size > 0:
    #     logger.debug(f"Applying morphological closing with kernel size {close_kernel_size}")
    #     kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_kernel_size, close_kernel_size))
    #     bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, kernel)

    # ---------------------------
    # 3) Connected components labeling
    #    We label the white regions (territories) as components.
    # ---------------------------
    # connectedComponentsWithStats expects foreground >0
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(bw, connectivity=8)
    logger.info(f"connectedComponents found {num_labels} labels (including background 0)")

    # Stats: stats[label] = [x, y, w, h, area]
    # centroids[label] = (cx, cy)
    logger.debug(f"Sample stats for label 0 (background): {stats[0] if num_labels>0 else 'N/A'}")
    if num_labels <= 1:
        logger.error("No components found in the image. Check the thresholding step.")
        raise RuntimeError("No components found")

    # ---------------------------
    # 4) Identify edge-touching labels (likely background or outside map)
    # ---------------------------
    # All labels that touch the image edges: first/last rows or columns
    edge_labels = set(np.unique(np.concatenate([
        labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]
    ])))
    logger.info(f"Found {len(edge_labels)} labels touching the image edge (sample: {list(edge_labels)[:10]})")

    # Build set of valid interior labels to be considered real territories
    all_labels = set(range(1, num_labels))  # omit 0 (background)
    valid_labels = sorted(list(all_labels - edge_labels))
    logger.info(f"Valid interior labels (excluding edge-touching) count: {len(valid_labels)}")

    # Optionally exclude tiny components (noise)
    if min_component_area > 0:
        before = len(valid_labels)
        valid_labels = [lab for lab in valid_labels if stats[lab, cv2.CC_STAT_AREA] >= min_component_area]
        after = len(valid_labels)
        logger.info(f"Filtered tiny components (area < {min_component_area}): {before} -> {after}")

    # ---------------------------
    # 5) Parse XML and map XML 'tid's to image labels via centroids
    # ---------------------------
    xml_path = Path(territory_xml_in)
    if not xml_path.exists():
        logger.error(f"Territory XML not found: {territory_xml_in}")
        raise FileNotFoundError(territory_xml_in)

    tree = ET.parse(str(xml_path))
    root = tree.getroot()

    # Determine territory elements (flexible: accept 'territory' anywhere)
    terr_elems = root.findall(".//territory")
    logger.info(f"Found {len(terr_elems)} territory elements in XML")

    # label -> tid (xml) mapping
    label_to_tid = dict()
    tid_to_label = dict()
    unmapped_tids = []
    multiple_tids_per_label = defaultdict(list)

    def get_coord_from_elem(elem):
        # Accept several attribute name conventions
        for ax, ay in (("xpos", "ypos"), ("x", "y"), ("cx", "cy")):
            sx = elem.attrib.get(ax)
            sy = elem.attrib.get(ay)
            if sx is not None and sy is not None:
                try:
                    return int(round(float(sx))), int(round(float(sy)))
                except Exception:
                    # skip if parse error
                    pass
        # fallback: try attributes id/centroid etc - return None if not found
        return None

    # Map each territory element to a component label
    logger.debug("Mapping XML territory centroids to image labels (may search around centroid if necessary)")
    for idx, elem in enumerate(terr_elems):
        tid_attr = elem.attrib.get("tid") or elem.attrib.get("id") or str(idx)
        try:
            tid = int(tid_attr)
        except:
            tid = idx
        coords = get_coord_from_elem(elem)
        if coords is None:
            logger.warning(f"Territory tid={tid}: no xpos/ypos found in XML element; skipping mapping for this element.")
            unmapped_tids.append(tid)
            continue

        x, y = coords
        if not (0 <= x < W and 0 <= y < H):
            logger.warning(f"Territory tid={tid}: centroid {x,y} out of image bounds ({W},{H}); skipping.")
            unmapped_tids.append(tid)
            continue

        label_at_point = int(labels[y, x])
        logger.debug(f"Territory tid={tid} centroid at ({x},{y}) -> image label {label_at_point}")

        chosen_label = None
        # If we got a good interior label directly, use it
        if label_at_point != 0 and label_at_point in valid_labels:
            chosen_label = label_at_point
        else:
            # Search outward in increasing square radius for nearest valid label (to handle centroid-on-border)
            found = False
            for r in range(1, max_search_radius + 1):
                x0 = max(0, x - r)
                x1 = min(W - 1, x + r)
                y0 = max(0, y - r)
                y1 = min(H - 1, y + r)
                # sample border of the square to reduce checks
                # top row
                labels_sample = np.unique(labels[y0:y1+1, x0:x1+1])
                # prefer a valid label
                candidates = [int(lab) for lab in labels_sample if lab in valid_labels]
                if candidates:
                    chosen_label = candidates[0]
                    logger.debug(f"tid={tid}: found nearby valid label {chosen_label} at radius {r} (candidates sample={candidates[:6]})")
                    found = True
                    break
            if not found:
                logger.warning(f"tid={tid}: centroid fell on border or background and no valid nearby label found within radius {max_search_radius}.")
                unmapped_tids.append(tid)

        if chosen_label is not None:
            # If multiple tids map to same label, record it (rare but possible if XML has duplicate centroids)
            if chosen_label in label_to_tid:
                logger.warning(f"Label {chosen_label} was already mapped to tid {label_to_tid[chosen_label]}; now also mapping tid {tid} -> possible collision.")
                multiple_tids_per_label[chosen_label].append(tid)
            else:
                label_to_tid[chosen_label] = tid
            tid_to_label[tid] = chosen_label

    logger.info(f"Mapping complete: mapped {len(label_to_tid)} image labels to XML tids; "
                f"{len(unmapped_tids)} XML tids left unmapped; {len(multiple_tids_per_label)} labels have multiple tids")

    # ---------------------------
    # 6) Build adjacency by scanning neighbor pixels (4-neighbors)
    # ---------------------------
    logger.info("Scanning image to detect adjacency between labeled components (this may take a moment)...")
    adjacency_pairs = set()
    h, w = labels.shape

    # We'll vectorize horizontally/vertically comparisons to reduce Python loop overhead where possible,
    # but include debug progress prints.
    rows = h
    cols = w

    # Horizontal neighbors (x, x+1)
    for y in range(rows):
        if (y % progress_every_n_rows) == 0:
            logger.debug(f"Progress: scanning row {y+1}/{rows}")
        row = labels[y]
        # compare adjacent columns
        left = row[:-1]
        right = row[1:]
        diff_mask = (left != right)
        if not np.any(diff_mask):
            continue
        # indices where adjacency occurs
        xs = np.where(diff_mask)[0]
        for xi in xs:
            a = int(left[xi])
            b = int(right[xi])
            if a == b or a == 0 or b == 0:
                continue
            # Only record adjacency when both labels were mapped to tids
            if a in label_to_tid and b in label_to_tid:
                t1 = label_to_tid[a]
                t2 = label_to_tid[b]
                if t1 != t2:
                    adjacency_pairs.add(tuple(sorted((t1, t2))))
    # Vertical neighbors (y, y+1)
    for x in range(cols):
        col = labels[:, x]
        top = col[:-1]
        bottom = col[1:]
        diff_mask = (top != bottom)
        if not np.any(diff_mask):
            continue
        ys = np.where(diff_mask)[0]
        for yi in ys:
            a = int(top[yi])
            b = int(bottom[yi])
            if a == b or a == 0 or b == 0:
                continue
            if a in label_to_tid and b in label_to_tid:
                t1 = label_to_tid[a]
                t2 = label_to_tid[b]
                if t1 != t2:
                    adjacency_pairs.add(tuple(sorted((t1, t2))))

    adjacency_list = sorted(list(adjacency_pairs))
    logger.info(f"Detected {len(adjacency_list)} unique adjacency (border) pairs between mapped territories")
    if len(adjacency_list) == 0:
        logger.warning("No adjacency pairs detected. This usually means centroids didn't map to labels, "
                       "or valid_labels set is empty. Check earlier debug warnings.")

    # Show a small sample of adjacency for debugging
    sample_show = adjacency_list[:20]
    logger.debug(f"Sample adjacency pairs (first {len(sample_show)}): {sample_show}")

    # ---------------------------
    # 7) Append <borders> block to XML and save
    # ---------------------------
    logger.debug("Appending <borders> element to XML root")
    borders_parent = ET.Element("borders")
    for t1, t2 in adjacency_list:
        b = ET.Element("border")
        b.set("t1", str(t1))
        b.set("t2", str(t2))
        borders_parent.append(b)

    # Attach to root. If there was already a <borders> element, remove it first to avoid duplicates
    existing_borders = root.find("borders")
    if existing_borders is not None:
        logger.debug("Found existing <borders> element in XML - it will be replaced with newly computed borders")
        root.remove(existing_borders)
    root.append(borders_parent)

    # Pretty-save XML using ElementTree write
    ET.register_namespace("", "")  # to avoid xmlns attribute noise
    out_path = Path(territory_xml_out)
    tree.write(str(out_path), encoding="utf-8", xml_declaration=True)
    logger.info(f"Wrote XML with borders to {out_path}")

    # ---------------------------
    # 8) Optionally save debug visualizations
    #    - labeled image (random color per label)
    #    - adjacency image (centroids and lines joining adjacent territories)
    # ---------------------------
    if save_labeled_image:
        logger.debug("Generating labeled-color visualization")
        # map each valid label to a deterministic color
        rng = np.random.RandomState(42)
        color_map = np.zeros((num_labels, 3), dtype=np.uint8)
        for lab in valid_labels:
            color_map[lab] = rng.randint(64, 255, size=3)  # avoid very dark colors
        # background 0 -> white for clarity
        color_map[0] = np.array([255, 255, 255], dtype=np.uint8)
        labeled_rgb = color_map[labels]
        cv2.imwrite(str(save_labeled_image), labeled_rgb)
        logger.info(f"Saved labeled image to {save_labeled_image}")

    if save_adjacency_image:
        logger.debug("Generating adjacency visualization (centroids and connecting lines)")
        # base: color-coded labeled image or a grayscale base
        base = cv2.cvtColor(img_gray, cv2.COLOR_GRAY2BGR)
        # draw centroids and lines
        for lab, tid in label_to_tid.items():
            cx, cy = centroids[lab]
            cx_i, cy_i = int(round(cx)), int(round(cy))
            cv2.circle(base, (cx_i, cy_i), 3, (0, 0, 255), -1)
            cv2.putText(base, str(tid), (cx_i + 3, cy_i - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 255), 1)

        # draw some adjacency lines (semi-transparent by drawing in bright color)
        for t1, t2 in adjacency_list:
            lab1 = tid_to_label.get(t1)
            lab2 = tid_to_label.get(t2)
            if lab1 is None or lab2 is None:
                continue
            c1 = tuple(map(int, map(round, centroids[lab1])))
            c2 = tuple(map(int, map(round, centroids[lab2])))
            cv2.line(base, c1, c2, (0, 255, 0), 1)

        cv2.imwrite(str(save_adjacency_image), base)
        logger.info(f"Saved adjacency visualization to {save_adjacency_image}")

    elapsed = time.time() - start_time
    logger.info(f"Done. Elapsed {elapsed:.1f}s. Mapped labels -> tid: {len(label_to_tid)}. "
                f"Adjacency pairs: {len(adjacency_list)}. Unmapped tids: {len(unmapped_tids)}")

    # Return adjacency to the caller for inspection if needed
    return adjacency_list

def generate_territory_xml(
    png_file,
    xml_file,
    board_id="9890",
    preview_file=None,
    black_thresh=120,          # 0..255: how "dark" a boundary pixel is
    dilate_iters=12,           # thicken boundaries to close gaps
    min_area=10              # ignore tiny specks
):
    """
    Segment territories by removing dark boundary lines, then use connected components for centroids.
    - If xml_file (or preview_file) is relative, it is saved next to png_file.
    - preview_file can be any name; if it lacks a valid image extension, we auto-append '_preview.png'.
    """

    # ---------- Resolve output paths ----------
    if not os.path.isabs(xml_file):
        png_dir = os.path.dirname(os.path.abspath(png_file))
        xml_file = os.path.join(png_dir, xml_file)

    if preview_file:
        if not os.path.isabs(preview_file):
            png_dir = os.path.dirname(os.path.abspath(png_file))
            preview_file = os.path.join(png_dir, preview_file)
        valid_exts = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")
        if not preview_file.lower().endswith(valid_exts):
            preview_file = os.path.splitext(preview_file)[0] + "_preview.png"

    # ---------- Load ----------
    img = cv2.imread(png_file)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {png_file}")
    h, w = img.shape[:2]

    # ---------- 1) Detect boundary (near-black) pixels ----------
    # Any pixel below black_thresh in all channels is treated as boundary ink.
    # Increase black_thresh (e.g., 70–90) if anti-aliased lines are missed.
    boundary_mask = cv2.inRange(img, (0, 0, 0), (black_thresh, black_thresh, black_thresh))

    # Thicken/close gaps in the boundary so regions are sealed.
    if dilate_iters > 0:
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        boundary_mask = cv2.dilate(boundary_mask, kernel, iterations=dilate_iters)

    # ---------- 2) Compute "non-boundary" mask (candidate territory pixels) ----------
    non_boundary = cv2.bitwise_not(boundary_mask)  # 255 = not boundary

    # ---------- 3) Remove the outside background via flood fill from edges ----------
    # We flood the non-boundary mask starting from (0,0) (and edges) to mark outside as background.
    flood = non_boundary.copy()
    # Flood fill expects a mask that is 2 larger in each dimension
    ff_mask = np.zeros((h + 2, w + 2), dtype=np.uint8)
    # Fill from the four corners; add more seeds along the frame if needed.
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        # Only try if the seed is currently non-boundary
        if flood[seed[1], seed[0]] != 0:
            cv2.floodFill(flood, ff_mask, seedPoint=seed, newVal=0)

    # Now 'flood' has 255 for interior (territory) pixels and 0 elsewhere.
    territory_mask = flood

    # Optional small-clean: remove tiny specks before components
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    territory_mask = cv2.morphologyEx(territory_mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # ---------- 4) Connected components for centroids ----------
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(territory_mask, connectivity=8)
    # labels: 0 = background. For each i>=1: stats[i] = [x,y,w,h,area], centroids[i] = (cx,cy)

    # ---------- 5) Build XML ----------
    root = ET.Element("territories")
    tid_counter = 0

    # Prepare preview drawing if requested
    draw_img = img.copy() if preview_file else None

    for i in range(1, num_labels):
        x, y, w2, h2, area = stats[i]
        if area < min_area:
            continue

        cx, cy = centroids[i]
        cx_i, cy_i = int(round(cx)), int(round(cy))

        tid_counter += 1
        name = f"Territory_{tid_counter}"

        ET.SubElement(root, "territory", {
            "id": str(tid_counter),
            "tid": str(tid_counter),
            "boardid": board_id,
            "name": name,
            "xpos": str(cx_i),
            "ypos": str(cy_i),
            "max_units": "0",
            "scenario_type": "0",
            "scenario_seat": "0",
            "scenario_units": "0",
            "unit_placement": "Enabled"
        })

        if draw_img is not None:
            cv2.circle(draw_img, (cx_i, cy_i), 4, (0, 0, 255), -1)

    tree = ET.ElementTree(root)
    tree.write(xml_file, encoding="utf-8", xml_declaration=True)

    if preview_file:
        cv2.imwrite(preview_file, draw_img)
        print(f"Preview image saved to {preview_file}")

    print(f"Processed {tid_counter} territories.")
    print(f"XML saved to {xml_file}")



if __name__ == "__main__":
    # Example usage
    #input_png = r"C:\Users\paul\Desktop\wargear development\midwest\Mid_West_board_1.png"   # Replace with your PNG file
    #timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    #output_xml = f"territories_{timestamp}.xml"

    #generate_territory_xml(input_png, output_xml, preview_file="centroids.png")


    image_path = r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD_board_cleanedup.png"
    territory_xml_in = r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117 AD.xml"
    territory_xml_out = r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD-out.xml"
    save_labeled_image_path = r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD_board_labeled.png"
    save_adjacency_image_path = r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD_board_adjacency.png"
    log_file= r"C:\Users\paul\Desktop\wargear development\Roman Empire - ChatGPT\117AD.log"
    extract_borders_from_outline(
        image_path,
        territory_xml_in,
        territory_xml_out,
        debug=True,
        save_labeled_image=save_labeled_image_path,
        save_adjacency_image=save_adjacency_image_path,
        max_search_radius=12,
        progress_every_n_rows=200,
        min_component_area=20,
        log_to_file=log_file)
