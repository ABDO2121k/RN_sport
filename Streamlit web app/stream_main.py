import streamlit as st
import cv2
import numpy as np
from stream_detection import StreamDetector, get_available_videos, stream_frames
import time


def main():
    st.set_page_config(
        page_title="Football Analytics - Live Stream Detection",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("⚽ Football Analytics - Real-Time Stream Detection")
    st.subheader(":blue[Stream-Based Detection System]")
    
    # Sidebar setup
    st.sidebar.title("⚙️ Settings")
    
    # Server configuration
    st.sidebar.subheader("📡 Stream Server")
    server_url = st.sidebar.text_input(
        "Server URL",
        value="http://localhost:3000",
        help="URL of the Node.js streaming server"
    )
    
    # Fetch available videos
    if st.sidebar.button("🔄 Refresh Video List"):
        st.session_state['refresh_videos'] = True
    
    videos = get_available_videos(server_url)
    
    if not videos:
        st.sidebar.warning("⚠️ No videos available. Make sure the stream server is running.")
        st.info("### 🚀 Quick Start\n\n"
                "1. Start the Node.js stream server:\n"
                "   ```bash\n"
                "   cd streamVideo\n"
                "   npm start\n"
                "   ```\n"
                "2. Ensure videos are in the `streamVideo/uploads/` directory\n"
                "3. Refresh the video list")
        return
    
    # Video selection
    st.sidebar.subheader("🎬 Video Selection")
    video_names = [v['name'] for v in videos]
    selected_video_name = st.sidebar.selectbox(
        "Select Video",
        video_names,
        help="Choose a video to stream and analyze"
    )
    
    selected_video = next((v for v in videos if v['name'] == selected_video_name), None)
    
    # Team configuration
    st.sidebar.markdown('---')
    st.sidebar.subheader("👕 Team Configuration")
    
    # Default team info
    default_teams = {
        "demo_vid_1.mp4": {
            "team1_name": "France",
            "team2_name": "Switzerland",
            "team1_p_color": '#1E2530',
            "team1_gk_color": '#F5FD15',
            "team2_p_color": '#FBFCFA',
            "team2_gk_color": '#B1FCC4',
        },
        "demo_vid_2.mp4": {
            "team1_name": "Chelsea",
            "team2_name": "Manchester City",
            "team1_p_color": '#29478A',
            "team1_gk_color": '#DC6258',
            "team2_p_color": '#90C8FF',
            "team2_gk_color": '#BCC703',
        }
    }
    
    defaults = default_teams.get(selected_video_name, {
        "team1_name": "Team 1",
        "team2_name": "Team 2",
        "team1_p_color": '#FF0000',
        "team1_gk_color": '#FFFF00',
        "team2_p_color": '#0000FF',
        "team2_gk_color": '#00FF00',
    })
    
    team1_name = st.sidebar.text_input("Team 1 Name", value=defaults["team1_name"])
    team2_name = st.sidebar.text_input("Team 2 Name", value=defaults["team2_name"])
    
    # Color picker
    with st.sidebar.expander("🎨 Team Colors", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**{team1_name}**")
            team1_p_color = st.color_picker("Player Color", defaults["team1_p_color"], key='t1p')
            team1_gk_color = st.color_picker("GK Color", defaults["team1_gk_color"], key='t1gk')
        with col2:
            st.write(f"**{team2_name}**")
            team2_p_color = st.color_picker("Player Color", defaults["team2_p_color"], key='t2p')
            team2_gk_color = st.color_picker("GK Color", defaults["team2_gk_color"], key='t2gk')
    
    # Detection parameters
    st.sidebar.markdown('---')
    st.sidebar.subheader("🔍 Detection Parameters")
    
    player_conf = st.sidebar.slider(
        "Player Detection Confidence",
        0.0, 1.0, 0.6, 0.05,
        help="Confidence threshold for player detection"
    )
    
    keypoint_conf = st.sidebar.slider(
        "Keypoint Detection Confidence",
        0.0, 1.0, 0.7, 0.05,
        help="Confidence threshold for field keypoint detection"
    )
    
    keypoint_tol = st.sidebar.slider(
        "Keypoint Displacement Tolerance",
        -1, 100, 7, 1,
        help="RMSE tolerance for keypoint displacement (pixels)"
    )
    
    num_palette_colors = st.sidebar.slider(
        "Number of Palette Colors",
        1, 5, 3, 1,
        help="Number of colors to extract for team prediction"
    )
    
    # Ball tracking parameters
    with st.sidebar.expander("⚽ Ball Tracking", expanded=False):
        ball_reset_thresh = st.number_input(
            "Track Reset Threshold (frames)",
            1, 10000, 30,
            help="Frames without ball before resetting track"
        )
        ball_dist_thresh = st.number_input(
            "Track Distance Threshold (pixels)",
            1, 1280, 100,
            help="Max distance between consecutive detections"
        )
        max_track_length = st.number_input(
            "Max Track Length (detections)",
            1, 1000, 35,
            help="Maximum number of ball positions to track"
        )
    
    # Display options
    with st.sidebar.expander("👁️ Display Options", expanded=True):
        show_keypoints = st.checkbox("Show Keypoints", value=False)
        show_palettes = st.checkbox("Show Color Palettes", value=True)
        show_ball_track = st.checkbox("Show Ball Track", value=True)
        show_players = st.checkbox("Show Players", value=True)
    
    # Main content tabs
    tab1, tab2 = st.tabs(["📺 Live Stream Detection", "ℹ️ About"])
    
    with tab2:
        st.header("About This Application")
        st.markdown("""
        ### 🎯 Features
        - **Real-time stream processing**: No need to upload videos
        - **Live detection**: Players, referees, and ball detection
        - **Team prediction**: Automatic team identification based on colors
        - **Tactical map**: Real-time player and ball positioning
        - **Ball tracking**: Track ball movement across frames
        
        ### 🏗️ Architecture
        - **Node.js Server**: Streams videos using FFmpeg (MJPEG format)
        - **Python Detector**: Consumes stream and performs ML detection
        - **Streamlit UI**: Real-time visualization
        
        ### 🚀 How to Use
        1. Ensure Node.js stream server is running (`npm start` in streamVideo/)
        2. Select a video from the dropdown
        3. Configure team names and colors
        4. Click "Start Detection" to begin
        5. Click "Stop Detection" to end the stream
        
        ### 📊 Detection Models
        - **YOLOv8L**: Player and ball detection
        - **YOLOv8M**: Field keypoint detection
        - **Homography**: Perspective transformation for tactical map
        
        **Version**: 2.0.0 (Stream-Based Architecture)
        """)
    
    with tab1:
        # Control buttons
        col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 2])
        
        with col2:
            start_btn = st.button("▶️ Start Detection", use_container_width=True, type="primary")
        with col3:
            stop_btn = st.button("⏹️ Stop Detection", use_container_width=True)
        with col4:
            if 'detector' in st.session_state and st.session_state.detector:
                if st.button("🔄 Reset Tracking", use_container_width=True):
                    st.session_state.detector.reset_tracking()
                    st.success("Tracking reset!")
        
        # Stats display
        stats_placeholder = st.empty()
        
        # Video display
        video_placeholder = st.empty()
        
        # Start detection
        if start_btn:
            st.session_state['is_running'] = True
            st.session_state['stop_requested'] = False
        
        if stop_btn:
            st.session_state['stop_requested'] = True
            st.session_state['is_running'] = False
        
        # Detection loop
        if st.session_state.get('is_running', False):
            try:
                # Initialize detector if not exists
                if 'detector' not in st.session_state:
                    with st.spinner("Loading detection models..."):
                        st.session_state.detector = StreamDetector(models_path="../models")
                    st.success("Models loaded!")
                
                detector = st.session_state.detector
                
                # Create team colors
                colors_dic, color_list_lab = detector.create_colors_info(
                    team1_name, team1_p_color, team1_gk_color,
                    team2_name, team2_p_color, team2_gk_color
                )
                
                # Hyperparameters
                hyper_params = {
                    0: player_conf,
                    1: keypoint_conf,
                    2: keypoint_tol
                }
                
                ball_track_hyperparams = {
                    0: ball_reset_thresh,
                    1: ball_dist_thresh,
                    2: max_track_length
                }
                
                plot_hyperparams = {
                    0: show_keypoints,
                    1: show_palettes,
                    2: show_ball_track,
                    3: show_players
                }
                
                # Build stream URL
                stream_url = f"{server_url}{selected_video['path']}"
                
                st.info(f"🔴 **LIVE** - Streaming: {selected_video_name}")
                
                # Process stream
                frame_generator = stream_frames(stream_url)
                
                for frame in frame_generator:
                    # Check stop condition
                    if st.session_state.get('stop_requested', False):
                        st.warning("⏹️ Detection stopped by user")
                        break
                    
                    # Detect frame
                    annotated_frame, stats = detector.detect_frame(
                        frame, colors_dic, color_list_lab,
                        hyper_params, ball_track_hyperparams,
                        plot_hyperparams, num_palette_colors
                    )
                    
                    # Display frame
                    video_placeholder.image(annotated_frame, channels="BGR", use_container_width=True)
                    
                    # Display stats
                    stats_placeholder.metric(
                        label="📊 Detection Stats",
                        value=f"Frame {stats['frame_count']}",
                        delta=f"FPS: {stats['fps']} | Players: {stats['players_detected']} | "
                              f"Ball: {'✓' if stats['ball_detected'] else '✗'} | "
                              f"Keypoints: {stats['keypoints_detected']}"
                    )
                    
                    # Small delay to prevent overwhelming the UI
                    time.sleep(0.01)
                
                st.session_state['is_running'] = False
                st.success("✅ Stream ended")
                
            except Exception as e:
                st.error(f"❌ Error during detection: {str(e)}")
                st.session_state['is_running'] = False
        
        else:
            # Show placeholder when not running
            if selected_video:
                st.info(f"📹 Selected: **{selected_video_name}**\n\n"
                       f"Click '▶️ Start Detection' to begin processing the stream.")


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        pass
