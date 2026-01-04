"""
Football Analytics Dashboard - File-Based Version
Complete match analysis with player names and comprehensive statistics
"""

import tempfile
import numpy as np
import pandas as pd
import streamlit as st
import cv2
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import time
from typing import Dict, List
import json

from ultralytics import YOLO
from detection_old import create_colors_info, get_labels_dics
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
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1e3c72;
        margin: 0.5rem 0;
    }
    .player-name-badge {
        background: #1e3c72;
        color: white;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 10px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def create_possession_pie(team1_poss: float, team2_poss: float, team1_name: str, team2_name: str):
    """Create a possession pie chart."""
    fig = go.Figure(data=[go.Pie(
        labels=[team1_name, team2_name],
        values=[team1_poss, team2_poss],
        marker=dict(colors=['#1e3c72', '#e74c3c']),
        hole=.4,
        textinfo='label+percent',
        textfont_size=14
    )])
    
    fig.update_layout(
        title="Ball Possession Distribution",
        height=300,
        margin=dict(l=20, r=20, t=60, b=20),
        showlegend=True
    )
    return fig


def create_pass_network(team_passes: Dict, team_name: str):
    """Create a pass network visualization."""
    if not team_passes or len(team_passes) == 0:
        return None
    
    # Create adjacency matrix for passes
    players = list(team_passes.keys())
    n_players = len(players)
    
    if n_players == 0:
        return None
    
    fig = go.Figure()
    
    # Add player nodes
    for i, player in enumerate(players):
        angle = (2 * np.pi * i) / n_players
        x = np.cos(angle)
        y = np.sin(angle)
        
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode='markers+text',
            marker=dict(size=20, color='#1e3c72'),
            text=[f"P{player}"],
            textposition="top center",
            name=f"Player {player}",
            showlegend=False
        ))
    
    fig.update_layout(
        title=f"{team_name} Pass Network",
        height=400,
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    return fig


def create_stats_bar_chart(team1_stats: Dict, team2_stats: Dict, team1_name: str, team2_name: str):
    """Create comprehensive stats comparison."""
    categories = ['Passes', 'Pass Accuracy %', 'Touches', 'Distance (px)']
    
    team1_values = [
        team1_stats.get('passes_completed', 0),
        team1_stats.get('pass_accuracy', 0),
        team1_stats.get('total_touches', 0),
        team1_stats.get('avg_distance', 0) / 100  # Scale for visibility
    ]
    
    team2_values = [
        team2_stats.get('passes_completed', 0),
        team2_stats.get('pass_accuracy', 0),
        team2_stats.get('total_touches', 0),
        team2_stats.get('avg_distance', 0) / 100
    ]
    
    fig = go.Figure(data=[
        go.Bar(name=team1_name, x=categories, y=team1_values, marker_color='#1e3c72'),
        go.Bar(name=team2_name, x=categories, y=team2_values, marker_color='#e74c3c')
    ])
    
    fig.update_layout(
        title="Team Statistics Comparison",
        barmode='group',
        height=350,
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    return fig


def main():
    st.markdown('<div class="main-header">⚽ Football Analytics Dashboard 📊</div>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'analytics' not in st.session_state:
        st.session_state.analytics = AnalyticsTracker()
    if 'player_names' not in st.session_state:
        st.session_state.player_names = {}
    if 'detection_done' not in st.session_state:
        st.session_state.detection_done = False
    if 'current_frame_idx' not in st.session_state:
        st.session_state.current_frame_idx = 0
    
    # Sidebar configuration
    st.sidebar.title("⚙️ Configuration")
    
    # Demo video selection
    st.sidebar.subheader("🎥 Video Selection")
    demo_selected = st.sidebar.radio("Select Demo", ["Demo 1", "Demo 2"], horizontal=True)
    
    demo_vid_paths = {
        "Demo 1": './demo_vid_1.mp4',
        "Demo 2": './demo_vid_2.mp4'
    }
    
    demo_team_info = {
        "Demo 1": {
            "team1_name": "France",
            "team2_name": "Switzerland",
            "team1_p_color": '#1E2530',
            "team1_gk_color": '#F5FD15',
            "team2_p_color": '#FBFCFA',
            "team2_gk_color": '#B1FCC4',
        },
        "Demo 2": {
            "team1_name": "Chelsea",
            "team2_name": "Manchester City",
            "team1_p_color": '#29478A',
            "team1_gk_color": '#DC6258',
            "team2_p_color": '#90C8FF',
            "team2_gk_color": '#BCC703',
        }
    }
    
    # Video upload
    input_video_file = st.sidebar.file_uploader('Upload Video (Optional)', type=['mp4', 'mov', 'avi', 'm4v', 'asf'])
    
    if input_video_file:
        tempf = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False)
        tempf.write(input_video_file.read())
        video_path = tempf.name
        selected_team_info = demo_team_info["Demo 1"]  # Default
    else:
        video_path = demo_vid_paths[demo_selected]
        selected_team_info = demo_team_info[demo_selected]
        
        # Show demo video
        demo_vid = open(video_path, 'rb')
        demo_bytes = demo_vid.read()
        st.sidebar.video(demo_bytes)
    
    st.sidebar.markdown('---')
    
    # Team configuration
    st.sidebar.subheader("👕 Team Configuration")
    team1_name = st.sidebar.text_input("Team 1 Name", value=selected_team_info["team1_name"])
    col1, col2 = st.sidebar.columns(2)
    team1_p_color = col1.color_picker("Team 1 Player", value=selected_team_info["team1_p_color"])
    team1_gk_color = col2.color_picker("Team 1 GK", value=selected_team_info["team1_gk_color"])
    
    team2_name = st.sidebar.text_input("Team 2 Name", value=selected_team_info["team2_name"])
    col3, col4 = st.sidebar.columns(2)
    team2_p_color = col3.color_picker("Team 2 Player", value=selected_team_info["team2_p_color"])
    team2_gk_color = col4.color_picker("Team 2 GK", value=selected_team_info["team2_gk_color"])
    
    # Detection parameters
    st.sidebar.subheader("🎯 Detection Parameters")
    player_conf = st.sidebar.slider("Player Confidence", 0.0, 1.0, 0.5, 0.05)
    keypoint_conf = st.sidebar.slider("Keypoint Confidence", 0.0, 1.0, 0.5, 0.05)
    frame_skip = st.sidebar.slider("Frame Skip (1=all frames, 5=every 5th)", 1, 10, 3, 1)
    
    # Save option
    save_output = st.sidebar.checkbox("💾 Save Annotated Video", value=False)
    
    st.sidebar.markdown('---')
    
    # Main content - Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🎬 Detection & Analysis", "📊 Team Statistics", "👤 Player Details", "📋 Match Report"])
    
    with tab1:
        st.header("Video Analysis")
        
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            start_detection = st.button("▶️ Start Analysis", use_container_width=True, type="primary")
        
        with col_btn2:
            if st.button("🔄 Reset Analytics", use_container_width=True):
                st.session_state.analytics.reset_all()
                st.session_state.player_names = {}
                st.session_state.detection_done = False
                st.success("Analytics reset!")
                st.rerun()
        
        with col_btn3:
            export_stats = st.button("📥 Export Statistics", use_container_width=True)
        
        video_placeholder = st.empty()
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        if start_detection:
            # Load models
            with st.spinner("Loading AI models..."):
                model_players = YOLO("../models/Yolo8L Players/weights/best.pt")
                model_keypoints = YOLO("../models/Yolo8M Field Keypoints/weights/best.pt")
            
            # Create team colors
            colors_dic, color_list_lab = create_colors_info(
                team1_name, team1_p_color, team1_gk_color,
                team2_name, team2_p_color, team2_gk_color
            )
            
            # Update team names in analytics
            st.session_state.analytics.update_team_names(team1_name, team2_name)
            
            # Open video
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps_vid = cap.get(cv2.CAP_PROP_FPS)
            
            # Setup output video if saving
            if save_output:
                tac_map = cv2.imread('../tactical map.jpg')
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) + tac_map.shape[1]
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                output_path = f'./outputs/analytics_{int(time.time())}.mp4'
                output = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), fps_vid, (width, height))
            
            # Get label dictionaries
            keypoints_map_pos, classes_names_dic, labels_dic = get_labels_dics()
            
            # Tactical map
            tac_map = cv2.imread('../tactical map.jpg')
            tac_width = tac_map.shape[0]
            tac_height = tac_map.shape[1]
            
            # Set field dimensions
            frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            st.session_state.analytics.set_field_dimensions(frame_width, frame_height)
            
            # Detection parameters
            nbr_team_colors = 2
            num_pal_colors = 3
            
            # Tracking variables
            homography_matrix = None
            detected_labels_prev = None
            detected_labels_src_pts_prev = None
            ball_track_history = {'src': [], 'dst': []}
            nbr_frames_no_ball = 0
            
            # Player tracking across frames
            player_tracker = {}  # Maps consistent player_id to last position
            next_player_id = 0
            TRACKING_DISTANCE_THRESHOLD = 100  # pixels
            
            frame_idx = 0
            
            # Process video
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_idx += 1
                
                # Skip frames for faster processing
                if frame_idx % frame_skip != 0:
                    continue
                
                # Update progress
                progress = frame_idx / total_frames
                progress_bar.progress(progress)
                status_text.text(f"Processing frame {frame_idx}/{total_frames} (skipping {frame_skip-1} frames)")
                
                # Run YOLO inference
                results_players = model_players(frame, conf=player_conf)
                results_keypoints = model_keypoints(frame, conf=keypoint_conf)
                
                # Extract detections
                bboxes_p = results_players[0].boxes.xyxy.cpu().numpy()
                bboxes_p_c = results_players[0].boxes.xywh.cpu().numpy()
                labels_p = list(results_players[0].boxes.cls.cpu().numpy())
                confs_p = list(results_players[0].boxes.conf.cpu().numpy())
                
                bboxes_k = results_keypoints[0].boxes.xyxy.cpu().numpy()
                bboxes_k_c = results_keypoints[0].boxes.xywh.cpu().numpy()
                labels_k = list(results_keypoints[0].boxes.cls.cpu().numpy())
                
                # Convert labels
                detected_labels = [classes_names_dic[i] for i in labels_k]
                detected_labels_src_pts = np.array([list(np.round(bboxes_k_c[i][:2]).astype(int)) 
                                                   for i in range(bboxes_k_c.shape[0])])
                
                # Get destination points on tactical map
                detected_labels_dst_pts = np.array([list(keypoints_map_pos[i]) for i in detected_labels])
                
                # Update homography
                if len(detected_labels) >= 4:
                    homography_matrix, mask = cv2.findHomography(detected_labels_src_pts, detected_labels_dst_pts)
                
                # Process players and ball
                detected_ball_src_pos = None
                players_teams_list = []
                pred_dst_pts = []
                
                if homography_matrix is not None:
                    # Get player and ball bboxes
                    bboxes_p_c_0 = bboxes_p_c[[i == 0 for i in labels_p], :]
                    bboxes_p_c_2 = bboxes_p_c[[i == 2 for i in labels_p], :]
                    
                    # Player positions
                    detected_ppos_src_pts = bboxes_p_c_0[:, :2] + np.array([[0] * bboxes_p_c_0.shape[0], 
                                                                             bboxes_p_c_0[:, 3] / 2]).transpose()
                    
                    # Ball position
                    detected_ball_src_pos = bboxes_p_c_2[0, :2] if bboxes_p_c_2.shape[0] > 0 else None
                    
                    # Transform to tactical map
                    pred_dst_pts = []
                    for pt in detected_ppos_src_pts:
                        pt_h = np.append(np.array(pt), np.array([1]), axis=0)
                        dest_point = np.matmul(homography_matrix, np.transpose(pt_h))
                        dest_point = dest_point / dest_point[2]
                        pred_dst_pts.append(list(np.transpose(dest_point)[:2]))
                    pred_dst_pts = np.array(pred_dst_pts)
                    
                    # Team prediction
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    obj_palette_list = []
                    
                    for i, j in enumerate(labels_p):
                        if int(j) == 0:
                            bbox = bboxes_p[i, :]
                            obj_img = frame_rgb[int(bbox[1]):int(bbox[3]), int(bbox[0]):int(bbox[2])]
                            
                            if obj_img.size > 0:
                                obj_img_w, obj_img_h = obj_img.shape[1], obj_img.shape[0]
                                
                                center_filter_x1 = max((obj_img_w // 2) - (obj_img_w // 5), 0)
                                center_filter_x2 = (obj_img_w // 2) + (obj_img_w // 5)
                                center_filter_y1 = max((obj_img_h // 3) - (obj_img_h // 5), 0)
                                center_filter_y2 = (obj_img_h // 3) + (obj_img_h // 5)
                                
                                center_filter = obj_img[center_filter_y1:center_filter_y2, center_filter_x1:center_filter_x2]
                                
                                if center_filter.size > 0:
                                    from PIL import Image as PILImage
                                    obj_pil_img = PILImage.fromarray(np.uint8(center_filter))
                                    reduced = obj_pil_img.convert("P", palette=PILImage.Palette.WEB)
                                    palette = reduced.getpalette()
                                    palette = [palette[3 * n:3 * n + 3] for n in range(256)]
                                    color_count = [(n, palette[m]) for n, m in reduced.getcolors()]
                                    RGB_df = pd.DataFrame(color_count, columns=['cnt', 'RGB']).sort_values(
                                        by='cnt', ascending=False).iloc[0:num_pal_colors, :]
                                    palette = list(RGB_df.RGB)
                                    obj_palette_list.append(palette)
                    
                    # Calculate team assignments
                    import skimage
                    players_distance_features = []
                    for palette in obj_palette_list:
                        palette_distance = []
                        palette_lab = [skimage.color.rgb2lab([i / 255 for i in color]) for color in palette]
                        for color in palette_lab:
                            distance_list = []
                            for c in color_list_lab:
                                distance = skimage.color.deltaE_cie76(color, c)
                                distance_list.append(distance)
                            palette_distance.append(distance_list)
                        players_distance_features.append(palette_distance)
                    
                    players_teams_list = []
                    for distance_feats in players_distance_features:
                        vote_list = []
                        for dist_list in distance_feats:
                            team_idx = dist_list.index(min(dist_list)) // nbr_team_colors
                            vote_list.append(team_idx)
                        players_teams_list.append(max(vote_list, key=vote_list.count))
                
                # Prepare analytics data with consistent player tracking
                frame_data = {
                    'players': [],
                    'ball': detected_ball_src_pos.tolist() if detected_ball_src_pos is not None else None,
                    'team_assignments': {}
                }
                
                # Track players across frames using position
                current_frame_players = []
                player_idx = 0
                
                for idx, (bbox, label, conf) in enumerate(zip(bboxes_p, labels_p, confs_p)):
                    if label == 0 and player_idx < len(players_teams_list):
                        # Calculate player center position
                        center_x = (bbox[0] + bbox[2]) / 2
                        center_y = (bbox[1] + bbox[3]) / 2
                        position = (center_x, center_y)
                        
                        team_idx = players_teams_list[player_idx]
                        team_key = 'team1' if team_idx == 0 else 'team2'
                        
                        # Find matching player from previous frame
                        matched_id = None
                        min_distance = float('inf')
                        
                        for prev_id, prev_data in player_tracker.items():
                            prev_pos = prev_data['position']
                            distance = np.sqrt((center_x - prev_pos[0])**2 + (center_y - prev_pos[1])**2)
                            
                            # Match by position AND team
                            if distance < TRACKING_DISTANCE_THRESHOLD and prev_data['team'] == team_key:
                                if distance < min_distance:
                                    min_distance = distance
                                    matched_id = prev_id
                        
                        # Assign ID
                        if matched_id is not None:
                            player_id = matched_id
                        else:
                            player_id = next_player_id
                            next_player_id += 1
                        
                        # Update tracker
                        player_tracker[player_id] = {
                            'position': position,
                            'team': team_key,
                            'bbox': bbox,
                            'frame': frame_idx
                        }
                        
                        current_frame_players.append(player_id)
                        
                        frame_data['players'].append({
                            'bbox': bbox.tolist(),
                            'team': team_key,
                            'player_id': player_id
                        })
                        frame_data['team_assignments'][player_id] = team_key
                        player_idx += 1
                
                # Clean up old players not seen in last 30 frames
                players_to_remove = [pid for pid, data in player_tracker.items() 
                                   if frame_idx - data['frame'] > 30]
                for pid in players_to_remove:
                    del player_tracker[pid]
                
                # Update analytics
                st.session_state.analytics.update_frame(frame_data, frame_idx)
                
                # Annotate frame with player names
                annotated_frame = frame.copy()
                
                player_idx = 0
                for idx, (bbox, label, conf) in enumerate(zip(bboxes_p, labels_p, confs_p)):
                    if label == 0 and player_idx < len(players_teams_list):
                        team_idx = players_teams_list[player_idx]
                        team_name = list(colors_dic.keys())[team_idx]
                        team_color = colors_dic[team_name][0]
                        
                        # Get the tracked player ID
                        if player_idx < len(current_frame_players):
                            tracked_id = current_frame_players[player_idx]
                        else:
                            tracked_id = player_idx
                        
                        # Draw bbox
                        cv2.rectangle(annotated_frame, 
                                    (int(bbox[0]), int(bbox[1])),
                                    (int(bbox[2]), int(bbox[3])),
                                    team_color, 2)
                        
                        # Get player name if exists
                        player_name = st.session_state.player_names.get(tracked_id, f"P{tracked_id}")
                        
                        # Draw name label
                        label_text = f"{player_name} | {team_name}"
                        (text_width, text_height), baseline = cv2.getTextSize(
                            label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
                        )
                        
                        cv2.rectangle(annotated_frame,
                                    (int(bbox[0]), int(bbox[1]) - text_height - 10),
                                    (int(bbox[0]) + text_width, int(bbox[1])),
                                    team_color, -1)
                        
                        cv2.putText(annotated_frame, label_text,
                                  (int(bbox[0]), int(bbox[1]) - 5),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                        
                        player_idx += 1
                
                # Draw ball
                if detected_ball_src_pos is not None:
                    cv2.circle(annotated_frame, 
                             (int(detected_ball_src_pos[0]), int(detected_ball_src_pos[1])),
                             10, (0, 255, 0), -1)
                
                # Display every 10th processed frame to avoid UI lag
                if (frame_idx // frame_skip) % 10 == 0:
                    video_placeholder.image(annotated_frame, channels="BGR", use_container_width=True)
                
                # Save if requested
                if save_output:
                    # Create tactical map view
                    tac_map_copy = tac_map.copy()
                    
                    # Draw players on tactical map
                    for i, (dst_pt, team_idx) in enumerate(zip(pred_dst_pts, players_teams_list)):
                        team_name = list(colors_dic.keys())[team_idx]
                        team_color = colors_dic[team_name][0]
                        cv2.circle(tac_map_copy, (int(dst_pt[0]), int(dst_pt[1])), 8, team_color, -1)
                    
                    # Combine frames
                    border_color = [255, 255, 255]
                    annotated_frame = cv2.copyMakeBorder(annotated_frame, 40, 10, 10, 10, 
                                                        cv2.BORDER_CONSTANT, value=border_color)
                    tac_map_copy = cv2.copyMakeBorder(tac_map_copy, 70, 50, 10, 10, 
                                                     cv2.BORDER_CONSTANT, value=border_color)
                    tac_map_copy = cv2.resize(tac_map_copy, (tac_map_copy.shape[1], annotated_frame.shape[0]))
                    final_frame = cv2.hconcat((annotated_frame, tac_map_copy))
                    
                    output.write(final_frame)
            
            # Cleanup
            cap.release()
            if save_output:
                output.release()
                st.success(f"✅ Video saved to: {output_path}")
            
            st.session_state.detection_done = True
            status_text.text(f"✅ Analysis complete! Processed {frame_idx} frames ({frame_idx // frame_skip} analyzed)")
            progress_bar.progress(1.0)
            
            # Show performance summary
            st.success(f"""
            ✅ **Analysis Complete!**
            - Total Frames: {frame_idx:,}
            - Frames Analyzed: {frame_idx // frame_skip:,} (skipped every {frame_skip} frames)
            - Unique Players Tracked: {len(player_tracker)}
            - Processing Time: ~{(frame_idx / fps_vid):.1f}s video duration
            """)
    
    with tab2:
        st.header("Team Statistics Dashboard")
        
        if not st.session_state.detection_done:
            st.info("👆 Run detection first to see team statistics")
        else:
            dashboard_data = st.session_state.analytics.get_dashboard_data()
            
            # Overview metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Frames", f"{dashboard_data['match']['total_frames']:,}")
            with col2:
                st.metric("Duration", f"{dashboard_data['match']['duration_seconds']:.1f}s")
            with col3:
                st.metric(f"{team1_name} Possession", f"{dashboard_data['team1']['possession']:.1f}%")
            with col4:
                st.metric(f"{team2_name} Possession", f"{dashboard_data['team2']['possession']:.1f}%")
            
            st.markdown("---")
            
            # Charts
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                fig_pie = create_possession_pie(
                    dashboard_data['team1']['possession'],
                    dashboard_data['team2']['possession'],
                    team1_name, team2_name
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col_chart2:
                # Calculate total touches
                team1_touches = sum([p['touches'] for p in st.session_state.analytics.player_stats.values() 
                                    if p.get('team') == 'team1'])
                team2_touches = sum([p['touches'] for p in st.session_state.analytics.player_stats.values() 
                                    if p.get('team') == 'team2'])
                
                team1_custom = {
                    'passes_completed': dashboard_data['team1']['passes_completed'],
                    'pass_accuracy': dashboard_data['team1']['pass_accuracy'],
                    'total_touches': team1_touches,
                    'avg_distance': dashboard_data['team1']['avg_distance']
                }
                
                team2_custom = {
                    'passes_completed': dashboard_data['team2']['passes_completed'],
                    'pass_accuracy': dashboard_data['team2']['pass_accuracy'],
                    'total_touches': team2_touches,
                    'avg_distance': dashboard_data['team2']['avg_distance']
                }
                
                fig_bar = create_stats_bar_chart(team1_custom, team2_custom, team1_name, team2_name)
                st.plotly_chart(fig_bar, use_container_width=True)
            
            # Detailed stats tables
            st.subheader(f"🔵 {team1_name} Detailed Statistics")
            team1_metrics = pd.DataFrame({
                'Metric': ['Possession %', 'Passes Attempted', 'Passes Completed', 'Pass Accuracy %', 
                          'Active Players', 'Avg Distance (px)'],
                'Value': [
                    f"{dashboard_data['team1']['possession']:.1f}%",
                    dashboard_data['team1']['passes_attempted'],
                    dashboard_data['team1']['passes_completed'],
                    f"{dashboard_data['team1']['pass_accuracy']:.1f}%",
                    dashboard_data['team1']['active_players'],
                    f"{dashboard_data['team1']['avg_distance']:.0f}"
                ]
            })
            st.dataframe(team1_metrics, use_container_width=True, hide_index=True)
            
            st.subheader(f"🔴 {team2_name} Detailed Statistics")
            team2_metrics = pd.DataFrame({
                'Metric': ['Possession %', 'Passes Attempted', 'Passes Completed', 'Pass Accuracy %', 
                          'Active Players', 'Avg Distance (px)'],
                'Value': [
                    f"{dashboard_data['team2']['possession']:.1f}%",
                    dashboard_data['team2']['passes_attempted'],
                    dashboard_data['team2']['passes_completed'],
                    f"{dashboard_data['team2']['pass_accuracy']:.1f}%",
                    dashboard_data['team2']['active_players'],
                    f"{dashboard_data['team2']['avg_distance']:.0f}"
                ]
            })
            st.dataframe(team2_metrics, use_container_width=True, hide_index=True)
    
    with tab3:
        st.header("Player Details & Name Assignment")
        
        if not st.session_state.detection_done:
            st.info("👆 Run detection first to see player details")
        else:
            st.subheader("🏷️ Assign Player Names")
            st.markdown("*Assign names to detected players. Changes will appear in future analyses.*")
            
            all_players = list(st.session_state.analytics.player_stats.keys())
            
            if len(all_players) == 0:
                st.warning("No players detected yet")
            else:
                # Name assignment section
                st.markdown("### Player Name Editor")
                cols_per_row = 4
                rows = (len(all_players) + cols_per_row - 1) // cols_per_row
                
                for row in range(rows):
                    cols = st.columns(cols_per_row)
                    for col_idx in range(cols_per_row):
                        player_idx = row * cols_per_row + col_idx
                        if player_idx < len(all_players):
                            player_id = all_players[player_idx]
                            player_info = st.session_state.analytics.get_player_info(player_id)
                            
                            with cols[col_idx]:
                                current_name = st.session_state.player_names.get(player_id, f"Player {player_id}")
                                team_label = player_info.get('team', 'Unknown')
                                
                                new_name = st.text_input(
                                    f"P{player_id} ({team_label})",
                                    value=current_name,
                                    key=f"player_name_{player_id}"
                                )
                                
                                if new_name != current_name:
                                    st.session_state.player_names[player_id] = new_name
                
                st.markdown("---")
                
                # Player selection for detailed view
                st.subheader("📊 Player Performance Details")
                
                selected_player = st.selectbox(
                    "Select Player",
                    options=all_players,
                    format_func=lambda x: st.session_state.player_names.get(x, f"Player {x}")
                )
                
                if selected_player is not None:
                    player_info = st.session_state.analytics.get_player_info(selected_player)
                    
                    if player_info:
                        player_name = st.session_state.player_names.get(selected_player, f"Player {selected_player}")
                        
                        st.markdown(f"### {player_name}")
                        st.markdown(f"**Team:** {player_info['team']}")
                        
                        # Metrics
                        p_col1, p_col2, p_col3, p_col4 = st.columns(4)
                        
                        with p_col1:
                            st.metric("Touches", player_info['touches'])
                        with p_col2:
                            st.metric("Distance (px)", f"{player_info['total_distance']:.0f}")
                        with p_col3:
                            st.metric("Passes Made", player_info['passes_made'])
                        with p_col4:
                            st.metric("Pass Accuracy", f"{player_info['pass_accuracy']:.1f}%")
                        
                        p_col5, p_col6, p_col7, p_col8 = st.columns(4)
                        
                        with p_col5:
                            st.metric("Passes Completed", player_info['passes_completed'])
                        with p_col6:
                            st.metric("Velocity", f"{player_info['velocity']:.1f} px/frame")
                        with p_col7:
                            st.metric("Shots", player_info['shots'])
                        with p_col8:
                            st.metric("ID", player_info['id'])
                        
                        # Heat map
                        st.subheader("Position Heat Map")
                        if np.sum(player_info['heat_map']) > 0:
                            fig_heat = px.imshow(
                                player_info['heat_map'],
                                labels=dict(x="Field Width", y="Field Height", color="Activity"),
                                color_continuous_scale="Reds",
                                title=f"{player_name} Position Heat Map"
                            )
                            fig_heat.update_layout(height=400)
                            st.plotly_chart(fig_heat, use_container_width=True)
                        else:
                            st.info("Not enough position data for heat map")
    
    with tab4:
        st.header("Match Report")
        
        if not st.session_state.detection_done:
            st.info("👆 Run detection first to generate match report")
        else:
            dashboard_data = st.session_state.analytics.get_dashboard_data()
            
            st.markdown(f"""
            # ⚽ Match Report
            
            ## Teams
            - **{team1_name}** vs **{team2_name}**
            
            ## Match Duration
            - **Total Frames:** {dashboard_data['match']['total_frames']:,}
            - **Duration:** {dashboard_data['match']['duration_seconds']:.1f} seconds
            - **FPS:** {dashboard_data['match']['fps']:.1f}
            
            ## Possession
            - **{team1_name}:** {dashboard_data['team1']['possession']:.1f}%
            - **{team2_name}:** {dashboard_data['team2']['possession']:.1f}%
            
            ## Passing Statistics
            
            ### {team1_name}
            - Passes Attempted: {dashboard_data['team1']['passes_attempted']}
            - Passes Completed: {dashboard_data['team1']['passes_completed']}
            - Pass Accuracy: {dashboard_data['team1']['pass_accuracy']:.1f}%
            
            ### {team2_name}
            - Passes Attempted: {dashboard_data['team2']['passes_attempted']}
            - Passes Completed: {dashboard_data['team2']['passes_completed']}
            - Pass Accuracy: {dashboard_data['team2']['pass_accuracy']:.1f}%
            
            ## Player Summary
            - **{team1_name} Active Players:** {dashboard_data['team1']['active_players']}
            - **{team2_name} Active Players:** {dashboard_data['team2']['active_players']}
            
            ---
            *Report generated on {time.strftime('%Y-%m-%d %H:%M:%S')}*
            """)
            
            # Export option
            if export_stats:
                export_data = {
                    'match_info': {
                        'team1': team1_name,
                        'team2': team2_name,
                        'total_frames': dashboard_data['match']['total_frames'],
                        'duration': dashboard_data['match']['duration_seconds']
                    },
                    'team_stats': {
                        'team1': dashboard_data['team1'],
                        'team2': dashboard_data['team2']
                    },
                    'player_names': st.session_state.player_names
                }
                
                st.download_button(
                    label="📥 Download JSON Report",
                    data=json.dumps(export_data, indent=2),
                    file_name=f"match_report_{int(time.time())}.json",
                    mime="application/json"
                )


if __name__ == "__main__":
    main()
