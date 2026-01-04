# 📊 Football Analytics Dashboard - User Guide

## Overview

The Football Analytics Dashboard is a powerful real-time analytics system that tracks team performance, player statistics, passes, possession, and individual player metrics during live video streams.

## 🚀 Quick Start

### Starting the Analytics Dashboard

**Option 1: Complete System (Recommended)**

```bash
./start_complete_system.bat
```

This starts all three services:

- Stream Server (Port 3000)
- Main Detection App (Port 8501)
- **Analytics Dashboard (Port 8502)** ← Access this for analytics

**Option 2: Analytics Only**

```bash
./start_analytics_dashboard.bat
```

### Access Points

- **Analytics Dashboard**: http://localhost:8502
- Main Detection App: http://localhost:8501
- Stream Server API: http://localhost:3000

---

## 📈 Features

### Team Statistics

The dashboard tracks comprehensive team-level statistics in real-time:

#### **Possession Tracking**

- Real-time possession percentage for each team
- Visual possession gauge showing dominance
- Possession history tracking

#### **Passing Statistics**

- Total passes attempted
- Passes completed
- Pass accuracy percentage
- Pass completion rate visualization

#### **Team Performance Metrics**

- Number of active players detected
- Average distance covered by team
- Team formation positioning
- Performance comparison radar chart

### Player Statistics

Select any detected player to view detailed individual statistics:

#### **Movement Metrics**

- **Total Distance**: Total distance covered (in pixels)
- **Velocity**: Current movement speed (px/frame)
- **Position Heat Map**: Visual representation of where the player spends time on the field

#### **Ball Interaction**

- **Touches**: Number of times the player touched the ball
- **Passes Made**: Total passes attempted by the player
- **Passes Completed**: Successful passes
- **Pass Accuracy**: Percentage of successful passes
- **Passes Received**: Number of passes received from teammates

#### **Performance**

- **Shots**: Number of shots taken (when implemented)
- **Fouls**: Fouls committed (when implemented)
- Real-time position tracking

---

## 🎯 How to Use

### 1. Configuration

#### **Step 1: Connect to Stream Server**

- The default URL is `http://localhost:3000`
- Make sure the stream server is running
- Click "🔄 Refresh Videos" if the server was started after the dashboard

#### **Step 2: Select Video**

- Choose a video from the dropdown list
- Videos are loaded from the `streamVideo/uploads/` directory

#### **Step 3: Configure Teams**

