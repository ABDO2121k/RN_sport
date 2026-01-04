# Import libraries
import numpy as np
import cv2
from typing import Dict, List, Tuple, Optional
from collections import defaultdict, deque
import time


class AnalyticsTracker:
    """
    Advanced analytics tracker for football matches.
    Tracks passes, possessions, player statistics, and team performance.
    """
    
    def __init__(self):
        """Initialize analytics tracker."""
        self.reset_all()
        
    def reset_all(self):
        """Reset all tracking data."""
        # Team statistics
        self.team_stats = {
            'team1': {
                'name': 'Team 1',
                'possession_frames': 0,
                'passes_attempted': 0,
                'passes_completed': 0,
                'shots': 0,
                'corners': 0,
                'offsides': 0,
                'fouls': 0,
                'yellow_cards': 0,
                'red_cards': 0,
                'players_positions': {},  # player_id -> (x, y)
                'players_velocities': {},  # player_id -> velocity
                'players_distance': {},  # player_id -> total distance
            },
            'team2': {
                'name': 'Team 2',
                'possession_frames': 0,
                'passes_attempted': 0,
                'passes_completed': 0,
                'shots': 0,
                'corners': 0,
                'offsides': 0,
                'fouls': 0,
                'yellow_cards': 0,
                'red_cards': 0,
                'players_positions': {},
                'players_velocities': {},
                'players_distance': {},
            }
        }
        
        # Player-specific statistics
        self.player_stats = defaultdict(lambda: {
            'id': None,
            'team': None,
            'position': (0, 0),
            'velocity': 0.0,
            'total_distance': 0.0,
            'passes_made': 0,
            'passes_received': 0,
            'passes_completed': 0,
            'touches': 0,
            'shots': 0,
            'fouls': 0,
            'yellow_cards': 0,
            'red_cards': 0,
            'position_history': deque(maxlen=50),  # Last 50 positions
            'heat_map': np.zeros((10, 10)),  # 10x10 grid for heat map
        })
        
        # Ball tracking
        self.ball_position = None
        self.ball_history = deque(maxlen=30)  # Last 30 ball positions
        self.ball_holder = None  # Current player with ball
        self.ball_holder_team = None
        self.pass_in_progress = False
        self.pass_start_player = None
        self.pass_start_position = None
        
        # Game flow tracking
        self.possession_history = deque(maxlen=300)  # Last 300 frames (10 sec at 30fps)
        self.total_frames = 0
        self.last_possession_change = 0
        
        # Performance metrics
        self.fps = 0
        self.processing_times = deque(maxlen=30)
        
    def update_team_names(self, team1_name: str, team2_name: str):
        """Update team names."""
        self.team_stats['team1']['name'] = team1_name
        self.team_stats['team2']['name'] = team2_name
        
    def update_frame(self, frame_data: Dict, frame_number: int):
        """
        Update all tracking data based on frame detection results.
        
        Args:
            frame_data: Dictionary containing:
                - players: List of detected players with (bbox, team, player_id)
                - ball: Ball position (x, y) or None
                - team_assignments: Dict mapping player_id to team
            frame_number: Current frame number
        """
        start_time = time.time()
        self.total_frames = frame_number
        
        # Extract frame data
        players = frame_data.get('players', [])
        ball_pos = frame_data.get('ball', None)
        team_assignments = frame_data.get('team_assignments', {})
        
        # Update ball tracking
        if ball_pos:
            self.ball_position = ball_pos
            self.ball_history.append(ball_pos)
            
        # Update player positions and calculate statistics
        current_players = {}
        
        for player_data in players:
            bbox = player_data.get('bbox', None)
            team = player_data.get('team', None)
            player_id = player_data.get('player_id', None)
            
            if bbox is None or team is None or player_id is None:
                continue
                
            # Calculate center position
            x1, y1, x2, y2 = bbox
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            position = (center_x, center_y)
            
            current_players[player_id] = {
                'team': team,
                'position': position,
                'bbox': bbox
            }
            
            # Update player stats
            player_stat = self.player_stats[player_id]
            player_stat['id'] = player_id
            player_stat['team'] = team
            
            # Calculate velocity if we have previous position
            if player_stat['position'] != (0, 0):
                prev_pos = player_stat['position']
                distance = np.sqrt((center_x - prev_pos[0])**2 + (center_y - prev_pos[1])**2)
                player_stat['total_distance'] += distance
                player_stat['velocity'] = distance  # Distance per frame
                
                # Update team distance tracking
                team_key = 'team1' if team == 'team1' else 'team2'
                if player_id not in self.team_stats[team_key]['players_distance']:
                    self.team_stats[team_key]['players_distance'][player_id] = 0
                self.team_stats[team_key]['players_distance'][player_id] += distance
                
            player_stat['position'] = position
            player_stat['position_history'].append(position)
            
            # Update heat map (normalize to 10x10 grid)
            if hasattr(self, 'field_width') and hasattr(self, 'field_height'):
                grid_x = int((center_x / self.field_width) * 9)
                grid_y = int((center_y / self.field_height) * 9)
                grid_x = max(0, min(9, grid_x))
                grid_y = max(0, min(9, grid_y))
                player_stat['heat_map'][grid_y, grid_x] += 1
            
            # Update team positions
            team_key = 'team1' if team == 'team1' else 'team2'
            self.team_stats[team_key]['players_positions'][player_id] = position
            self.team_stats[team_key]['players_velocities'][player_id] = player_stat['velocity']
        
        # Detect ball possession
        if ball_pos and len(current_players) > 0:
            self._detect_ball_possession(ball_pos, current_players)
            
        # Detect passes
        if ball_pos:
            self._detect_passes(ball_pos, current_players)
            
        # Update possession statistics
        if self.ball_holder_team:
            team_key = self.ball_holder_team
            self.team_stats[team_key]['possession_frames'] += 1
            self.possession_history.append(team_key)
            
        # Calculate FPS
        processing_time = time.time() - start_time
        self.processing_times.append(processing_time)
        if len(self.processing_times) > 0:
            avg_time = sum(self.processing_times) / len(self.processing_times)
            self.fps = 1.0 / avg_time if avg_time > 0 else 0
            
    def _detect_ball_possession(self, ball_pos: Tuple[float, float], 
                                players: Dict):
        """
        Detect which player has possession of the ball.
        
        Args:
            ball_pos: Ball position (x, y)
            players: Dictionary of player_id -> player_data
        """
        ball_x, ball_y = ball_pos
        min_distance = float('inf')
        closest_player = None
        closest_team = None
        
        # Distance threshold for possession (in pixels)
        POSSESSION_THRESHOLD = 50
        
        for player_id, player_data in players.items():
            pos = player_data['position']
            distance = np.sqrt((ball_x - pos[0])**2 + (ball_y - pos[1])**2)
            
            if distance < min_distance:
                min_distance = distance
                closest_player = player_id
                closest_team = player_data['team']
        
        # Update possession if within threshold
        if min_distance < POSSESSION_THRESHOLD:
            # Check if possession changed
            if self.ball_holder != closest_player:
                # Possession changed
                if self.ball_holder is not None:
                    # Increment touches for new ball holder
                    self.player_stats[closest_player]['touches'] += 1
                    
                    # Check if this is a pass completion
                    if self.pass_in_progress and self.pass_start_player != closest_player:
                        # Different player, could be a pass
                        if self.pass_start_player and closest_team == self.player_stats.get(self.pass_start_player, {}).get('team'):
                            # Same team = completed pass
                            self._complete_pass(self.pass_start_player, closest_player, True)
                        else:
                            # Different team = intercepted pass
                            self._complete_pass(self.pass_start_player, closest_player, False)
                            
                self.ball_holder = closest_player
                self.ball_holder_team = closest_team
        else:
            # Ball is loose
            if self.ball_holder is not None:
                # Ball just left player - potential pass start
                self.pass_in_progress = True
                self.pass_start_player = self.ball_holder
                self.pass_start_position = self.player_stats[self.ball_holder]['position']
                
            self.ball_holder = None
            
    def _detect_passes(self, ball_pos: Tuple[float, float], players: Dict):
        """
        Detect and track passing events.
        
        Args:
            ball_pos: Ball position (x, y)
            players: Dictionary of player_id -> player_data
        """
        # Pass detection is handled in _detect_ball_possession
        # This method can be extended for more sophisticated pass detection
        pass
        
    def _complete_pass(self, from_player: int, to_player: int, successful: bool):
        """
        Record a completed or failed pass.
        
        Args:
            from_player: Player who made the pass
            to_player: Player who received/intercepted the pass
            successful: Whether the pass was successful
        """
        if from_player is None:
            return
            
        # Update passer statistics
        self.player_stats[from_player]['passes_made'] += 1
        
        # Get teams
        from_team = self.player_stats[from_player].get('team')
        to_team = self.player_stats[to_player].get('team') if to_player else None
        
        if from_team:
            team_key = from_team
            self.team_stats[team_key]['passes_attempted'] += 1
            
            if successful:
                self.team_stats[team_key]['passes_completed'] += 1
                self.player_stats[from_player]['passes_completed'] += 1
                if to_player:
                    self.player_stats[to_player]['passes_received'] += 1
        
        # Reset pass tracking
        self.pass_in_progress = False
        self.pass_start_player = None
        self.pass_start_position = None
        
    def set_field_dimensions(self, width: int, height: int):
        """Set field dimensions for heat map calculations."""
        self.field_width = width
        self.field_height = height
        
    def get_team_possession_percentage(self, team: str) -> float:
        """
        Calculate possession percentage for a team.
        
        Args:
            team: 'team1' or 'team2'
            
        Returns:
            Possession percentage (0-100)
        """
        total_possession = (self.team_stats['team1']['possession_frames'] + 
                          self.team_stats['team2']['possession_frames'])
        
        if total_possession == 0:
            return 0.0
            
        return (self.team_stats[team]['possession_frames'] / total_possession) * 100
        
    def get_pass_accuracy(self, team: str) -> float:
        """
        Calculate pass accuracy for a team.
        
        Args:
            team: 'team1' or 'team2'
            
        Returns:
            Pass accuracy percentage (0-100)
        """
        attempted = self.team_stats[team]['passes_attempted']
        
        if attempted == 0:
            return 0.0
            
        completed = self.team_stats[team]['passes_completed']
        return (completed / attempted) * 100
        
    def get_player_info(self, player_id: int) -> Dict:
        """
        Get detailed information about a specific player.
        
        Args:
            player_id: Player ID
            
        Returns:
            Dictionary with player statistics and info
        """
        if player_id not in self.player_stats:
            return {}
            
        player = self.player_stats[player_id]
        
        # Calculate pass accuracy
        pass_accuracy = 0.0
        if player['passes_made'] > 0:
            pass_accuracy = (player['passes_completed'] / player['passes_made']) * 100
            
        return {
            'id': player_id,
            'team': player['team'],
            'position': player['position'],
            'velocity': player['velocity'],
            'total_distance': player['total_distance'],
            'touches': player['touches'],
            'passes_made': player['passes_made'],
            'passes_completed': player['passes_completed'],
            'pass_accuracy': pass_accuracy,
            'shots': player['shots'],
            'heat_map': player['heat_map'],
        }
        
    def get_dashboard_data(self) -> Dict:
        """
        Get all data needed for the analytics dashboard.
        
        Returns:
            Dictionary with comprehensive match statistics
        """
        team1_possession = self.get_team_possession_percentage('team1')
        team2_possession = self.get_team_possession_percentage('team2')
        
        team1_pass_accuracy = self.get_pass_accuracy('team1')
        team2_pass_accuracy = self.get_pass_accuracy('team2')
        
        # Calculate average distance per team
        team1_avg_distance = 0
        if self.team_stats['team1']['players_distance']:
            team1_avg_distance = np.mean(list(self.team_stats['team1']['players_distance'].values()))
            
        team2_avg_distance = 0
        if self.team_stats['team2']['players_distance']:
            team2_avg_distance = np.mean(list(self.team_stats['team2']['players_distance'].values()))
        
        return {
            'team1': {
                'name': self.team_stats['team1']['name'],
                'possession': team1_possession,
                'passes_attempted': self.team_stats['team1']['passes_attempted'],
                'passes_completed': self.team_stats['team1']['passes_completed'],
                'pass_accuracy': team1_pass_accuracy,
                'shots': self.team_stats['team1']['shots'],
                'avg_distance': team1_avg_distance,
                'active_players': len(self.team_stats['team1']['players_positions']),
            },
            'team2': {
                'name': self.team_stats['team2']['name'],
                'possession': team2_possession,
                'passes_attempted': self.team_stats['team2']['passes_attempted'],
                'passes_completed': self.team_stats['team2']['passes_completed'],
                'pass_accuracy': team2_pass_accuracy,
                'shots': self.team_stats['team2']['shots'],
                'avg_distance': team2_avg_distance,
                'active_players': len(self.team_stats['team2']['players_positions']),
            },
            'match': {
                'total_frames': self.total_frames,
                'fps': self.fps,
                'duration_seconds': self.total_frames / max(self.fps, 1) if self.fps > 0 else 0,
            }
        }
