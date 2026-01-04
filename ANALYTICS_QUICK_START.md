# ⚽ Analytics Dashboard - Quick Reference

## 🚀 One-Command Start

```bash
./start_complete_system.bat
```

Then open: **http://localhost:8502**

---

## 🎯 What You Get

### Team Statistics (Real-time)

- ✅ **Possession %** - Who controls the ball
- ✅ **Pass Accuracy** - Successful passes percentage
- ✅ **Total Passes** - Completed vs Attempted
- ✅ **Active Players** - Detected player count
- ✅ **Distance Covered** - Team movement metrics

### Player Statistics (Click any player)

- 👤 **Individual Tracking** - Select player from dropdown
- 🎯 **Touches** - Ball interactions
- 📏 **Distance** - Total movement
- ⚡ **Velocity** - Current speed
- 🎨 **Heat Map** - Position visualization
- ⚽ **Pass Stats** - Made, completed, accuracy

---

## 📊 Dashboard Ports

| Service                 | Port     | URL                       |
| ----------------------- | -------- | ------------------------- |
| Stream Server           | 3000     | http://localhost:3000     |
| Detection App           | 8501     | http://localhost:8501     |
| **Analytics Dashboard** | **8502** | **http://localhost:8502** |

---

## ⚙️ Quick Setup

1. **Start System**: Run `start_complete_system.bat`
2. **Open Dashboard**: Go to http://localhost:8502
3. **Configure Teams**:
   - Set team names (e.g., "Barcelona", "Real Madrid")
   - Pick team colors (use color picker)
4. **Select Video**: Choose from dropdown
5. **Click Start**: Begin live analytics!

---

## 🎨 Team Color Tips

**Good Colors** ✅

- Blue (#0000FF) vs Red (#FF0000) - High contrast
- Green (#00FF00) vs Yellow (#FFFF00) - Distinct
- White (#FFFFFF) vs Black (#000000) - Maximum contrast

**Avoid** ❌

- Similar colors (Blue vs Purple)
- Low contrast (Light Blue vs White)

**Pro Tip**: Use a color picker tool on actual jerseys in your video!

---

## 📈 Understanding Metrics

### Possession

```
Team Possession % = (Frames with ball / Total ball frames) × 100
```

- Updates every frame
- Based on closest player to ball (<50px)

### Pass Accuracy

```
Pass Accuracy % = (Completed passes / Total passes) × 100
```

- Completed = Same team receives ball
- Intercepted = Opponent receives ball

### Heat Map

- **Red zones** = Player spends most time
- **Blue zones** = Player rarely visits
- 10×10 grid across field

---

## 🎮 Controls

| Button            | Action                    |
| ----------------- | ------------------------- |
| ▶️ Start          | Begin streaming analytics |
| ⏹️ Stop           | Pause stream              |
| 🔄 Reset Stats    | Clear all statistics      |
| 🔄 Refresh Videos | Reload video list         |

---

## 🔧 Common Issues

### No Statistics?

- ✅ Check ball is detected
- ✅ Verify team colors match jerseys
- ✅ Adjust confidence threshold (0.3-0.7)
- ✅ Click "Reset Stats"

### No Players in Dropdown?

- ✅ Wait 5-10 seconds for detection
- ✅ Check "Active Players" > 0
- ✅ Lower confidence threshold

### Slow Performance?

- ✅ Close other apps
- ✅ Use smaller video
- ✅ Run one Streamlit app at a time

---

## 📦 Files Created

New files for analytics:

```
Streamlit web app/
├── stream_analytics_tracker.py      # Analytics engine
├── stream_analytics_dashboard.py    # Dashboard UI
└── requirements_analytics.txt       # Dependencies

start_analytics_dashboard.bat        # Run analytics only
start_complete_system.bat            # Run all 3 services

ANALYTICS_DASHBOARD_GUIDE.md         # Full documentation
ANALYTICS_QUICK_START.md            # This file
```

---

## 🎓 Best Practices

1. **Camera**: Use tactical (side) view of field
2. **Quality**: 720p+ resolution, 30+ FPS
3. **Colors**: Pick accurate team colors from video
4. **Patience**: Stats stabilize after 100+ frames
5. **Reset**: Clear stats when switching videos

---

## 📖 Full Documentation

- **Complete Guide**: [ANALYTICS_DASHBOARD_GUIDE.md](ANALYTICS_DASHBOARD_GUIDE.md)
- **Streaming Details**: [STREAM_README.md](STREAM_README.md)
- **Architecture**: [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md)

---

## 🆘 Need Help?

1. Read [ANALYTICS_DASHBOARD_GUIDE.md](ANALYTICS_DASHBOARD_GUIDE.md)
2. Check browser console (F12)
3. Review terminal output
4. Verify all ports are free

---

**Version**: 2.0 - Analytics Release  
**Last Updated**: January 2026
