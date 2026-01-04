# ⚽ Football Analytics with Deep Learning and Computer Vision

## 🎯 Complete Real-Time Analytics System

A professional football match analysis system featuring **live video streaming**, **AI-powered detection**, and **comprehensive team & player analytics**.

---

## 🚀 Quick Start (30 seconds)

### 1. Install Dependencies

```bash
# Python packages
pip install -r requirements_stream.txt

# Node.js packages
cd streamVideo
npm install
cd ..
```

### 2. Add Videos

Place video files in:

```
streamVideo/uploads/
```

### 3. Start System

```bash
./start_complete_system.bat
```

### 4. Open Applications

- **🎥 Detection App**: http://localhost:8501
- **📊 Analytics Dashboard**: http://localhost:8502 ← **Start here!**
- **🔗 Stream API**: http://localhost:3000

---

## 📊 What's New - Analytics Dashboard v2.0

### Real-Time Team Statistics

- ✅ **Live Possession Tracking** - See which team controls the ball
- ✅ **Pass Analytics** - Attempts, completions, accuracy percentage
- ✅ **Team Performance** - Active players, distance covered
- ✅ **Interactive Charts** - Possession gauges, pass accuracy, radar comparisons

### Individual Player Tracking

- 👤 **Select Any Player** - Click player from dropdown
- 📊 **Detailed Statistics** - Touches, passes, distance, velocity
- 🎨 **Heat Maps** - Visual position analysis
- ⚽ **Performance Metrics** - Pass accuracy, movement patterns

### Professional Visualizations

- 📈 **Plotly Charts** - Interactive, hover-enabled graphs
- 🎯 **Real-Time Updates** - Statistics update every frame
- 🎨 **Clean UI** - Professional dashboard design
- 📱 **Responsive** - Works on all screen sizes

---

## 📁 Project Structure

```
Football-Analytics/
├── streamVideo/                          # Node.js Stream Server
│   ├── stream_server.js                 # MJPEG streaming server
│   ├── uploads/                          # Video files directory
│   └── package.json                      # Node dependencies
│
├── Streamlit web app/                    # Python Applications
│   ├── stream_main.py                    # Main detection app (8501)
│   ├── stream_detection.py              # Detection engine
│   ├── stream_analytics_dashboard.py    # Analytics dashboard (8502) ⭐NEW
│   ├── stream_analytics_tracker.py      # Analytics engine ⭐NEW
│   └── requirements_analytics.txt        # Analytics dependencies
│
├── models/                               # YOLO Models
│   ├── Yolo8L Players/                   # Player detection
│   └── Yolo8M Field Keypoints/           # Field keypoint detection
│
├── Batch Files/                          # Quick Start Scripts
│   ├── start_complete_system.bat         # Start all services ⭐NEW
│   ├── start_analytics_dashboard.bat     # Analytics only ⭐NEW
│   ├── start_all_stream.bat              # Detection + server
│   ├── start_stream_server.bat           # Server only
│   └── start_streamlit_app.bat           # Detection only
│
└── Documentation/                        # User Guides
    ├── ANALYTICS_DASHBOARD_GUIDE.md      # Complete analytics manual ⭐NEW
    ├── ANALYTICS_QUICK_START.md          # Quick reference ⭐NEW
    ├── ANALYTICS_SYSTEM_SUMMARY.md       # Technical summary ⭐NEW
    ├── STREAM_README.md                  # Streaming architecture
    ├── QUICKSTART.md                     # Initial setup
    └── ARCHITECTURE_DIAGRAMS.md          # System design
```

---

## 🎯 System Components

### 1. Stream Server (Node.js)

**Port**: 3000  
**Purpose**: Convert videos to MJPEG streams

**Features**:

- Real-time video streaming
- FFmpeg integration
- Multiple video support
- Frame-by-frame delivery

**Files**:

- `streamVideo/stream_server.js`

### 2. Detection App (Streamlit)

**Port**: 8501  
**Purpose**: AI-powered object detection

**Features**:

- YOLOv8 player detection
- YOLOv8 field keypoint detection
- Ball tracking
- Team color recognition
- Tactical map projection

**Files**:

