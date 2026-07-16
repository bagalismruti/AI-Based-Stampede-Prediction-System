import cv2
import numpy as np

def detect_people(model, frame):
    results = model(frame)[0]

    people = 0
    coords = []
    heatmap = np.zeros_like(frame, dtype=np.uint8)

    for box in results.boxes:
        if int(box.cls) == 0:
            people += 1
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            coords.append((x1, y1, x2, y2))

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, "Person", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            heatmap[y1:y2, x1:x2] += 50

    heatmap = cv2.GaussianBlur(heatmap, (25, 25), 0)
    heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

    frame = cv2.addWeighted(frame, 0.7, heatmap_colored, 0.3, 0)

    return frame, people, coords