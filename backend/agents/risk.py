AREA_MAP = {
    "small": 200,
    "medium": 600,
    "large": 1200
}

def detect_area(coords, frame):
    if len(coords) > 0:
        min_x = min([c[0] for c in coords])
        max_x = max([c[2] for c in coords])
        min_y = min([c[1] for c in coords])
        max_y = max([c[3] for c in coords])

        spread_area = (max_x - min_x) * (max_y - min_y)
    else:
        spread_area = 1

    frame_area = frame.shape[0] * frame.shape[1]
    ratio = spread_area / frame_area

    if ratio < 0.2:
        return "small"
    elif ratio < 0.5:
        return "medium"
    else:
        return "large"


def classify_risk(people, area_type):
    effective_area = AREA_MAP[area_type]
    density = people / effective_area

    if density < 0.005:
        return "SAFE"
    elif density < 0.015:
        return "WARNING"
    else:
        return "CRITICAL"