- `Streamlit web app/stream_main.py`
- `Streamlit web app/stream_detection.py`

### 3. Analytics Dashboard (Streamlit) ⭐ NEW

**Port**: 8502  
**Purpose**: Real-time match analytics

**Features**:

- Team possession tracking
- Pass success analytics
- Player-specific statistics
- Heat map generation
- Interactive visualizations

**Files**:

- `Streamlit web app/stream_analytics_dashboard.py`
- `Streamlit web app/stream_analytics_tracker.py`

---

## 📊 Analytics Features Deep Dive

### Team-Level Metrics

| Metric             | Description            | Calculation                          |
| ------------------ | ---------------------- | ------------------------------------ |
| **Possession**     | Ball control %         | `(team_frames / total_frames) × 100` |
| **Pass Accuracy**  | Successful passes %    | `(completed / attempted) × 100`      |
| **Total Passes**   | Attempted vs Completed | Count-based tracking                 |
| **Active Players** | Detected players       | Real-time count                      |
| **Avg Distance**   | Movement per player    | Mean of player distances             |

### Player-Level Metrics

| Metric              | Description       | How It's Tracked                  |
| ------------------- | ----------------- | --------------------------------- |
| **Touches**         | Ball interactions | Proximity < 50px                  |
| **Distance**        | Total movement    | Frame-to-frame euclidean distance |
| **Velocity**        | Current speed     | Distance per frame                |
| **Pass Accuracy**   | Individual pass % | Player-specific pass tracking     |
| **Passes Made**     | Total passes      | Count when ball leaves player     |
| **Passes Received** | Incoming passes   | Count when ball arrives           |
| **Heat Map**        | Position zones    | 10×10 grid accumulation           |

---

## 🎨 Visualizations

### Dashboard Charts

1. **Possession Gauge** (Plotly Indicator)

   - Circular gauge 0-100%
   - Color-coded dominance
   - Delta from 50-50 split

2. **Pass Accuracy Bars** (Plotly Bar Chart)

   - Side-by-side team comparison
   - Percentage scale 0-100%
   - Team color coding

3. **Performance Radar** (Plotly Scatterpolar)

   - 4-metric comparison
   - Possession, accuracy, passes, players
   - Overlaid team shapes

4. **Player Heat Map** (Plotly Imshow)
   - 10×10 grid visualization
   - Red (high) to blue (low) activity
   - Field position overlay

---

## 🔧 Configuration

### Team Setup

```python
# In Analytics Dashboard sidebar
Team 1:
  - Name: "Barcelona"
  - Player Color: #0000FF (Blue)
  - GK Color: #00FFFF (Cyan)

Team 2:
  - Name: "Real Madrid"
  - Player Color: #FF0000 (Red)
  - GK Color: #FFFF00 (Yellow)
```

### Detection Parameters

```python
# Adjust in sidebar
Confidence Threshold: 0.5    # 0.0-1.0 (higher = stricter)
Color Tolerance: 0.3         # 0.0-1.0 (lower = stricter)
```

### Analytics Thresholds

```python
# In stream_analytics_tracker.py
POSSESSION_THRESHOLD = 50     # pixels (ball proximity)
possession_history = deque(maxlen=300)  # 10 sec at 30fps
position_history = deque(maxlen=50)     # per player
```

---

## 🎓 How It Works

### Architecture Overview

```
┌──────────┐      ┌──────────┐      ┌──────────┐
│ Video    │──────▶ Stream   │──────▶ Detection│
│ Files    │ Read │ Server   │ MJPEG│ Engine   │
└──────────┘      └──────────┘      └──────────┘
                       │                   │
                       │                   ▼
                       │            ┌──────────┐
                       │            │ Analytics│
                       │            │ Tracker  │
                       │            └──────────┘
                       ▼                   │
                  API Endpoint             ▼
                  /api/videos        ┌──────────┐
                  /api/stream        │Dashboard │
                                     │   UI     │
                                     └──────────┘
```

### Data Flow

1. **Video → Stream**

   - FFmpeg reads video file
   - Converts to MJPEG format
   - Streams over HTTP

