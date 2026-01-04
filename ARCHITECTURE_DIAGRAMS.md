# 🎨 System Architecture Diagrams

## 📐 Complete System Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                         BROWSER (User Interface)                        │
│                      http://localhost:8501                              │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             │ User Actions
                             │ (Select video, Start/Stop, Configure teams)
                             ▼
┌────────────────────────────────────────────────────────────────────────┐
│                    STREAMLIT UI (stream_main.py)                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  • Video Selection Dropdown                                      │  │
│  │  • Team Configuration (Names, Colors)                            │  │
│  │  • Detection Parameters (Confidence, Thresholds)                 │  │
│  │  • Display Options (Keypoints, Palettes, Ball Track)             │  │
│  │  • Start/Stop/Reset Controls                                     │  │
│  │  • Live Stream Display                                           │  │
│  │  • Real-time Stats (FPS, Players, Ball, Keypoints)               │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             │ 1. GET /api/videos
                             │    (Fetch available videos)
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────────┐
│              PYTHON DETECTION (stream_detection.py)                     │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  StreamDetector Class:                                           │  │
│  │  • __init__(): Load YOLO models, config, tactical map            │  │
│  │  • detect_frame(): Process single frame                          │  │
│  │    ├─ YOLOv8L: Detect players, referee, ball                     │  │
│  │    ├─ YOLOv8M: Detect field keypoints                            │  │
│  │    ├─ Homography: Transform coords to tactical map               │  │
│  │    ├─ Team Prediction: Color-based team identification           │  │
│  │    ├─ Ball Tracking: Track ball position across frames           │  │
│  │    └─ Annotation: Draw bboxes, tactical map, stats               │  │
│  │  • reset_tracking(): Reset detection state                       │  │
│  │                                                                   │  │
│  │  Helper Functions:                                               │  │
│  │  • get_available_videos(): Fetch videos from Node.js             │  │
│  │  • stream_frames(): Generator for MJPEG stream                   │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             │ 2. GET /api/stream/:videoName
                             │    (Request MJPEG stream)
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────────┐
│              NODE.JS STREAM SERVER (stream_server.js)                   │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  Express Server (Port 3000):                                     │  │
│  │                                                                   │  │
│  │  Endpoints:                                                      │  │
│  │  • GET /api/videos                                               │  │
│  │    └─ List all videos from uploads/ directory                    │  │
│  │                                                                   │  │
│  │  • GET /api/stream/:videoName                                    │  │
│  │    └─ Stream video as MJPEG using FFmpeg                         │  │
│  │       ├─ Read video file                                         │  │
│  │       ├─ Convert to MJPEG format                                 │  │
│  │       ├─ Set quality (-q:v 5)                                    │  │
│  │       ├─ Set frame rate (-r 30)                                  │  │
│  │       └─ Pipe to HTTP response                                   │  │
│  │                                                                   │  │
│  │  • GET /api/stream-frames/:videoName                             │  │
│  │    └─ Stream frames with boundary markers                        │  │
│  │                                                                   │  │
│  │  • GET /health                                                   │  │
│  │    └─ Health check endpoint                                      │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             │ 3. Read video files
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────────┐
│                    VIDEO FILES (uploads/)                               │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  • demo_vid_1.mp4                                                │  │
│  │  • demo_vid_2.mp4                                                │  │
│  │  • your_custom_video.mp4                                         │  │
│  │  • ...                                                           │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Diagram

```
┌─────────┐
│  User   │ 1. Opens browser → http://localhost:8501
└────┬────┘
     │
     ▼
┌─────────────────┐
│  Streamlit UI   │ 2. Requests video list
└────┬────────────┘
     │
     ▼ HTTP GET /api/videos
┌─────────────────┐
│   Node.js       │ 3. Returns JSON list of videos
│   Server        │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Streamlit UI   │ 4. User selects video & clicks "Start"
└────┬────────────┘
     │
     ▼ HTTP GET /api/stream/video.mp4
┌─────────────────┐
│   Node.js       │ 5. FFmpeg converts video → MJPEG stream
│   Server        │    --frame\r\n
│                 │    Content-Type: image/jpeg\r\n\r\n
│                 │    <JPEG DATA>
│                 │    --frame\r\n ...
└────┬────────────┘
     │
     ▼ MJPEG Stream over HTTP
┌─────────────────┐
│  StreamDetector │ 6. OpenCV reads frames from stream
│  (Python)       │    while True:
│                 │        ret, frame = cap.read()
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  YOLO Models    │ 7. Detect players, keypoints, ball
│  (YOLOv8)       │    - Players: YOLOv8L
│                 │    - Keypoints: YOLOv8M
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Team Predict   │ 8. Analyze colors → Predict teams
│  (Color-based)  │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Homography     │ 9. Transform coords → Tactical map
│  Transform      │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Ball Tracking  │ 10. Track ball across frames
│                 │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Annotation     │ 11. Draw bboxes, tactical map, stats
│                 │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Streamlit UI   │ 12. Display annotated frame
│                 │     Update stats (FPS, players, ball)
└─────────────────┘
```

