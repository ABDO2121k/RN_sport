# Football Analytics - Video Streaming Setup

## 🚀 New Features

### Real-Time Video Streaming

- **Node.js streaming server** with Express and Socket.IO
- **Live detection** with WebSocket communication
- **Modern web interface** with real-time stats
- **Enhanced Streamlit UI** with dual-mode support

## 📋 Prerequisites

- Node.js 16+ and npm
- Python 3.8+
- CUDA-capable GPU (recommended)

## 🛠️ Setup Instructions

### 1. Node.js Streaming Server

```bash
# Navigate to streaming directory
cd streamVideo

# Install dependencies
npm install

# Start the server
npm start
```

The server will run on `http://localhost:3000`

### 2. Streamlit Application

```bash
# Navigate to Streamlit directory
cd "Streamlit web app"

# Install Python dependencies (if not already installed)
pip install streamlit streamlit-image-coordinates opencv-python ultralytics scikit-learn pillow pandas scikit-image requests

# Run the NEW modernized UI
streamlit run main_v2.py

# OR run the classic UI
streamlit run main.py
```

## 🎯 Usage

### Option 1: Live Streaming Mode (Recommended)

1. Start the Node.js server (see step 1 above)
2. Run `streamlit run main_v2.py`
3. Select "🎥 Live Stream (Node.js)" mode in the sidebar
4. The Node.js interface will be embedded in Streamlit
5. Upload videos, configure settings, and start detection
6. View real-time results with live FPS and statistics

### Option 2: Classic Upload Mode

1. Run `streamlit run main_v2.py`
2. Select "📁 Upload Video (Classic)" mode
3. Follow the traditional workflow with team color selection
4. Configure hyperparameters and start detection

### Option 3: Standalone Node.js Interface

1. Start the Node.js server
2. Open browser to `http://localhost:3000`
3. Use the standalone web interface for streaming

## 📁 Project Structure

```
streamVideo/
├── server.js                 # Express server with Socket.IO
├── package.json             # Node.js dependencies
└── public/
    └── index.html           # Web client interface

Streamlit web app/
├── main.py                  # Original Streamlit app
├── main_v2.py              # NEW modernized dual-mode UI
├── detection.py            # Detection logic
└── stream_detector.py      # NEW streaming detector
```

## 🎨 Features

### Node.js Server

- ✅ Video upload and storage
- ✅ Progressive video streaming
- ✅ Real-time Socket.IO communication
- ✅ Detection process management
- ✅ Output file serving

### Web Interface

- ✅ Drag-and-drop video upload
- ✅ Real-time detection visualization
- ✅ Live statistics dashboard
- ✅ Team color configuration
- ✅ Adjustable detection parameters
- ✅ Progress tracking with FPS counter

### Streamlit UI

- ✅ Modern gradient design
- ✅ Dual-mode operation (Stream/Classic)
- ✅ Enhanced team color picker
- ✅ Advanced hyperparameter controls
- ✅ Real-time video preview
- ✅ Comprehensive guide and documentation

## 🔧 Configuration

### Server Configuration

Edit `streamVideo/server.js`:

```javascript
const PORT = process.env.PORT || 3000;
```

### Detection Parameters

Adjust in the web interface or Streamlit:

- Player detection confidence (0.0 - 1.0)
- Keypoints detection confidence (0.0 - 1.0)
- Ball tracking thresholds
- Visualization options

## 📊 API Endpoints

### Node.js Server

- `POST /upload` - Upload video file
- `GET /videos` - List uploaded videos
- `GET /stream/:videoId` - Stream video
- `POST /start-detection` - Start detection process
- `POST /stop-detection/:streamId` - Stop detection
- `GET /outputs` - List processed videos
- `GET /health` - Server health check

### WebSocket Events

- `detection-started` - Detection process started
- `detection-frame` - Frame processing update
- `detection-complete` - Detection finished
- `detection-error` - Error occurred
- `detection-stopped` - Detection manually stopped

## 🐛 Troubleshooting

### Server Won't Start

```bash
# Check if port 3000 is available
netstat -ano | findstr :3000

# Or use a different port
set PORT=3001 && npm start
```

### Python Module Errors

```bash
# Reinstall dependencies
pip install -r ../requirements.txt
```

### CUDA/GPU Issues

```bash
# Install CPU-only version of PyTorch if needed
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

## 📝 Performance Tips

1. **Use GPU** - Significantly faster detection
2. **Adjust confidence** - Lower for more detections, higher for accuracy
3. **Reduce video quality** - If processing is slow
4. **Close other applications** - Free up system resources
5. **Use Chrome/Edge** - Better streaming performance

## 🎬 Demo Videos

The application includes two demo videos:

- Demo 1: France vs Switzerland
- Demo 2: Chelsea vs Manchester City

Both are pre-configured with optimal settings.

## 📄 License

See main project LICENSE file.

## 🤝 Contributing

Contributions welcome! Please follow the existing code style.

## 📧 Support

For issues, please check:

1. Server is running (`http://localhost:3000/health`)
2. Python dependencies are installed
3. Model files exist in `models/` directory
4. CUDA is properly configured (if using GPU)

---

**Note**: The streaming mode requires both the Node.js server AND the Streamlit app to be running. The standalone Node.js interface can work independently.