2. **Stream → Detection**

   - OpenCV captures MJPEG frames
   - YOLOv8 detects players, ball, keypoints
   - Color analysis assigns teams

3. **Detection → Analytics**

   - Frame data with player positions/teams
   - Ball position tracking
   - Team assignments

4. **Analytics → Dashboard**
   - Calculate possession, passes
   - Update player statistics
   - Generate heat maps
   - Render visualizations

### Algorithms

#### 1. Possession Detection

```python
# Find closest player to ball
for player in players:
    distance = euclidean_distance(ball, player)
    if distance < 50 and distance < min_distance:
        ball_holder = player

# Update team possession
if ball_holder:
    team_stats[ball_holder.team]['possession_frames'] += 1
```

#### 2. Pass Detection

```python
# State machine
if ball_leaves_player:
    pass_start = current_player
    pass_in_progress = True

if ball_reaches_new_player:
    if new_player.team == pass_start.team:
        completed_pass()  # Same team
    else:
        intercepted_pass()  # Different team
    pass_in_progress = False
```

#### 3. Heat Map Generation

```python
# Normalize position to grid
grid_x = int((player.x / field_width) * 9)   # 0-9
grid_y = int((player.y / field_height) * 9)  # 0-9

# Increment cell
heat_map[grid_y, grid_x] += 1
```

---

## 📖 Documentation

### Quick References

- **[ANALYTICS_QUICK_START.md](ANALYTICS_QUICK_START.md)** - 2-minute guide
- **[QUICKSTART.md](QUICKSTART.md)** - Initial setup

### Complete Guides

- **[ANALYTICS_DASHBOARD_GUIDE.md](ANALYTICS_DASHBOARD_GUIDE.md)** - Full analytics manual
- **[STREAM_README.md](STREAM_README.md)** - Streaming details
- **[ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md)** - System design

### Technical Documentation

- **[ANALYTICS_SYSTEM_SUMMARY.md](ANALYTICS_SYSTEM_SUMMARY.md)** - Technical overview
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - All files explained

---

## 🛠️ Installation

### Prerequisites

- **Python**: 3.8 or higher
- **Node.js**: 14.0 or higher
- **FFmpeg**: Must be in system PATH
- **GPU**: Optional (NVIDIA CUDA for faster processing)

### Step-by-Step

```bash
# 1. Clone or download project
cd Football-Analytics-with-Deep-Learning-and-Computer-Vision

# 2. Install Python dependencies
pip install -r requirements_stream.txt

# 3. Install Node.js dependencies
cd streamVideo
npm install
cd ..

# 4. Verify FFmpeg installation
ffmpeg -version

# 5. Add video files
# Place videos in: streamVideo/uploads/

# 6. Start system
./start_complete_system.bat
```

---

## 🎯 Usage Scenarios

### 1. Live Match Analysis

```bash
# Start all services
./start_complete_system.bat

# Open Analytics Dashboard
http://localhost:8502

# Configure teams and start streaming
# Monitor real-time statistics
```

### 2. Player Performance Review

```bash
# Focus on individual player
1. Start analytics dashboard
2. Select player from dropdown
3. View heat map and statistics
4. Export/screenshot data
```

### 3. Team Comparison

```bash
# Compare two teams
1. Configure accurate team colors
2. Start streaming
3. View possession gauge
4. Check pass accuracy chart
5. Analyze radar comparison
```

---

## 🎨 Customization

### Modify Possession Threshold

Edit `Streamlit web app/stream_analytics_tracker.py`:

```python
# Line ~150
POSSESSION_THRESHOLD = 50  # Change to 30 for stricter, 70 for looser
```

### Change Heat Map Resolution

```python
# Line ~29
'heat_map': np.zeros((10, 10))  # Change to (20, 20) for finer detail
```

### Adjust Tracking History

```python
# Line ~59
self.possession_history = deque(maxlen=300)  # 10 sec at 30fps
# Change maxlen for longer/shorter history
```

---

## 🔍 Troubleshooting

### Issue: No videos in dropdown

**Fix**:

1. Check `streamVideo/uploads/` has video files
2. Verify stream server is running (port 3000)
3. Click "🔄 Refresh Videos"

### Issue: Statistics not updating

**Fix**:

