# Import libraries
import numpy as np
import pandas as pd
import requests
import cv2
import skimage
from PIL import Image, ImageColor
from ultralytics import YOLO
from sklearn.metrics import mean_squared_error
import json
import yaml
import time
from typing import Dict, List, Tuple, Optional, Generator


class StreamDetector:
    """
    Football detection system for processing live video streams.
    Works with frame-by-frame stream input without knowing video duration.
    """
    
    def __init__(self, models_path: str = "../models"):
        """
        Initialize the detector with models and configuration.
        
        Args:
            models_path: Path to the models directory
        """
        self.models_path = models_path
        
        # Load models
        print("Loading YOLO models...")
        self.model_players = YOLO(f"{models_path}/Yolo8L Players/weights/best.pt")
        self.model_keypoints = YOLO(f"{models_path}/Yolo8M Field Keypoints/weights/best.pt")
        print("Models loaded successfully!")
        
        # Load configuration
        self.keypoints_map_pos, self.classes_names_dic, self.labels_dic = self._load_labels_dics()
        
        # Load tactical map
        self.tactical_map = cv2.imread('../tactical map.jpg')
        self.tac_width = self.tactical_map.shape[0]
        self.tac_height = self.tactical_map.shape[1]
        
        # Detection state variables
        self.homography_matrix = None
        self.detected_labels_prev = None
        self.detected_labels_src_pts_prev = None
        self.ball_track_history = {'src': [], 'dst': []}
        self.nbr_frames_no_ball = 0
        self.prev_frame_time = 0
        self.frame_count = 0
        
    def _load_labels_dics(self) -> Tuple[Dict, Dict, Dict]:
        """Load label dictionaries from configuration files."""
        # Get tactical map keypoints positions dictionary
        json_path = "../pitch map labels position.json"
        with open(json_path, 'r') as f:
            keypoints_map_pos = json.load(f)

        # Get football field keypoints numerical to alphabetical mapping
        yaml_path = "../config pitch dataset.yaml"
        with open(yaml_path, 'r') as file:
            classes_names_dic = yaml.safe_load(file)
        classes_names_dic = classes_names_dic['names']

        # Get football field keypoints numerical to alphabetical mapping
        yaml_path = "../config players dataset.yaml"
        with open(yaml_path, 'r') as file:
            labels_dic = yaml.safe_load(file)
        labels_dic = labels_dic['names']
        
        return keypoints_map_pos, classes_names_dic, labels_dic
    
    def create_colors_info(self, team1_name: str, team1_p_color: str, team1_gk_color: str,
                          team2_name: str, team2_p_color: str, team2_gk_color: str) -> Tuple[Dict, List]:
        """
        Create team color information for detection.
        
        Args:
            team1_name: Name of first team
            team1_p_color: Player color for team 1 (hex)
            team1_gk_color: Goalkeeper color for team 1 (hex)
            team2_name: Name of second team
            team2_p_color: Player color for team 2 (hex)
            team2_gk_color: Goalkeeper color for team 2 (hex)
            
        Returns:
            Tuple of (colors_dic, color_list_lab)
        """
        team1_p_color_rgb = ImageColor.getcolor(team1_p_color, "RGB")
        team1_gk_color_rgb = ImageColor.getcolor(team1_gk_color, "RGB")
        team2_p_color_rgb = ImageColor.getcolor(team2_p_color, "RGB")
        team2_gk_color_rgb = ImageColor.getcolor(team2_gk_color, "RGB")

        colors_dic = {
            team1_name: [team1_p_color_rgb, team1_gk_color_rgb],
            team2_name: [team2_p_color_rgb, team2_gk_color_rgb]
        }
        colors_list = colors_dic[team1_name] + colors_dic[team2_name]
        color_list_lab = [skimage.color.rgb2lab([i/255 for i in c]) for c in colors_list]
        
        return colors_dic, color_list_lab
    
    def reset_tracking(self):
        """Reset tracking state (useful when switching streams)."""
        self.homography_matrix = None
        self.detected_labels_prev = None
        self.detected_labels_src_pts_prev = None
        self.ball_track_history = {'src': [], 'dst': []}
        self.nbr_frames_no_ball = 0
        self.frame_count = 0
        self.prev_frame_time = 0
    
    def detect_frame(self, frame: np.ndarray, colors_dic: Dict, color_list_lab: List,
                    hyper_params: Dict, ball_track_hyperparams: Dict, 
                    plot_hyperparams: Dict, num_pal_colors: int = 3) -> Tuple[np.ndarray, Dict]:
        """
        Process a single frame and return annotated frame with detection info.
        
        Args:
            frame: Input frame (BGR format)
            colors_dic: Team colors dictionary
            color_list_lab: Team colors in LAB space
            hyper_params: Detection hyperparameters
            ball_track_hyperparams: Ball tracking hyperparameters
            plot_hyperparams: Plotting options
            num_pal_colors: Number of palette colors to extract
            
        Returns:
            Tuple of (annotated_frame, detection_stats)
        """
        self.frame_count += 1
        
        # Unpack hyperparameters
        show_k = plot_hyperparams[0]
        show_pal = plot_hyperparams[1]
        show_b = plot_hyperparams[2]
        show_p = plot_hyperparams[3]
        
        p_conf = hyper_params[0]
        k_conf = hyper_params[1]
        k_d_tol = hyper_params[2]
        
        nbr_frames_no_ball_thresh = ball_track_hyperparams[0]
        ball_track_dist_thresh = ball_track_hyperparams[1]
        max_track_length = ball_track_hyperparams[2]
        
        nbr_team_colors = len(list(colors_dic.values())[0])
        
        # Reset tactical map for this frame
        tac_map_copy = self.tactical_map.copy()
        
        # Reset ball track if too many frames without detection
        if self.nbr_frames_no_ball > nbr_frames_no_ball_thresh:
            self.ball_track_history['dst'] = []
            self.ball_track_history['src'] = []
        
        # Run YOLO inference
        results_players = self.model_players(frame, conf=p_conf)
        results_keypoints = self.model_keypoints(frame, conf=k_conf)
        
        # Extract detection information
        bboxes_p = results_players[0].boxes.xyxy.cpu().numpy()
        bboxes_p_c = results_players[0].boxes.xywh.cpu().numpy()
        labels_p = list(results_players[0].boxes.cls.cpu().numpy())
        confs_p = list(results_players[0].boxes.conf.cpu().numpy())
        
        bboxes_k = results_keypoints[0].boxes.xyxy.cpu().numpy()
        bboxes_k_c = results_keypoints[0].boxes.xywh.cpu().numpy()
        labels_k = list(results_keypoints[0].boxes.cls.cpu().numpy())
        
        # Convert detected numerical labels to alphabetical labels
        detected_labels = [self.classes_names_dic[i] for i in labels_k]
        
        # Extract detected field keypoints coordinates
        detected_labels_src_pts = np.array([list(np.round(bboxes_k_c[i][:2]).astype(int)) 
                                           for i in range(bboxes_k_c.shape[0])])
        
        # Get the detected field keypoints coordinates on the tactical map
        detected_labels_dst_pts = np.array([self.keypoints_map_pos[i] for i in detected_labels])
        
        # Calculate Homography transformation matrix
        update_homography = False
        if len(detected_labels) > 3:
            if self.frame_count > 1 and self.detected_labels_prev is not None:
                common_labels = set(self.detected_labels_prev) & set(detected_labels)
                if len(common_labels) > 3:
                    common_label_idx_prev = [self.detected_labels_prev.index(i) for i in common_labels]
                    common_label_idx_curr = [detected_labels.index(i) for i in common_labels]
                    coor_common_label_prev = self.detected_labels_src_pts_prev[common_label_idx_prev]
                    coor_common_label_curr = detected_labels_src_pts[common_label_idx_curr]
                    coor_error = mean_squared_error(coor_common_label_prev, coor_common_label_curr)
                    update_homography = coor_error > k_d_tol
                else:
                    update_homography = True
            else:
                update_homography = True
            
            if update_homography:
                self.homography_matrix, mask = cv2.findHomography(detected_labels_src_pts, 
                                                                  detected_labels_dst_pts)
        
        # Process players and ball if homography is available
        detected_ball_src_pos = None
        players_teams_list = []
        obj_palette_list = []
        pred_dst_pts = []
        
        if self.homography_matrix is not None:
            self.detected_labels_prev = detected_labels.copy()
            self.detected_labels_src_pts_prev = detected_labels_src_pts.copy()
            
            bboxes_p_c_0 = bboxes_p_c[[i == 0 for i in labels_p], :]
            bboxes_p_c_2 = bboxes_p_c[[i == 2 for i in labels_p], :]
            
            # Get player positions
            detected_ppos_src_pts = bboxes_p_c_0[:, :2] + np.array([[0] * bboxes_p_c_0.shape[0], 
                                                                     bboxes_p_c_0[:, 3] / 2]).transpose()
            
            # Get ball position
            detected_ball_src_pos = bboxes_p_c_2[0, :2] if bboxes_p_c_2.shape[0] > 0 else None
            
            if detected_ball_src_pos is None:
                self.nbr_frames_no_ball += 1
            else:
                self.nbr_frames_no_ball = 0
            
            # Transform player positions to tactical map
            pred_dst_pts = []
            for pt in detected_ppos_src_pts:
                pt = np.append(np.array(pt), np.array([1]), axis=0)
                dest_point = np.matmul(self.homography_matrix, np.transpose(pt))
                dest_point = dest_point / dest_point[2]
                pred_dst_pts.append(list(np.transpose(dest_point)[:2]))
            pred_dst_pts = np.array(pred_dst_pts)
            
            # Transform ball position to tactical map
            detected_ball_dst_pos = None
            if detected_ball_src_pos is not None:
                pt = np.append(np.array(detected_ball_src_pos), np.array([1]), axis=0)
                dest_point = np.matmul(self.homography_matrix, np.transpose(pt))
                dest_point = dest_point / dest_point[2]
                detected_ball_dst_pos = np.transpose(dest_point)
                
                # Track ball history
                if show_b:
                    if len(self.ball_track_history['src']) > 0:
                        if np.linalg.norm(detected_ball_src_pos - self.ball_track_history['src'][-1]) < ball_track_dist_thresh:
                            self.ball_track_history['src'].append((int(detected_ball_src_pos[0]), 
                                                                  int(detected_ball_src_pos[1])))
                            self.ball_track_history['dst'].append((int(detected_ball_dst_pos[0]), 
                                                                  int(detected_ball_dst_pos[1])))
                        else:
                            self.ball_track_history['src'] = [(int(detected_ball_src_pos[0]), 
                                                              int(detected_ball_src_pos[1]))]
                            self.ball_track_history['dst'] = [(int(detected_ball_dst_pos[0]), 
                                                              int(detected_ball_dst_pos[1]))]
                    else:
                        self.ball_track_history['src'].append((int(detected_ball_src_pos[0]), 
                                                              int(detected_ball_src_pos[1])))
                        self.ball_track_history['dst'].append((int(detected_ball_dst_pos[0]), 
                                                              int(detected_ball_dst_pos[1])))
                
                # Limit track history
                if len(self.ball_track_history['src']) > max_track_length:
                    self.ball_track_history['src'].pop(0)
                    self.ball_track_history['dst'].pop(0)
            
            # Team prediction for players
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            obj_palette_list = []
            palette_interval = (0, num_pal_colors)
            
            for i, j in enumerate(list(results_players[0].boxes.cls.cpu().numpy())):
                if int(j) == 0:
                    bbox = results_players[0].boxes.xyxy.cpu().numpy()[i, :]
                    obj_img = frame_rgb[int(bbox[1]):int(bbox[3]), int(bbox[0]):int(bbox[2])]
                    obj_img_w, obj_img_h = obj_img.shape[1], obj_img.shape[0]
                    
                    center_filter_x1 = np.max([(obj_img_w // 2) - (obj_img_w // 5), 1])
                    center_filter_x2 = (obj_img_w // 2) + (obj_img_w // 5)
                    center_filter_y1 = np.max([(obj_img_h // 3) - (obj_img_h // 5), 1])
                    center_filter_y2 = (obj_img_h // 3) + (obj_img_h // 5)
                    center_filter = obj_img[center_filter_y1:center_filter_y2, 
                                          center_filter_x1:center_filter_x2]
                    
                    obj_pil_img = Image.fromarray(np.uint8(center_filter))
                    reduced = obj_pil_img.convert("P", palette=Image.Palette.WEB)
                    palette = reduced.getpalette()
                    palette = [palette[3 * n:3 * n + 3] for n in range(256)]
                    color_count = [(n, palette[m]) for n, m in reduced.getcolors()]
                    RGB_df = pd.DataFrame(color_count, columns=['cnt', 'RGB']).sort_values(
                        by='cnt', ascending=False).iloc[palette_interval[0]:palette_interval[1], :]
                    palette = list(RGB_df.RGB)
                    obj_palette_list.append(palette)
            
            # Calculate distances and predict teams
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
        
        # Annotate frame
        annotated_frame = self._annotate_frame(
            frame, bboxes_p, labels_p, confs_p, bboxes_k,
            obj_palette_list, players_teams_list, pred_dst_pts,
            detected_ball_src_pos, tac_map_copy, colors_dic,
            show_k, show_pal, show_b, show_p
        )
        
        # Calculate FPS
        new_frame_time = time.time()
        fps = 1 / (new_frame_time - self.prev_frame_time) if self.prev_frame_time > 0 else 0
        self.prev_frame_time = new_frame_time
        
        # Add FPS to frame
        cv2.putText(annotated_frame, f"FPS: {int(fps)}", (20, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
        
        # Prepare detailed player information for analytics
        players_info = []
        if len(bboxes_p) > 0 and len(players_teams_list) > 0:
            for idx, (bbox, label, conf) in enumerate(zip(bboxes_p, labels_p, confs_p)):
                if label == 0 and idx < len(players_teams_list):  # Player
                    team_idx = players_teams_list[idx]
                    team_name = list(colors_dic.keys())[team_idx]
                    players_info.append({
                        'id': idx,
                        'bbox': bbox.tolist(),
                        'confidence': float(conf),
                        'team': 'team1' if team_idx == 0 else 'team2',
                        'team_name': team_name
                    })
        
        # Detection statistics
        stats = {
            'frame_count': self.frame_count,
            'fps': int(fps),
            'players_detected': len([l for l in labels_p if l == 0]),
            'ball_detected': detected_ball_src_pos is not None,
            'ball_position': detected_ball_src_pos.tolist() if detected_ball_src_pos is not None else None,
            'keypoints_detected': len(detected_labels),
            'homography_available': self.homography_matrix is not None,
            'players': players_info  # Detailed player information
        }
        
        return annotated_frame, stats
    
    def _annotate_frame(self, frame, bboxes_p, labels_p, confs_p, bboxes_k,
                       obj_palette_list, players_teams_list, pred_dst_pts,
                       detected_ball_src_pos, tac_map_copy, colors_dic,
                       show_k, show_pal, show_b, show_p):
        """Annotate frame with detections and tactical map."""
        ball_color_bgr = (0, 0, 255)
        j = 0
        palette_box_size = 10
        annotated_frame = frame.copy()
        
        # Loop over all detected objects
        for i in range(bboxes_p.shape[0]):
            conf = confs_p[i]
            if labels_p[i] == 0:  # Players
                # Display color palette
                if show_pal and j < len(obj_palette_list):
                    palette = obj_palette_list[j]
                    for k, c in enumerate(palette):
                        c_bgr = c[::-1]
                        annotated_frame = cv2.rectangle(annotated_frame, 
                                                       (int(bboxes_p[i, 2]) + 3,
                                                        int(bboxes_p[i, 1]) + k * palette_box_size),
                                                       (int(bboxes_p[i, 2]) + palette_box_size,
                                                        int(bboxes_p[i, 1]) + (palette_box_size) * (k + 1)),
                                                       c_bgr, -1)
                
                if j < len(players_teams_list):
                    team_name = list(colors_dic.keys())[players_teams_list[j]]
                    color_rgb = colors_dic[team_name][0]
                    color_bgr = color_rgb[::-1]
                    
                    if show_p:
                        annotated_frame = cv2.rectangle(annotated_frame, 
                                                       (int(bboxes_p[i, 0]), int(bboxes_p[i, 1])),
                                                       (int(bboxes_p[i, 2]), int(bboxes_p[i, 3])), 
                                                       color_bgr, 1)
                        annotated_frame = cv2.putText(annotated_frame, team_name + f" {conf:.2f}",
                                                     (int(bboxes_p[i, 0]), int(bboxes_p[i, 1]) - 10),
                                                     cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_bgr, 2)
                    
                    # Add to tactical map
                    if self.homography_matrix is not None and j < len(pred_dst_pts):
                        tac_map_copy = cv2.circle(tac_map_copy, 
                                                 (int(pred_dst_pts[j][0]), int(pred_dst_pts[j][1])),
                                                 radius=5, color=color_bgr, thickness=-1)
                        tac_map_copy = cv2.circle(tac_map_copy, 
                                                 (int(pred_dst_pts[j][0]), int(pred_dst_pts[j][1])),
                                                 radius=5, color=(0, 0, 0), thickness=1)
                    j += 1
            else:  # Other detections (referee, ball)
                annotated_frame = cv2.rectangle(annotated_frame, 
                                               (int(bboxes_p[i, 0]), int(bboxes_p[i, 1])),
                                               (int(bboxes_p[i, 2]), int(bboxes_p[i, 3])), 
                                               (255, 255, 255), 1)
                annotated_frame = cv2.putText(annotated_frame, 
                                             self.labels_dic[labels_p[i]] + f" {conf:.2f}",
                                             (int(bboxes_p[i, 0]), int(bboxes_p[i, 1]) - 10),
                                             cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Draw ball on tactical map
        if detected_ball_src_pos is not None and self.homography_matrix is not None:
            # Ball position already calculated in detect_frame
            if len(self.ball_track_history['dst']) > 0:
                last_ball_pos = self.ball_track_history['dst'][-1]
                tac_map_copy = cv2.circle(tac_map_copy, last_ball_pos, 
                                         radius=5, color=ball_color_bgr, thickness=3)
        
        # Show keypoints
        if show_k:
            for i in range(bboxes_k.shape[0]):
                annotated_frame = cv2.rectangle(annotated_frame, 
                                               (int(bboxes_k[i, 0]), int(bboxes_k[i, 1])),
                                               (int(bboxes_k[i, 2]), int(bboxes_k[i, 3])), 
                                               (0, 0, 0), 1)
        
        # Draw ball tracks
        if len(self.ball_track_history['dst']) > 1:
            points = np.hstack(self.ball_track_history['dst']).astype(np.int32).reshape((-1, 1, 2))
            tac_map_copy = cv2.polylines(tac_map_copy, [points], isClosed=False, 
                                        color=(0, 0, 100), thickness=2)
        
        # Combine frame and tactical map
        border_color = [255, 255, 255]
        annotated_frame = cv2.copyMakeBorder(annotated_frame, 40, 10, 10, 10, 
                                            cv2.BORDER_CONSTANT, value=border_color)
        tac_map_copy = cv2.copyMakeBorder(tac_map_copy, 70, 50, 10, 10, 
                                         cv2.BORDER_CONSTANT, value=border_color)
        tac_map_copy = cv2.resize(tac_map_copy, (tac_map_copy.shape[1], annotated_frame.shape[0]))
        final_img = cv2.hconcat((annotated_frame, tac_map_copy))
        
        # Add info
        cv2.putText(final_img, "Tactical Map", (1370, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
        
        return final_img


def get_available_videos(server_url: str = "http://localhost:3000") -> List[Dict]:
    """
    Get list of available videos from the streaming server.
    
    Args:
        server_url: URL of the Node.js streaming server
        
    Returns:
        List of video dictionaries with name and stream path
    """
    try:
        response = requests.get(f"{server_url}/api/videos", timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get('videos', [])
    except Exception as e:
        print(f"Error fetching videos: {e}")
        return []


def stream_frames(stream_url: str) -> Generator[np.ndarray, None, None]:
    """
    Generator that yields frames from an MJPEG stream.
    
    Args:
        stream_url: Full URL to the MJPEG stream
        
    Yields:
        Individual frames as numpy arrays (BGR format)
    """
    try:
        # Open stream with OpenCV
        cap = cv2.VideoCapture(stream_url)
        
        if not cap.isOpened():
            print(f"Failed to open stream: {stream_url}")
            return
        
        print(f"Stream opened successfully: {stream_url}")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Stream ended or failed to read frame")
                break
            
            yield frame
        
        cap.release()
        
    except Exception as e:
        print(f"Error in stream_frames: {e}")
        return
