"""
Football Analytics Dashboard - Stream Version
Live team statistics, pass tracking, and player analysis
"""

import streamlit as st
import cv2
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import time
from typing import Dict, Optional

# Import our detection and analytics modules
from stream_detection import StreamDetector, get_available_videos, stream_frames
from stream_analytics_tracker import AnalyticsTracker


# Page configuration
st.set_page_config(
    page_title="Football Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .stat-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stat-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1e3c72;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }
    .team-section {
        border: 2px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .player-card {
        background-color: #fff;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1e3c72;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


def create_possession_gauge(team1_poss: float, team2_poss: float, team1_name: str, team2_name: str):
    """Create a possession gauge chart."""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = team1_poss,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': f"Possession: {team1_name} vs {team2_name}", 'font': {'size': 20}},
        delta = {'reference': 50, 'increasing': {'color': "green"}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 50], 'color': '#ffcccc'},
                {'range': [50, 100], 'color': '#ccffcc'}],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 50}}))
    
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=60, b=20))
    return fig


def create_pass_accuracy_chart(team1_acc: float, team2_acc: float, team1_name: str, team2_name: str):
    """Create a pass accuracy comparison bar chart."""
    fig = go.Figure(data=[
        go.Bar(name=team1_name, x=['Pass Accuracy'], y=[team1_acc], marker_color='#1e3c72'),
        go.Bar(name=team2_name, x=['Pass Accuracy'], y=[team2_acc], marker_color='#2a5298')
    ])
    
    fig.update_layout(
        title="Pass Accuracy Comparison (%)",
        yaxis_title="Accuracy %",
        yaxis_range=[0, 100],
        height=300,
        margin=dict(l=20, r=20, t=60, b=20)
    )
    return fig


def create_heat_map(heat_map_data: np.ndarray, player_id: int):
    """Create a player heat map."""
    fig = px.imshow(
        heat_map_data,
        labels=dict(x="Field Width", y="Field Height", color="Activity"),
        color_continuous_scale="Reds",
        title=f"Player {player_id} Heat Map"
    )
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=60, b=20))
    return fig