1. Verify ball detection (should show "Ball Detected: True")
2. Adjust team colors to match jerseys accurately
3. Lower confidence threshold to 0.3-0.4
4. Click "🔄 Reset Stats"

### Issue: No players in dropdown

**Fix**:

1. Wait 5-10 seconds for players to be detected
2. Check "Active Players" count > 0
3. Lower confidence threshold
4. Verify stream is running (frame count increasing)

### Issue: Low FPS / Slow performance

**Fix**:

1. Close unnecessary applications
2. Use smaller video resolution (720p max)
3. Run only one Streamlit app at a time
4. Use GPU if available (CUDA)

---

## 📦 Dependencies

### Python Packages

```
torch              # PyTorch for YOLO
ultralytics        # YOLOv8 models
opencv-python      # Video processing
streamlit          # Web framework
plotly             # Interactive charts ⭐NEW
pandas             # Data manipulation
numpy              # Numerical computing
scikit-image       # Color analysis
scikit-learn       # Machine learning utilities
pillow             # Image processing
requests           # HTTP client
pyyaml             # YAML parsing
```

### Node.js Packages

```
express            # Web server
fluent-ffmpeg      # FFmpeg wrapper
cors               # CORS middleware
```

---

## 🚀 Performance

### System Requirements

**Minimum**:

- CPU: Intel i5 / AMD Ryzen 5
- RAM: 8GB
- Storage: 5GB for models
- GPU: Optional

**Recommended**:

- CPU: Intel i7 / AMD Ryzen 7
- RAM: 16GB
- Storage: 10GB
- GPU: NVIDIA GTX 1060+ (CUDA)

### Expected Performance

| Configuration  | FPS   | Latency |
| -------------- | ----- | ------- |
| CPU Only       | 10-15 | <200ms  |
| GPU (GTX 1060) | 20-25 | <100ms  |
| GPU (RTX 3070) | 30+   | <50ms   |

---

## 🎉 Features Summary

### ✅ Core Features

- [x] Real-time video streaming (MJPEG)
- [x] AI player detection (YOLOv8)
- [x] Ball tracking
- [x] Field keypoint detection
- [x] Team color recognition
- [x] Tactical map projection

### ✅ Analytics Features (NEW!)

- [x] Team possession tracking
- [x] Pass detection and accuracy
- [x] Player statistics
- [x] Heat map generation
- [x] Interactive visualizations
- [x] Real-time dashboard

### 🔮 Future Enhancements

- [ ] Shot detection
- [ ] Offside detection
- [ ] Formation analysis
- [ ] Jersey number recognition
- [ ] Metric unit conversion (pixels → meters)
- [ ] Data export (CSV/JSON)
- [ ] Multi-game comparison

---

## 📞 Support

### Documentation

- Read comprehensive guides in `/Documentation`
- Check troubleshooting sections
- Review code comments

### Debugging

1. Check terminal output for errors
2. Open browser console (F12)
3. Verify all services are running
4. Test with smaller video first

---

## 📄 License

This project uses:

- YOLOv8 (AGPL-3.0)
- Streamlit (Apache 2.0)
- OpenCV (Apache 2.0)
- Plotly (MIT)

---

## 🙏 Acknowledgments

- **Ultralytics** for YOLOv8
- **Streamlit** for web framework
- **Plotly** for visualizations
- **FFmpeg** for video processing

---

## 📊 Version History

### v2.0 - Analytics Release (January 2026) ⭐ CURRENT

- ✨ Added comprehensive analytics dashboard
- ✨ Real-time team statistics tracking
- ✨ Individual player performance metrics
- ✨ Interactive Plotly visualizations
- ✨ Heat map generation
- ✨ Pass detection algorithm
- ✨ Possession tracking system
- 📚 Complete documentation suite

### v1.0 - Stream Release

- ✨ Node.js MJPEG streaming
- ✨ YOLOv8 detection system
- ✨ Streamlit web interface
- ✨ Real-time processing

---

## 🚀 Get Started Now!

```bash
# One command to start everything
./start_complete_system.bat
```

Then open: **http://localhost:8502**

**Enjoy your football analytics! ⚽📊**
