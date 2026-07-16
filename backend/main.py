from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import cv2
import os
import tempfile
import base64
import asyncio

from ultralytics import YOLO

# 🔹 AGENTS IMPORT
from backend.agents.perception import detect_people
from backend.agents.risk import detect_area, classify_risk
from backend.agents.decision import decide_action
from backend.agents.action import trigger_actions

app = FastAPI()

# ✅ Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "../static")
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/frontend", StaticFiles(directory=FRONTEND_DIR), name="frontend")

@app.get("/")
def home():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

# ✅ Load Model
model = YOLO("yolov8m.pt")


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()

    cap = None
    temp_path = None

    try:
        # 🔹 Receive config
        config = await ws.receive_json()
        mode = config.get("mode", "webcam")

        # =========================
        # 🎥 INPUT HANDLING
        # =========================
        if mode == "webcam":
            cap = cv2.VideoCapture(0)

        elif mode == "video":

            print("📥 Receiving video...")

            video_bytes = b""

            while True:
                try:
                    message = await ws.receive()
                except RuntimeError:
                    print("🔌 Disconnected during upload")
                    return

                if "bytes" in message:
                    video_bytes += message["bytes"]

                elif "text" in message:
                    if message["text"] == "END_VIDEO":
                        print("✅ Video received")
                        break
                    if message["text"] == "STOP":
                        return

            # 🔹 Save video
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
            temp_file.write(video_bytes)
            temp_file.close()

            temp_path = temp_file.name
            cap = cv2.VideoCapture(temp_path)

            if not cap.isOpened():
                print("❌ Cannot open video")
                await ws.send_json({"error": "Video not supported"})
                return

        else:
            await ws.send_json({"error": "Invalid mode"})
            return

        # =========================
        # 🔁 MAIN LOOP
        # =========================
        while True:

            # 🔴 STOP handling
            try:
                msg = await asyncio.wait_for(ws.receive_text(), timeout=0.001)
                if msg == "STOP":
                    print("🛑 Stop signal received")
                    break
            except asyncio.TimeoutError:
                pass
            except:
                break

            if not cap or not cap.isOpened():
                break

            ret, frame = cap.read()

            # 🔥 FIX: don't break immediately
            if not ret:
                await asyncio.sleep(0.03)
                continue

            try:
                frame = cv2.resize(frame, (640, 360))
            except:
                continue

            # =========================
            # 🤖 AGENT PIPELINE
            # =========================
            frame, people, coords = detect_people(model, frame)
            area_type = detect_area(coords, frame)
            risk = classify_risk(people, area_type)
            decision = decide_action(risk)
            trigger_actions(decision, people)

            entry = decision["entry"]
            exit = decision["exit"]

            # =========================
            # 🖥️ OVERLAY
            # =========================
            cv2.putText(frame, f"People: {people}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.putText(frame, f"Risk: {risk}", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            cv2.putText(frame, f"Area: {area_type}", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            # =========================
            # 📡 SEND TO FRONTEND
            # =========================
            _, buffer = cv2.imencode(".jpg", frame)
            frame_base64 = base64.b64encode(buffer).decode("utf-8")

            await ws.send_json({
                "people": people,
                "risk": risk,
                "entry_gate": entry,
                "exit_gate": exit,
                "frame": frame_base64,
                "area": area_type
            })

    except WebSocketDisconnect:
        print("🔌 Client disconnected")

    finally:
        if cap:
            cap.release()

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        print("🧹 Resources released")