def create_stats_comparison(dashboard_data: Dict):
    """Create a comprehensive stats comparison chart."""
    categories = ['Possession %', 'Pass Accuracy %', 'Passes Completed', 'Active Players']
    
    team1_data = dashboard_data['team1']
    team2_data = dashboard_data['team2']
    
    # Normalize data for radar chart
    team1_values = [
        team1_data['possession'],
        team1_data['pass_accuracy'],
        min(100, (team1_data['passes_completed'] / max(team1_data['passes_attempted'], 1)) * 100),
        min(100, team1_data['active_players'] * 10)  # Scale to 0-100
    ]
    
    team2_values = [
        team2_data['possession'],
        team2_data['pass_accuracy'],
        min(100, (team2_data['passes_completed'] / max(team2_data['passes_attempted'], 1)) * 100),
        min(100, team2_data['active_players'] * 10)
    ]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=team1_values + [team1_values[0]],
        theta=categories + [categories[0]],
        fill='toself',
        name=team1_data['name'],
        line_color='#1e3c72'
    ))
    
    fig.add_trace(go.Scatterpolar(
        r=team2_values + [team2_values[0]],
        theta=categories + [categories[0]],
        fill='toself',
        name=team2_data['name'],
        line_color='#2a5298'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title="Team Performance Comparison",
        height=400
    )
    
    return fig


def main():
    """Main application."""
    st.markdown('<div class="main-header">⚽ Football Analytics Dashboard 📊</div>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'detector' not in st.session_state:
        st.session_state.detector = None
    if 'analytics' not in st.session_state:
        st.session_state.analytics = AnalyticsTracker()
    if 'stream_active' not in st.session_state:
        st.session_state.stream_active = False
    if 'frame_count' not in st.session_state:
        st.session_state.frame_count = 0
    if 'selected_player' not in st.session_state:
        st.session_state.selected_player = None
        
    # Sidebar configuration
    st.sidebar.title("⚙️ Configuration")
    
    # Server configuration
    st.sidebar.subheader("🔗 Stream Server")
    server_url = st.sidebar.text_input("Server URL", value="http://localhost:3000")
    
    # Video selection
    st.sidebar.subheader("🎥 Video Selection")
    
    if st.sidebar.button("🔄 Refresh Videos"):
        st.rerun()
    
    # Initialize detector if not already done
    if st.session_state.detector is None:
        with st.spinner("Loading detection models..."):
            st.session_state.detector = StreamDetector()
            st.sidebar.success("✅ Models loaded!")
    
    # Get available videos
    try:
        videos = get_available_videos(server_url)
        if not videos:
            st.sidebar.error("❌ No videos found! Make sure the server is running.")
            st.stop()
            
        video_names = [v['name'] for v in videos]
        selected_video = st.sidebar.selectbox("Select Video", video_names)
        
    except Exception as e:
        st.sidebar.error(f"❌ Error connecting to server: {str(e)}")
        st.stop()
    
    # Team configuration
    st.sidebar.subheader("👕 Team Configuration")
    
    team1_name = st.sidebar.text_input("Team 1 Name", value="Team Blue")
    col1, col2 = st.sidebar.columns(2)
    team1_p_color = col1.color_picker("Team 1 Player", value="#0000FF")
    team1_gk_color = col2.color_picker("Team 1 GK", value="#00FFFF")
    
    team2_name = st.sidebar.text_input("Team 2 Name", value="Team Red")
    col3, col4 = st.sidebar.columns(2)
    team2_p_color = col3.color_picker("Team 2 Player", value="#FF0000")
    team2_gk_color = col4.color_picker("Team 2 GK", value="#FFFF00")
    
    # Detection parameters
    st.sidebar.subheader("🎯 Detection Parameters")
    confidence_threshold = st.sidebar.slider("Confidence Threshold", 0.0, 1.0, 0.5, 0.05)
    color_tolerance = st.sidebar.slider("Color Tolerance", 0.0, 1.0, 0.3, 0.05)
    
    # Control buttons
    st.sidebar.subheader("🎮 Controls")
    col_start, col_stop = st.sidebar.columns(2)
    
    start_button = col_start.button("▶️ Start", use_container_width=True)
    stop_button = col_stop.button("⏹️ Stop", use_container_width=True)
    
    if col_start.button("🔄 Reset Stats", use_container_width=True):
        st.session_state.analytics.reset_all()
        st.session_state.analytics.update_team_names(team1_name, team2_name)
        st.session_state.frame_count = 0
        st.success("Statistics reset!")
    
    # Main content area
    if start_button:
        st.session_state.stream_active = True
        
    if stop_button:
        st.session_state.stream_active = False
    
    # Create layout
    if st.session_state.stream_active:
        # Update team names
        st.session_state.analytics.update_team_names(team1_name, team2_name)
        
        # Create team color info
        colors_dic, color_list_lab = st.session_state.detector.create_colors_info(
            team1_name, team1_p_color, team1_gk_color,
            team2_name, team2_p_color, team2_gk_color
        )
        
        # Stream URL
        stream_url = f"{server_url}/api/stream/{selected_video}"
        
        # Create main dashboard layout
        main_col, stats_col = st.columns([2, 1])
        
        with main_col:
            st.subheader("📹 Live Stream")
            video_placeholder = st.empty()
            status_placeholder = st.empty()
            
        with stats_col:
            st.subheader("📊 Live Statistics")
            possession_placeholder = st.empty()
            pass_accuracy_placeholder = st.empty()
            
        # Team statistics sections
        team1_stats_placeholder = st.empty()
        team2_stats_placeholder = st.empty()
        
        # Performance comparison
        comparison_placeholder = st.empty()
        
        # Player selection and info
        st.subheader("👤 Player Analysis")
        player_col1, player_col2 = st.columns([1, 2])
        
        with player_col1:
            player_select_placeholder = st.empty()
            
        with player_col2:
            player_info_placeholder = st.empty()
            
        # Stream processing loop
        try:
            for frame in stream_frames(stream_url):
                if not st.session_state.stream_active:
                    break
                    
                st.session_state.frame_count += 1
                
                # Prepare hyperparameters for detection
                hyper_params = {
                    0: confidence_threshold,  # player_conf
                    1: confidence_threshold,  # keypoint_conf
                    2: color_tolerance        # keypoint_tol
                }
                
                ball_track_hyperparams = {
                    0: 15,   # ball_reset_thresh (frames without ball before reset)
                    1: 50,   # ball_dist_thresh (max distance for ball track continuation)
                    2: 30    # max_track_length (max ball history)
                }
                
                plot_hyperparams = {
                    0: False,  # show_keypoints
                    1: False,  # show_palettes
                    2: True,   # show_ball_track
                    3: True    # show_players
                }
                
                # Detect objects in frame
                annotated_frame, frame_stats = st.session_state.detector.detect_frame(
                    frame,
                    colors_dic,
                    color_list_lab,
                    hyper_params,
                    ball_track_hyperparams,
                    plot_hyperparams,
                    num_pal_colors=3
                )
                
                # Prepare frame data for analytics
                frame_data = {
                    'players': [],
                    'ball': None,
                    'team_assignments': {}
                }
                
                # Extract player data from frame_stats
                if 'players' in frame_stats:
                    for idx, player in enumerate(frame_stats['players']):
                        frame_data['players'].append({
                            'bbox': player.get('bbox'),
                            'team': player.get('team'),
                            'player_id': player.get('id', idx)
                        })
                        frame_data['team_assignments'][player.get('id', idx)] = player.get('team')
                
                # Extract ball position
                if 'ball_position' in frame_stats and frame_stats['ball_position'] is not None:
                    frame_data['ball'] = frame_stats['ball_position']
                
                # Set field dimensions
                if annotated_frame is not None:
                    h, w = annotated_frame.shape[:2]
                    st.session_state.analytics.set_field_dimensions(w, h)
                
                # Update analytics
                st.session_state.analytics.update_frame(frame_data, st.session_state.frame_count)
                
                # Get dashboard data
                dashboard_data = st.session_state.analytics.get_dashboard_data()
                
                # Display annotated frame
                if annotated_frame is not None:
                    video_placeholder.image(annotated_frame, channels="BGR", use_container_width=True)
                
                # Display status
                status_placeholder.info(f"📊 Frame: {st.session_state.frame_count} | FPS: {dashboard_data['match']['fps']:.1f}")
                
                # Display possession gauge
                with possession_placeholder:
                    fig_poss = create_possession_gauge(
                        dashboard_data['team1']['possession'],
                        dashboard_data['team2']['possession'],
                        team1_name,
                        team2_name
                    )
                    st.plotly_chart(fig_poss, use_container_width=True)
                
                # Display pass accuracy
                with pass_accuracy_placeholder:
                    fig_pass = create_pass_accuracy_chart(
                        dashboard_data['team1']['pass_accuracy'],
                        dashboard_data['team2']['pass_accuracy'],
                        team1_name,
                        team2_name
                    )
                    st.plotly_chart(fig_pass, use_container_width=True)
                
                # Display team statistics
                with team1_stats_placeholder:
                    st.markdown(f'<div class="team-section"><h3>🔵 {team1_name} Statistics</h3></div>', unsafe_allow_html=True)
                    t1_col1, t1_col2, t1_col3, t1_col4 = st.columns(4)
                    
                    with t1_col1:
                        st.metric("Possession", f"{dashboard_data['team1']['possession']:.1f}%")
                    with t1_col2:
                        st.metric("Pass Accuracy", f"{dashboard_data['team1']['pass_accuracy']:.1f}%")
                    with t1_col3:
                        st.metric("Passes", f"{dashboard_data['team1']['passes_completed']}/{dashboard_data['team1']['passes_attempted']}")
                    with t1_col4:
                        st.metric("Active Players", dashboard_data['team1']['active_players'])
                
                with team2_stats_placeholder:
                    st.markdown(f'<div class="team-section"><h3>🔴 {team2_name} Statistics</h3></div>', unsafe_allow_html=True)
                    t2_col1, t2_col2, t2_col3, t2_col4 = st.columns(4)
                    
                    with t2_col1:
                        st.metric("Possession", f"{dashboard_data['team2']['possession']:.1f}%")
                    with t2_col2:
                        st.metric("Pass Accuracy", f"{dashboard_data['team2']['pass_accuracy']:.1f}%")
                    with t2_col3:
                        st.metric("Passes", f"{dashboard_data['team2']['passes_completed']}/{dashboard_data['team2']['passes_attempted']}")
                    with t2_col4:
                        st.metric("Active Players", dashboard_data['team2']['active_players'])
                
                # Display comparison chart
                with comparison_placeholder:
                    fig_comp = create_stats_comparison(dashboard_data)
                    st.plotly_chart(fig_comp, use_container_width=True)
                
                # Player selection
                with player_select_placeholder:
                    all_players = list(st.session_state.analytics.player_stats.keys())
                    if all_players:
                        selected_player = st.selectbox(
                            "Select Player",
                            options=all_players,
                            format_func=lambda x: f"Player {x}"
                        )
                        st.session_state.selected_player = selected_player
                
                # Display player info
                if st.session_state.selected_player is not None:
                    with player_info_placeholder:
                        player_info = st.session_state.analytics.get_player_info(st.session_state.selected_player)
                        
                        if player_info:
                            st.markdown(f'<div class="player-card">', unsafe_allow_html=True)
                            st.markdown(f"### Player {player_info['id']}")
                            st.markdown(f"**Team:** {player_info['team']}")
                            
                            p_col1, p_col2, p_col3 = st.columns(3)
                            with p_col1:
                                st.metric("Touches", player_info['touches'])
                            with p_col2:
                                st.metric("Distance", f"{player_info['total_distance']:.0f}px")
                            with p_col3:
                                st.metric("Pass Accuracy", f"{player_info['pass_accuracy']:.1f}%")
                            
                            p_col4, p_col5, p_col6 = st.columns(3)
                            with p_col4:
                                st.metric("Passes Made", player_info['passes_made'])
                            with p_col5:
                                st.metric("Passes Completed", player_info['passes_completed'])
                            with p_col6:
                                st.metric("Velocity", f"{player_info['velocity']:.1f}px/frame")
                            
                            # Heat map
                            if np.sum(player_info['heat_map']) > 0:
                                fig_heat = create_heat_map(player_info['heat_map'], player_info['id'])
                                st.plotly_chart(fig_heat, use_container_width=True)
                            
                            st.markdown('</div>', unsafe_allow_html=True)
                
                # Small delay to prevent overwhelming the UI
                time.sleep(0.01)
                
        except Exception as e:
            st.error(f"❌ Stream error: {str(e)}")
            st.session_state.stream_active = False
            
    else:
        # Show instructions when not streaming
        st.info("👆 Configure settings in the sidebar and click '▶️ Start' to begin analytics")
        
        st.markdown("""
        ### 📊 Dashboard Features
        
        - **Live Team Statistics**: Real-time possession, pass accuracy, and performance metrics
        - **Pass Tracking**: Automatic detection of passes, completions, and interceptions
        - **Player Analysis**: Select any player to view detailed statistics and heat maps
        - **Performance Comparison**: Visual comparison of team performance metrics
        - **Live Charts**: Interactive Plotly charts updating in real-time
        
        ### 🎯 How to Use
        
        1. **Configure Teams**: Set team names and colors in the sidebar
        2. **Select Video**: Choose a video from the dropdown
        3. **Start Streaming**: Click the '▶️ Start' button
        4. **Monitor Stats**: Watch live statistics update frame-by-frame
        5. **Analyze Players**: Select any player to view their individual performance
        6. **Reset Stats**: Click '🔄 Reset Stats' to clear all statistics
        
        ### 📈 Available Metrics
        
        **Team Metrics:**
        - Possession percentage
        - Pass accuracy
        - Total passes (completed/attempted)
        - Active players count
        - Average distance covered
        
        **Player Metrics:**
        - Total touches
        - Distance covered
        - Pass accuracy
        - Passes made/completed
        - Movement velocity
        - Position heat map
        """)


if __name__ == "__main__":
    main()