---

## 🎭 Frame Processing Pipeline

```
┌────────────────────────────────────────────────────────────────┐
│  INPUT: Raw Frame from MJPEG Stream (BGR, HxWxC)               │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 1: YOLO Detection                                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  YOLOv8L Players:                                        │  │
│  │  Input: frame                                            │  │
│  │  Output: bboxes_p, labels_p, confs_p                     │  │
│  │    • Label 0: Player                                     │  │
│  │    • Label 1: Referee                                    │  │
│  │    • Label 2: Ball                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  YOLOv8M Keypoints:                                      │  │
│  │  Input: frame                                            │  │
│  │  Output: bboxes_k, labels_k                              │  │
│  │    • 29 field keypoint classes                           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 2: Homography Calculation (if >= 4 keypoints)           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Input: detected_labels_src_pts (frame coords)           │  │
│  │         detected_labels_dst_pts (tactical map coords)    │  │
│  │  Output: homography_matrix (3x3)                         │  │
│  │  Algorithm: cv2.findHomography()                         │  │
│  │  Update: Only if keypoints displaced > tolerance         │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 3: Coordinate Transformation                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  For each player:                                        │  │
│  │    pt_src = (x_center, y_bottom)                         │  │
│  │    pt_dst = homography_matrix @ pt_src                   │  │
│  │                                                           │  │
│  │  For ball:                                               │  │
│  │    ball_src = (x_center, y_center)                       │  │
│  │    ball_dst = homography_matrix @ ball_src               │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 4: Team Prediction (Color-Based)                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  For each player bbox:                                   │  │
│  │    1. Extract center region of bbox                      │  │
│  │    2. Convert to PIL Image                               │  │
│  │    3. Reduce to web palette (216 colors)                 │  │
│  │    4. Get top N dominant colors (palette)                │  │
│  │    5. Convert to L*a*b* color space                      │  │
│  │    6. Calculate deltaE distance to team colors           │  │
│  │    7. Vote for closest team per color                    │  │
│  │    8. Assign team by majority vote                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 5: Ball Tracking                                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  If ball detected:                                       │  │
│  │    If track exists:                                      │  │
│  │      If distance < threshold:                            │  │
│  │        Append to track                                   │  │
│  │      Else:                                               │  │
│  │        Reset track                                       │  │
│  │    Else:                                                 │  │
│  │      Start new track                                     │  │
│  │                                                           │  │
│  │  If ball NOT detected:                                   │  │
│  │    nbr_frames_no_ball++                                  │  │
│  │    If nbr_frames_no_ball > threshold:                    │  │
│  │      Reset track                                         │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 6: Frame Annotation                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Draw player bboxes with team colors                  │  │
│  │  2. Draw team names above bboxes                         │  │
│  │  3. Draw color palettes next to bboxes (optional)        │  │
│  │  4. Draw referee/ball bboxes in white                    │  │
│  │  5. Draw keypoint bboxes in black (optional)             │  │
│  │  6. Add FPS counter                                      │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 7: Tactical Map Annotation                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. For each player:                                     │  │
│  │     Draw circle at dst_pt with team color                │  │
│  │  2. For ball:                                            │  │
│  │     Draw red circle at ball_dst_pos                      │  │
│  │  3. Draw ball tracking polyline                          │  │
│  │  4. Add "Tactical Map" title                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  STEP 8: Combine Frame + Tactical Map                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Add borders to annotated frame                       │  │
│  │  2. Add borders to tactical map                          │  │
│  │  3. Resize tactical map to match frame height            │  │
│  │  4. Horizontal concatenation: [Frame | Map]              │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│  OUTPUT: Annotated Frame + Detection Stats                    │
│  • annotated_frame: Combined image (frame + tactical map)     │
│  • stats: {frame_count, fps, players_detected,                │
│           ball_detected, keypoints_detected,                  │
│           homography_available}                               │
└────────────────────────────────────────────────────────────────┘
```

---

## 🌐 Network Communication

