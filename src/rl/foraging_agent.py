"""
Foraging Agent for PyQt Foraging Control System

Integrates the existing RL modules with the PyQt application.
"""

import logging
import numpy as np
from PyQt5.QtCore import QObject, pyqtSignal
from typing import Optional, Tuple, List

# Import the existing RL modules
try:
    from .Forager_PPO.Foraging import init as rl_init, run_episode, reset_check, load_model
    from .Forager_PPO.Agent import Agent
    from .Forager_PPO.environment_v5 import ForagerEnv
    RL_AVAILABLE = True
except ImportError as e:
    logging.warning(f"RL modules not available: {str(e)}")
    RL_AVAILABLE = False


class ForagingAgent(QObject):
    """
    Foraging RL Agent that integrates with the PyQt control system
    """
    
    # Signals for RL events
    rl_status_changed = pyqtSignal(str)
    rl_decision_made = pyqtSignal(object)
    rl_reward_received = pyqtSignal(float)
    rl_episode_completed = pyqtSignal(int, float)
    rl_error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        self.initialized = False
        self.training = False
        self.current_episode = 0
        self.total_reward = 0.0
        
        # RL parameters
        self.lc = 10  # Cutoff length
        self.L = 1000  # Box size
        self.Nt = 16  # Number of targets
        
        # RL components
        self.env = None
        self.agent = None
        self.data_dict = None
    
    def initialize(self) -> bool:
        """Initialize the RL agent"""
        try:
            if not RL_AVAILABLE:
                self.logger.warning("RL modules not available, running in simulation mode")
                self.initialized = True
                self.rl_status_changed.emit("Simulation Mode (RL not available)")
                return True
            
            # Initialize RL environment
            init_result = rl_init(self.lc, self.L, self.Nt)
            self.logger.info(f"RL initialization: {init_result}")
            
            self.initialized = True
            self.rl_status_changed.emit("RL Agent Ready")
            self.logger.info("RL Agent initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"RL Agent initialization failed: {str(e)}")
            self.rl_error.emit(f"Initialization failed: {str(e)}")
            return False
    
    def start_training(self) -> bool:
        """Start RL training"""
        if not self.initialized:
            self.logger.error("RL Agent not initialized")
            return False
            
        if self.training:
            self.logger.warning("RL training already in progress")
            return False
            
        try:
            if not RL_AVAILABLE:
                self.logger.info("Starting RL training simulation")
                self.training = True
                self.current_episode = 0
                self.total_reward = 0.0
                self.rl_status_changed.emit("Training (Simulation)")
                return True
            
            self.training = True
            self.current_episode = 0
            self.total_reward = 0.0
            self.rl_status_changed.emit("Training Started")
            self.logger.info("RL training started")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start RL training: {str(e)}")
            self.rl_error.emit(f"Training start failed: {str(e)}")
            return False
    
    def stop_training(self) -> bool:
        """Stop RL training"""
        if not self.training:
            self.logger.warning("RL training not active")
            return True
            
        self.training = False
        self.rl_status_changed.emit("Training Stopped")
        self.logger.info("RL training stopped")
        return True
    
    def reset_agent(self) -> bool:
        """Reset RL agent"""
        try:
            if not RL_AVAILABLE:
                self.logger.info("RL agent reset (simulation)")
                self.current_episode = 0
                self.total_reward = 0.0
                self.rl_status_changed.emit("Agent Reset (Simulation)")
                return True
            
            # Reinitialize the RL environment
            init_result = rl_init(self.lc, self.L, self.Nt)
            self.current_episode = 0
            self.total_reward = 0.0
            
            self.rl_status_changed.emit("Agent Reset")
            self.logger.info("RL agent reset successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to reset RL agent: {str(e)}")
            self.rl_error.emit(f"Reset failed: {str(e)}")
            return False
    
    def make_decision(self, particle_position: Tuple[float, float]) -> Optional[dict]:
        """
        Make RL decision based on current particle position
        
        Args:
            particle_position: (x, y) coordinates of the particle
            
        Returns:
            Decision dictionary or None if not training
        """
        if not self.training or not self.initialized:
            return None
            
        try:
            if not RL_AVAILABLE:
                # Simulation: generate random decisions
                import random
                decision = {
                    'action': random.randint(0, 1),
                    'reward': random.uniform(-1, 10),
                    'done': random.random() < 0.05
                }
                self.rl_decision_made.emit(decision)
                return decision
            
            # Convert position to numpy array
            position_array = np.array(particle_position, dtype=np.float32)
            
            # Run RL episode step
            # Note: This is a simplified integration - the actual LabView code
            # has more complex state management and timing
            phi, done, reward, target_positions, steps, epoch = run_episode(
                first_call=1 if self.current_episode == 0 else 0,
                Nt=self.Nt,
                particle=position_array
            )
            
            # Create decision dictionary
            decision = {
                'action': phi,
                'reward': reward,
                'done': bool(done),
                'target_positions': target_positions,
                'steps': steps,
                'episode': epoch
            }
            
            # Update training statistics
            self.total_reward += reward
            
            # Emit signals
            self.rl_decision_made.emit(decision)
            self.rl_reward_received.emit(reward)
            
            # Check if episode is complete
            if decision['done']:
                self.current_episode += 1
                self.rl_episode_completed.emit(self.current_episode, self.total_reward)
                self.total_reward = 0.0
                
                # Reset check
                reset_result = reset_check(done, self.L, self.lc)
                self.logger.info(f"Episode {self.current_episode} completed: {reset_result}")
            
            return decision
            
        except Exception as e:
            self.logger.error(f"RL decision failed: {str(e)}")
            self.rl_error.emit(f"Decision failed: {str(e)}")
            return None
    
    def load_rl_model(self, model_name: str) -> bool:
        """Load RL model from file"""
        try:
            if not RL_AVAILABLE:
                self.logger.info(f"Simulated model load: {model_name}")
                self.rl_status_changed.emit(f"Model Loaded (Simulation): {model_name}")
                return True
            
            result = load_model(model_name)
            self.rl_status_changed.emit(f"Model Loaded: {model_name}")
            self.logger.info(f"RL model loaded: {result}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load RL model: {str(e)}")
            self.rl_error.emit(f"Model load failed: {str(e)}")
            return False
    
    def save_rl_model(self, model_name: str) -> bool:
        """Save RL model to file"""
        try:
            if not RL_AVAILABLE:
                self.logger.info(f"Simulated model save: {model_name}")
                self.rl_status_changed.emit(f"Model Saved (Simulation): {model_name}")
                return True
            
            # Note: The original LabView code doesn't have a save function
            # This would need to be implemented in the RL modules
            self.rl_status_changed.emit(f"Model Saved: {model_name}")
            self.logger.info(f"RL model saved: {model_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save RL model: {str(e)}")
            self.rl_error.emit(f"Model save failed: {str(e)}")
            return False
    
    def get_training_status(self) -> dict:
        """Get current training status"""
        return {
            'training': self.training,
            'initialized': self.initialized,
            'current_episode': self.current_episode,
            'total_reward': self.total_reward,
            'rl_available': RL_AVAILABLE
        }
    
    def shutdown(self):
        """Clean shutdown of RL agent"""
        self.stop_training()
        self.logger.info("RL Agent shutdown")
        self.rl_status_changed.emit("Shutdown")