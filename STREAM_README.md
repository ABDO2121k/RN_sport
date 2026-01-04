# Football Analytics - Stream-Based Architecture

## 🎯 Project Overview

A **real-time stream-based** football analytics system that performs live player detection, team prediction, and tactical map visualization. This refactored architecture separates video streaming (Node.js) from ML detection (Python), enabling true stream processing without knowing video duration.

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                     STREAM-BASED ARCHITECTURE                    │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐         ┌──────────────────┐         ┌──────────────────┐
│   Node.js Server │ MJPEG   │  Python Detector │         │  Streamlit UI    │
│                  │────────▶│                  │────────▶│                  │
│  - FFmpeg Stream │  HTTP   │  - YOLOv8 Models │  Frames │  - Live Display  │
│  - Video Listing │         │  - Frame Process │         │  - Real-time     │
│  - MJPEG Output  │         │  - Team Predict  │         │  - Tactical Map  │
└──────────────────┘         └──────────────────┘         └──────────────────┘
       ▲                              │                            │
       │                              │                            │
    uploads/                     models/                      Detection
    directory                    (YOLO)                        Results
```

### Key Features

✅ **Stream-Only Processing**: No static video files, only live streams  
✅ **No Duration Knowledge**: Works with infinite/continuous streams  
✅ **Separation of Concerns**: Node.js handles streaming, Python handles ML  
✅ **Real-Time Detection**: Frame-by-frame processing  
✅ **Scalable**: Can handle multiple video sources

---

## 📁 Project Structure

```
Football-Analytics-with-Deep-Learning-and-Computer-Vision/
│
├── streamVideo/                          # Node.js Stream Server
│   ├── stream_server.js                 # Main streaming server
│   ├── package.json                     # Node.js dependencies
│   ├── uploads/                         # Video files directory
│   │   ├── demo_vid_1.mp4
│   │   └── demo_vid_2.mp4
│   └── outputs/                         # (Optional) Output directory
│
├── Streamlit web app/                   # Python Detection App
│   ├── stream_main.py                   # Streamlit UI (NEW)
│   ├── stream_detection.py              # Detection logic (NEW)
│   ├── main.py                          # (Old file-based version)
│   ├── detection_old.py                 # (Old file-based version)
│   └── outputs/                         # Detection outputs
│
├── models/                              # Pre-trained YOLO models
│   ├── Yolo8L Players/
│   │   └── weights/
│   │       └── best.pt
│   └── Yolo8M Field Keypoints/
│       └── weights/
│           └── best.pt
│
├── config pitch dataset.yaml            # Field keypoints config
├── config players dataset.yaml          # Players detection config
├── pitch map labels position.json       # Tactical map positions
├── tactical map.jpg                     # Tactical map image
├── requirements.txt                     # Python dependencies
└── STREAM_README.md                     # This file
```

---

## 🚀 Installation & Setup

### Prerequisites

- **Node.js** (v14 or higher)
- **Python** (3.8 or higher)
- **FFmpeg** (must be installed and in PATH)

### 1. Install Node.js Dependencies

```bash
cd streamVideo
npm install
```

### 2. Install Python Dependencies

```bash
# Navigate to project root
cd ..

# Install required packages
pip install -r requirements.txt
```

### 3. Verify FFmpeg Installation

```bash
ffmpeg -version
```

If FFmpeg is not installed:

- **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt install ffmpeg`

---

## 🎬 How to Run

### Step 1: Start the Node.js Stream Server

```bash
cd streamVideo
npm start
```

Expected output:

```
============================================================
🎥 Football Analytics Stream Server
🚀 Server running on http://localhost:3000
📁 Serving videos from: C:\...\uploads
============================================================
Available endpoints:
  - GET http://localhost:3000/api/videos
  - GET http://localhost:3000/api/stream/:videoName
  - GET http://localhost:3000/api/stream-frames/:videoName
============================================================
```

### Step 2: Start the Python Streamlit App

Open a **new terminal**:

```bash
cd "Streamlit web app"
streamlit run stream_main.py
```

Expected output:

```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Step 3: Use the Application

1. Open your browser to `http://localhost:8501`
2. Select a video from the dropdown (videos from `uploads/` directory)
3. Configure team names and colors
4. Click **"▶️ Start Detection"**
5. Watch real-time detection results!

---

## 🔧 Configuration

### Node.js Server Configuration

Edit [streamVideo/stream_server.js](streamVideo/stream_server.js):

```javascript
const PORT = process.env.PORT || 3000; // Change server port
const UPLOADS_DIR = path.join(__dirname, "uploads"); // Video directory
```

### Stream Quality Settings

In `stream_server.js`, adjust FFmpeg parameters:

```javascript
.outputOptions([
    '-f mjpeg',        // Format
    '-q:v 5',          // Quality (1-31, lower = better)
    '-r 30',           // Frame rate
])
```

### Python Detection Parameters

Adjust in the Streamlit UI sidebar or modify defaults in `stream_main.py`:

- **Player Detection Confidence**: 0.0 - 1.0 (default: 0.6)
- **Keypoint Detection Confidence**: 0.0 - 1.0 (default: 0.7)
- **Keypoint Tolerance**: -1 - 100 pixels (default: 7)
- **Palette Colors**: 1 - 5 (default: 3)

---

## 📡 API Endpoints

### Node.js Stream Server

#### 1. List Available Videos

```http
GET /api/videos
```

**Response**:

```json
{
  "success": true,
  "count": 2,
  "videos": [
    {
      "name": "demo_vid_1.mp4",
      "path": "/api/stream/demo_vid_1.mp4",
      "fullPath": "C:\\...\\uploads\\demo_vid_1.mp4"
    }
  ]
}
```

