# 🚀 Quick Start Guide - Stream-Based Football Analytics

## Prerequisites Check

Before starting, ensure you have:

- ✅ Node.js installed (`node --version`)
- ✅ Python 3.8+ installed (`python --version`)
- ✅ FFmpeg installed (`ffmpeg -version`)
- ✅ Videos in `streamVideo/uploads/` directory

---

## ⚡ Quick Start (3 Steps)

### Step 1: Install Dependencies

#### Install Node.js packages:

```bash
cd streamVideo
npm install
```

#### Install Python packages:

```bash
cd ..
pip install -r requirements_stream.txt
```

### Step 2: Start the System

**Option A: Using Batch File (Windows)**

```bash
# Double-click or run:
start_all_stream.bat
```

**Option B: Manual Start (All Platforms)**

Terminal 1 - Start Stream Server:

```bash
cd streamVideo
npm start
```

Terminal 2 - Start Streamlit App:

```bash
cd "Streamlit web app"
streamlit run stream_main.py
```

### Step 3: Access the Application

1. Wait for both services to start
2. Open browser to: **http://localhost:8501**
3. Select a video and click "Start Detection"

---

## 🎯 What Each Component Does

### 1. Node.js Stream Server (`streamVideo/`)

- **Port**: 3000
- **Function**: Streams videos using FFmpeg
- **Input**: Video files from `uploads/` directory
- **Output**: MJPEG stream over HTTP

### 2. Python Detection (`Streamlit web app/`)

- **Port**: 8501
- **Function**: Consumes stream and performs detection
- **Models**: YOLOv8L (players) + YOLOv8M (keypoints)
- **Output**: Annotated frames with tactical map

---

## 📋 File Roles

| File                   | Purpose                                   |
| ---------------------- | ----------------------------------------- |
| `stream_server.js`     | Node.js HTTP streaming server with FFmpeg |
| `stream_detection.py`  | Python detection class (StreamDetector)   |
| `stream_main.py`       | Streamlit UI for real-time visualization  |
| `start_all_stream.bat` | Windows batch file to start everything    |
| `STREAM_README.md`     | Complete documentation                    |

---

## 🔍 Verify Installation

### Check Node.js Server:

```bash
curl http://localhost:3000/api/videos
```

Expected response:

```json
{
  "success": true,
  "count": 2,
  "videos": [...]
}
```

### Check Stream:

Open in browser:

```
http://localhost:3000/api/stream/demo_vid_1.mp4
```

You should see the video playing.

---

## ⚙️ Common Settings

### Adjust Stream Quality

Edit `streamVideo/stream_server.js`:

```javascript
'-q:v 5',  // Lower = better quality (1-31)
'-r 30',   // Frame rate (fps)
```

### Adjust Detection Confidence

In Streamlit UI sidebar:

- Player Detection: 0.6 (default)
- Keypoint Detection: 0.7 (default)

---

## 🐛 Troubleshooting

### "Cannot find module 'express'"

```bash
cd streamVideo
npm install
```

### "No module named 'ultralytics'"

```bash
pip install -r requirements_stream.txt
```

### "FFmpeg not found"

- Windows: Download from ffmpeg.org and add to PATH
- Mac: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

### "No videos available"

- Put video files (.mp4, .avi, .mov) in `streamVideo/uploads/`
- Click "Refresh Video List" in Streamlit

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                  USER INTERACTION                       │
│            Browser: http://localhost:8501                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   Streamlit UI        │
         │  (stream_main.py)     │
         │  - Video selection    │
         │  - Team config        │
         │  - Display results    │
         └───────┬───────────────┘
                 │
                 │ HTTP Request
                 ▼
    ┌────────────────────────────┐
    │  StreamDetector Class      │
    │  (stream_detection.py)     │
    │  - Frame processing        │
    │  - YOLO detection          │
    │  - Team prediction         │
    └────────┬───────────────────┘
             │
             │ MJPEG Stream
             ▼
┌────────────────────────────────┐
│   Node.js Stream Server        │
│   (stream_server.js)           │
│   - Video listing API          │
│   - FFmpeg streaming           │
│   - MJPEG encoding             │
└────────┬───────────────────────┘
         │
         │ Read files
         ▼
┌────────────────────┐
│  uploads/          │
│  - demo_vid_1.mp4  │
│  - demo_vid_2.mp4  │
└────────────────────┘
```

---

## 🎓 Understanding the Flow

1. **User** opens Streamlit UI in browser
2. **Streamlit** requests available videos from Node.js server
3. **Node.js** lists videos from `uploads/` directory
4. **User** selects a video and clicks "Start Detection"
5. **Streamlit** requests MJPEG stream from Node.js
6. **Node.js** uses FFmpeg to stream the video
7. **Python** receives frames via OpenCV
8. **YOLO models** detect players, ball, and keypoints
9. **Team prediction** identifies player teams by color
10. **Homography** maps positions to tactical map
11. **Streamlit** displays annotated frames in real-time

---

## 💡 Key Differences from Old System

| Feature      | Old System                  | New System                     |
| ------------ | --------------------------- | ------------------------------ |
| Input        | Uploaded video files        | Stream from server             |
| Duration     | Known (progress bar)        | Unknown (infinite stream)      |
| Processing   | File-based, sequential      | Stream-based, continuous       |
| Upload       | Required                    | Not needed                     |
| Architecture | Monolithic (Streamlit only) | Distributed (Node.js + Python) |
| Scalability  | Limited                     | Can handle multiple sources    |

---

## 🎬 Example Workflow

```bash
# 1. Put your video in uploads/
copy my_match.mp4 streamVideo/uploads/

# 2. Start everything
start_all_stream.bat

# 3. In browser (http://localhost:8501):
#    - Select "my_match.mp4"
#    - Set team names
#    - Click "Start Detection"

# 4. Watch real-time detection!
```

---

## 📱 Next Steps

After getting it running:

1. ✅ Test with your own videos
2. ✅ Experiment with different confidence thresholds
3. ✅ Try different team color combinations
4. ✅ Adjust stream quality for your needs
5. ✅ Read `STREAM_README.md` for advanced features

---

## 🆘 Need Help?

Check the troubleshooting section in `STREAM_README.md` or verify:

- Both services are running (ports 3000 and 8501)
- FFmpeg is installed and in PATH
- Videos are in the correct directory
- Python dependencies are installed

**Happy Streaming! ⚽🎥**