```
┌──────────────────────────────────────────────────────────────────┐
│  HTTP MJPEG Streaming Protocol                                   │
└──────────────────────────────────────────────────────────────────┘

Client (Python):
    cap = cv2.VideoCapture("http://localhost:3000/api/stream/video.mp4")
    while True:
        ret, frame = cap.read()
           │
           │ HTTP Request
           ▼
Server (Node.js):
    res.writeHead(200, {
        'Content-Type': 'multipart/x-mixed-replace; boundary=frame'
    })
    
    ffmpeg(videoPath)
        .outputOptions(['-f mjpeg', '-q:v 5', '-r 30'])
        .pipe(res)
           │
           │ HTTP Response
           ▼
    
Stream Format:
    --frame\r\n
    Content-Type: image/jpeg\r\n
    Content-Length: 15234\r\n\r\n
    <JPEG BINARY DATA (15234 bytes)>
    \r\n
    --frame\r\n
    Content-Type: image/jpeg\r\n
    Content-Length: 15456\r\n\r\n
    <JPEG BINARY DATA (15456 bytes)>
    \r\n
    --frame\r\n
    ...
           │
           │ Continuous stream
           ▼
Client parses boundary markers and extracts JPEG frames
```

---

## 📊 Component Interaction Sequence

```
┌─────┐     ┌──────────┐     ┌────────┐     ┌──────┐     ┌───────┐
│User │     │Streamlit │     │Detector│     │Node.js│     │FFmpeg│
└──┬──┘     └────┬─────┘     └───┬────┘     └───┬───┘     └───┬───┘
   │             │                │               │             │
   │ Open browser│                │               │             │
   │────────────▶│                │               │             │
   │             │                │               │             │
   │             │ GET /api/videos│               │             │
   │             │───────────────────────────────▶│             │
   │             │                │               │             │
   │             │  Video list JSON               │             │
   │             │◀───────────────────────────────│             │
   │             │                │               │             │
   │Select video │                │               │             │
   │────────────▶│                │               │             │
   │             │                │               │             │
   │Start detect │                │               │             │
   │────────────▶│                │               │             │
   │             │                │               │             │
   │             │ Initialize     │               │             │
   │             │───────────────▶│               │             │
   │             │                │               │             │
   │             │ Load models ✓  │               │             │
   │             │◀───────────────│               │             │
   │             │                │               │             │
   │             │ GET /api/stream/video.mp4      │             │
   │             │────────────────────┬───────────▶│             │
   │             │                    │            │             │
   │             │                    │            │ Start FFmpeg│
   │             │                    │            │────────────▶│
   │             │                    │            │             │
   │             │    ╔═══════════════╧════════════╧═════════════╧═════╗
   │             │    ║        MJPEG Stream (continuous)               ║
   │             │    ╚═══════════════╤════════════╤═════════════╤═════╝
   │             │                    │            │             │
   │             │  Frame 1           │            │  MJPEG      │
   │             │◀───────────────────┴────────────◀─────────────│
   │             │                    │            │             │
   │             │ detect_frame()     │            │             │
   │             │───────────────────▶│            │             │
   │             │                    │            │             │
   │             │  Annotated frame   │            │             │
   │             │◀───────────────────│            │             │
   │             │                    │            │             │
   │Display frame│                    │            │  MJPEG      │
   │◀────────────│                    │            │◀─────────────│
   │             │                    │            │             │
   │             │  Frame 2           │            │             │
   │             │◀───────────────────┴────────────◀─────────────│
   │             │                    │            │             │
   │             │ detect_frame()     │            │             │
   │             │───────────────────▶│            │             │
   │             │                    │            │             │
   │             │  Annotated frame   │            │             │
   │             │◀───────────────────│            │             │
   │             │                    │            │             │
   │Display frame│                    │            │             │
   │◀────────────│                    │            │             │
   │             │                    │            │             │
   │   ...       │       ...          │     ...    │    ...      │
   │             │                    │            │             │
   │Stop detect  │                    │            │             │
   │────────────▶│                    │            │             │
   │             │                    │            │             │
   │             │ Close stream       │            │             │
   │             │───────────────────────────────▶ │             │
   │             │                    │            │             │
   │             │                    │            │ Kill FFmpeg │
   │             │                    │            │────────────▶│
   │             │                    │            │             │
```

---

## 🎯 File Dependency Graph

```
stream_main.py
    │
    ├─► imports stream_detection.py
    │       │
    │       ├─► imports cv2, numpy, ultralytics, etc.
    │       │
    │       └─► loads:
    │               • models/Yolo8L Players/weights/best.pt
    │               • models/Yolo8M Field Keypoints/weights/best.pt
    │               • config pitch dataset.yaml
    │               • config players dataset.yaml
    │               • pitch map labels position.json
    │               • tactical map.jpg
    │
    └─► makes HTTP requests to:
            └─► stream_server.js (port 3000)
                    │
                    ├─► /api/videos
                    │       └─► lists files from uploads/
                    │
                    └─► /api/stream/:videoName
                            └─► streams from uploads/:videoName
```

---

This completes the visual documentation! 🎨✨