#### 2. Stream Video (MJPEG)

```http
GET /api/stream/:videoName
```

**Example**: `http://localhost:3000/api/stream/demo_vid_1.mp4`

Returns: MJPEG stream (multipart/x-mixed-replace)

#### 3. Health Check

```http
GET /health
```

---

## 🧠 Detection Pipeline

### Frame Processing Flow

```
1. STREAM INPUT
   └─▶ MJPEG Stream (from Node.js)

2. FRAME EXTRACTION
   └─▶ OpenCV VideoCapture reads frames

3. OBJECT DETECTION
   ├─▶ YOLOv8L: Detect players, referee, ball
   └─▶ YOLOv8M: Detect field keypoints

4. HOMOGRAPHY CALCULATION
   └─▶ Transform frame coordinates to tactical map

5. TEAM PREDICTION
   ├─▶ Extract color palettes from player bboxes
   ├─▶ Compare with predefined team colors
   └─▶ Predict team using color voting

6. BALL TRACKING
   ├─▶ Track ball position across frames
   └─▶ Reset track on large displacement

7. ANNOTATION
   ├─▶ Draw bounding boxes with team colors
   ├─▶ Add tactical map with player positions
   └─▶ Display ball tracking lines

8. OUTPUT
   └─▶ Display in Streamlit UI
```

---

## 📊 Technical Details

### Streaming Method

- **Protocol**: HTTP
- **Format**: MJPEG (Motion JPEG)
- **Encoding**: FFmpeg converts video to MJPEG stream
- **Consumption**: OpenCV VideoCapture reads the stream
- **Latency**: ~0.5-2 seconds (depending on network)

### Communication Between Node.js & Python

1. **Node.js** uses FFmpeg to:

   - Read video file
   - Convert to MJPEG format
   - Stream via HTTP with boundary markers

2. **Python** uses OpenCV to:
   - Connect to HTTP stream URL
   - Parse MJPEG boundary markers
   - Extract individual frames
   - Process frames through detection pipeline

### Why MJPEG?

- ✅ Simple HTTP-based protocol
- ✅ Works natively with OpenCV
- ✅ No complex streaming libraries needed
- ✅ Easy to debug and monitor
- ✅ Frame-by-frame processing

---

## 🛠️ Troubleshooting

### Issue: "No videos available"

**Solution**:

1. Ensure videos are in `streamVideo/uploads/` directory
2. Check that Node.js server is running
3. Verify server URL in Streamlit app (default: `http://localhost:3000`)

### Issue: "Stream failed to open"

**Solution**:

1. Check FFmpeg is installed: `ffmpeg -version`
2. Verify video file is not corrupted
3. Check Node.js server logs for errors
4. Ensure ports 3000 and 8501 are not blocked

### Issue: "Models not found"

**Solution**:

1. Verify models exist in `models/` directory
2. Check paths in `stream_detection.py`:
   ```python
   self.model_players = YOLO(f"{models_path}/Yolo8L Players/weights/best.pt")
   self.model_keypoints = YOLO(f"{models_path}/Yolo8M Field Keypoints/weights/best.pt")
   ```

### Issue: Low FPS / Slow Detection

**Solution**:

1. Reduce stream quality in `stream_server.js`: increase `-q:v` value
2. Lower detection confidence thresholds
3. Disable unnecessary display options (keypoints, palettes)
4. Use GPU acceleration for YOLO models

---

## 🎨 Customization

### Adding New Videos

1. Place video files in `streamVideo/uploads/`
2. Supported formats: `.mp4`, `.avi`, `.mov`, `.mkv`, `.m4v`, `.asf`
3. Click "🔄 Refresh Video List" in Streamlit app

### Configuring Team Colors

Option 1: Use the UI

- Click "🎨 Team Colors" expander in sidebar
- Use color pickers to select team colors

Option 2: Edit defaults in `stream_main.py`:

```python
default_teams = {
    "your_video.mp4": {
        "team1_name": "Team A",
        "team2_name": "Team B",
        "team1_p_color": '#FF0000',  # Red
        "team1_gk_color": '#FFFF00',  # Yellow
        "team2_p_color": '#0000FF',  # Blue
        "team2_gk_color": '#00FF00',  # Green
    }
}
```

---

## 📦 Dependencies

### Node.js (package.json)

```json
{
  "express": "^4.18.2",
  "fluent-ffmpeg": "^2.1.2",
  "cors": "^2.8.5"
}
```

### Python (requirements.txt)

```
torch
ultralytics
opencv-python
pillow
scikit-image
scikit-learn
streamlit
pandas
numpy
requests
pyyaml
```

---

## 🔮 Future Enhancements

- [ ] Multiple simultaneous video streams
- [ ] WebSocket-based streaming for lower latency
- [ ] Real-time analytics dashboard
- [ ] Player tracking and heatmaps
- [ ] Export detection results to JSON/CSV
- [ ] Docker containerization
- [ ] Cloud deployment support

---

## 📝 License

This project is for educational and research purposes.

---

## 👤 Author

**Refactored Architecture**: Stream-based system (v2.0)  
**Original Project**: File-based system (v1.0)

---

## 🙏 Acknowledgments

- YOLOv8 by Ultralytics
- FFmpeg project
- Streamlit framework
- OpenCV library

---

## 📞 Support

For issues or questions:

1. Check troubleshooting section above
2. Verify all dependencies are installed
3. Check server and app logs for error messages

**Happy Analyzing! ⚽📊**