- Enter **Team 1 Name** (e.g., "Barcelona")
- Select **Team 1 Colors**:
  - Player color (e.g., Blue #0000FF)
  - Goalkeeper color (e.g., Cyan #00FFFF)
- Enter **Team 2 Name** (e.g., "Real Madrid")
- Select **Team 2 Colors**:
  - Player color (e.g., Red #FF0000)
  - Goalkeeper color (e.g., Yellow #FFFF00)

#### **Step 4: Adjust Detection Parameters**

- **Confidence Threshold**: Minimum confidence for detections (0.5 recommended)
- **Color Tolerance**: How strict the color matching is (0.3 recommended)

### 2. Start Analytics

1. Click **"▶️ Start"** button
2. The stream will begin processing
3. Statistics will update frame-by-frame in real-time

### 3. Monitor Statistics

The dashboard displays multiple visualization panels:

#### **Top Section**

- **Live Stream**: Shows the annotated video feed with detections
- **Live Statistics**: Real-time possession gauge and pass accuracy chart

#### **Team Statistics Sections**

Two panels showing statistics for each team:

- Possession percentage
- Pass accuracy
- Passes completed/attempted
- Active players count

#### **Performance Comparison**

- Radar chart comparing team performance across multiple metrics
- Visual representation of which team is performing better

### 4. Player Analysis

#### **Selecting a Player**

1. In the **"👤 Player Analysis"** section, use the dropdown menu
2. Select any player ID from the list
3. Player statistics will display automatically

#### **Understanding Player Info**

**Player Card Shows:**

- Player ID and team assignment
- Touch count and distance covered
- Pass accuracy and velocity
- Detailed passing statistics
- **Heat Map**: Visual representation of player movement zones

**Heat Map Interpretation:**

- Red areas = High activity zones
- Yellow = Moderate activity
- Blue/Dark = Low activity
- 10x10 grid normalized to field dimensions

### 5. Control Options

**▶️ Start**: Begin streaming and analytics
**⏹️ Stop**: Pause the stream
**🔄 Reset Stats**: Clear all statistics and start fresh
**🔄 Refresh Videos**: Reload video list from server

---

## 📊 Understanding the Metrics

### Possession Calculation

```
Possession % = (Team Frames with Ball / Total Frames with Ball) × 100
```

A team "has possession" when a player from that team is closest to the ball (within 50 pixels).

### Pass Detection

A pass is detected when:

1. Ball leaves a player's possession (>50px away)
2. Ball enters another player's possession (<50px away)

**Completed Pass**: Receiving player is on the same team
**Intercepted Pass**: Receiving player is on the opposing team

### Pass Accuracy

```
Pass Accuracy % = (Passes Completed / Passes Attempted) × 100
```

### Distance Tracking

- Calculated frame-by-frame using Euclidean distance
- Measured in pixels (not meters)
- Total distance = sum of all frame-to-frame movements

---

## 🎨 Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│          ⚽ Football Analytics Dashboard 📊             │
├───────────────────────────┬─────────────────────────────┤
│                           │                             │
│   📹 Live Stream         │  📊 Live Statistics         │
│   (Annotated Video)       │  - Possession Gauge         │
│                           │  - Pass Accuracy Chart      │
│                           │                             │
├───────────────────────────┴─────────────────────────────┤
│  🔵 Team 1 Statistics                                   │
│  Possession | Pass Acc | Passes | Players               │
├─────────────────────────────────────────────────────────┤
│  🔴 Team 2 Statistics                                   │
│  Possession | Pass Acc | Passes | Players               │
├─────────────────────────────────────────────────────────┤
│  Performance Comparison (Radar Chart)                   │
├───────────────────────────┬─────────────────────────────┤
│  👤 Player Selection      │  Player Statistics          │
│  [Dropdown Menu]          │  - Touches, Distance        │
│                           │  - Pass Accuracy            │
│                           │  - Heat Map                 │
└───────────────────────────┴─────────────────────────────┘
```

---

## 🔧 Troubleshooting

### No Videos Appearing

**Problem**: Video dropdown is empty

**Solutions**:

1. Check if stream server is running (`http://localhost:3000`)
2. Verify videos exist in `streamVideo/uploads/` directory
3. Click "🔄 Refresh Videos" button
4. Check console for connection errors

### Statistics Not Updating

**Problem**: Stats show 0% or don't change

**Solutions**:

1. Make sure ball is detected (check "Ball Detected" in stats)
2. Verify team colors match the actual jersey colors
3. Adjust confidence threshold (try 0.3-0.7 range)
4. Increase color tolerance for better color matching
5. Click "🔄 Reset Stats" to clear and restart

### Player Selection Empty

**Problem**: No players in dropdown

**Solutions**:

1. Wait a few seconds for players to be detected
2. Check that "Active Players" count is > 0
3. Adjust confidence threshold lower
4. Verify the stream is running (frame count increasing)

### Poor Pass Detection

**Problem**: Passes not being detected accurately

**Solutions**:

1. **Color Matching**: Ensure team colors are accurate
2. **Ball Detection**: Verify ball is being detected consistently
3. **Frame Rate**: Higher FPS = better pass detection
4. **Distance Threshold**: Hardcoded to 50px (modify in `stream_analytics_tracker.py` if needed)

### Low FPS / Slow Performance

**Problem**: Dashboard is slow or laggy

**Solutions**:

1. Close unnecessary applications
2. Use a smaller video resolution
3. Reduce video bitrate at stream server
4. Lower confidence threshold to reduce processing
5. Run only one Streamlit app at a time

---

## ⚙️ Advanced Configuration

### Modifying Detection Thresholds

Edit `stream_analytics_tracker.py`:

```python
# Ball possession distance threshold (line ~150)
POSSESSION_THRESHOLD = 50  # pixels (default: 50)

# Increase for more lenient possession detection
# Decrease for stricter possession detection
```

### Customizing Heat Map Resolution

Edit `stream_analytics_tracker.py`:

```python
# Heat map grid size (line ~29)
'heat_map': np.zeros((10, 10))  # 10x10 grid

# Change to (20, 20) for higher resolution
# Change to (5, 5) for lower resolution
```

### Adjusting Possession History

```python
# Number of frames to track (line ~59)
self.possession_history = deque(maxlen=300)  # 10 seconds at 30fps

# Increase maxlen for longer history
# Decrease for shorter, more reactive possession
```

---

## 📦 Dependencies

The analytics dashboard requires:

```
streamlit >= 1.28.0
opencv-python >= 4.8.0
numpy >= 1.24.0
pandas >= 2.0.0
plotly >= 5.17.0  # For interactive charts
scikit-image >= 0.21.0
ultralytics >= 8.0.0  # YOLOv8
```

Install with:

```bash
pip install -r "Streamlit web app/requirements_analytics.txt"
```

---

## 🎓 Tips for Best Results

### Team Color Selection

1. **Sample Colors**: Use a color picker tool on actual jerseys in the video
2. **Contrast**: Ensure team colors are distinct enough
3. **Lighting**: Consider lighting conditions in the video
4. **GK Colors**: Goalkeeper colors are often different, set them accurately

### Camera Angle

The system works best with:

- **Tactical camera angles** (side view of the field)
- **Stable camera** (minimal shaking)
- **Wide field of view** (can see most of the pitch)

### Video Quality

- **720p or higher** resolution recommended
- **Good lighting** for better color detection
- **30 FPS** or higher for smooth tracking

### Analytics Interpretation

- **Early Game**: Stats may be volatile with small sample sizes
- **Possession**: Short-term possession swings are normal
- **Pass Accuracy**: Requires 10-20 passes for meaningful percentages
- **Heat Maps**: Need 50-100 frames for useful visualization

---

## 📝 Known Limitations

1. **Pass Detection**: Currently based on distance proximity, may miss aerial passes or long balls
2. **Player Identity**: Players are tracked by index, not by jersey number
3. **Distance Units**: Measured in pixels, not real-world meters
4. **Occlusion**: Players behind others may not be detected
5. **Camera Changes**: Switching camera angles resets tracking

---

## 🆘 Support

If you encounter issues:

1. Check the **browser console** (F12) for JavaScript errors
2. Check the **terminal output** for Python errors
3. Verify all services are running on correct ports
4. Review the **STREAM_README.md** for streaming issues
5. Check **TROUBLESHOOTING.md** for common problems

---

## 🔮 Future Enhancements

Planned features:

- **Shot detection** and expected goals (xG)
- **Offside detection** using field keypoints
- **Formation analysis** and team shape
- **Player jersey number recognition**
- **Distance in meters** using camera calibration
- **Export statistics** to CSV/JSON
- **Multi-game comparison** and analytics history
- **Live commentary generation** based on events

---

## 📄 Related Documentation

- **QUICKSTART.md**: Fast setup guide
- **STREAM_README.md**: Technical streaming details
- **ARCHITECTURE_DIAGRAMS.md**: System architecture
- **PROJECT_SUMMARY.md**: Complete file overview

---

**Last Updated**: January 2026  
**Version**: 2.0 - Analytics Dashboard Release
