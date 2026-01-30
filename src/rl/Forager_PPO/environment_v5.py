# v5: removed negative rewards (only reward when target found)


import numpy as np
from numpy.random import randn
import pickle
import os

def isBetween_c_Vec_numpy(a, b, c, r):
    """
    NumPy vectorized version to check if points in `c` lie close to the segment ab.

    Parameters
    ----------
    a : array-like, shape = (2,)
        Previous position.
    b : array-like, shape = (2,)
        Current position.
    c : array-like, shape = (Nt, 2)
        Positions of all targets.
    r : float
        Target radius.

    Returns
    -------
    mask : np.ndarray of bool, shape = (Nt,)
        True where the target lies within threshold distance and between a and b.
    """
    a = np.asarray(a).reshape(1, 2)
    b = np.asarray(b).reshape(1, 2)
    c = np.asarray(c).reshape(-1, 2)

    if np.allclose(a, b):
        return np.zeros(c.shape[0], dtype=bool)

    ba = b - a                 # shape (1, 2)
    ca = c - a                # shape (Nt, 2)

    dotproduct = np.sum(ca * ba, axis=1)        # (Nt,)
    squaredlengthba = np.sum(ba * ba)           # scalar

    # Cross product equivalent in 2D: ba_x * ca_y - ba_y * ca_x
    cross = ba[0, 0] * ca[:, 1] - ba[0, 1] * ca[:, 0]
    dist = np.abs(cross) / np.linalg.norm(ba)

    # Logical mask
    mask = (dist <= r) & (dotproduct >= 0) & (dotproduct <= squaredlengthba)
    return mask

## Active particle environement with two actions
class ForagerEnv():
    def __init__(self, L, Nt = 16, lc = 10, max_step = 2000):
        self.L = L     # Size of the box in pixels
        self.lc = lc   # Cutoff length in pixels
        self.max_step = max_step
        # self.scale = 1/self.L # 75 micron to 1 px
        # self.action = np.random.choice([0,1])

        self.Nt = Nt
        self.epoch = 0

        # self.reset_env()

    def reset_env(self, xy=np.array([500, 500])):
        '''
        Reset of the environment
        '''

        self.xy = xy
        self.xy_prev = self.xy.copy()
    
        self.counter = 0
        self.dist_encounter = 0
        self.dist_phase = 0
        self.d = 0
        self.current_phase = 0
        self.t_ep = 0
        self.done = False
        self.state = self.get_state()

        self.target_positions = self.generate_targets()

        return self.xy
    
    def generate_targets(self):
        '''
        Function for generating lattice target
        '''
        
        num_cells = np.sqrt(self.Nt)
        unit_cell_size = self.L/num_cells

        # Generate grid of cell indices
        cell_x, cell_y = np.meshgrid(np.arange(num_cells), np.arange(num_cells))

        # Flatten the grids and scale to unit cell size
        cell_x = cell_x.flatten() * unit_cell_size + unit_cell_size/2
        cell_y = cell_y.flatten() * unit_cell_size + unit_cell_size/2

        # Generate random offsets within each cell
        offset_x = np.random.uniform(0, unit_cell_size)*int(self.t_ep != 0)
        offset_y = np.random.uniform(0, unit_cell_size)*int(self.t_ep != 0)

        # Final point coordinates
        x = (cell_x + offset_x)%self.L
        y = (cell_y + offset_y)%self.L

        # Combine into a single array of coordinates
        points = np.column_stack((x, y))
        return points
    
    def step(self, action, xy):
        '''
        Take a step in the environment
        '''
        self.xy = xy.copy()
        self.d = np.linalg.norm(self.xy - self.xy_prev)/self.L
        if action == 0: # Continue in the same phase
            self.counter += 1
            self.dist_phase += self.d.copy()
        elif action == 1: # Change phase
            self.counter = 0
            self.dist_phase = 0
            # self.current_phase = 1 - self.current_phase

        # self.get_phase(action) # My fault, I called this function in the right place!
        self.xy_prev = self.xy.copy()

        reward = self.get_reward()
        done = self.check_terminal(self.xy)

        # Resetting target position if encountered
        if reward > 0:
            self.target_positions = self.generate_targets()

        return reward, done
    
    def get_phase(self, action):
        self.t_ep += 1
        if action == 1: # Continue in the same phase
            self.current_phase = 1 - self.current_phase
        else:
            self.current_phase = self.current_phase
        return self.current_phase
    
    def get_state(self):
        '''
        Construct state space
        '''
        self.state = [self.dist_encounter, self.dist_phase, 
                 self.counter, self.d, self.current_phase]
        return self.state
    
    def check_encounter(self):
        '''
        Function to check env target encounter
        '''
        crossed = isBetween_c_Vec_numpy(self.xy, self.xy_prev, self.target_positions, self.lc)
        inside_target = np.linalg.norm(self.xy-self.target_positions, axis = 1) <= self.lc
        
        if (crossed.any() or inside_target.any()) and self.current_phase == 0:
            self.dist_encounter = 0
            return 1000
        else:
            self.dist_encounter += self.d
            # return -2
            return 0
        
    def get_reward(self):
        '''
        Returns reward based on current phase and checking encounter
        '''
        ## unnecessary function I believe, could be fully replaced by check_encounter
        reward = self.check_encounter()
        # if phase != 0: # Ilona's idea
        #     # reward = -2
        #     reward = 0

        return reward
    
    def check_terminal(self, xy):
        '''
        Check whether the agent has reached terminal state or not
        '''
        threshold = 0.02
        # (any(xy>=self.L*(1-threshold)) or any(xy<=self.L*threshold)) or
        if (any(xy>=self.L*(1-threshold)) or any(xy<=self.L*threshold)) or(self.t_ep == self.max_step) == True:
            self.done = True
            self.epoch += 1
        return self.done


## Data storing dictionary
class DataStore(object):
    def __init__(self, write_flag = True, chkpt_dir = 'rl_tmp/data/'):
        self.trajectories = dict()
        self.target = dict()
        self.action_data = dict()
        self.reward_value = dict()
        self.epi_lengths = dict()
        self.states = dict()
        self.time_values = dict()
        self.learn_iterations = dict()
        # self.matrix = dict()

        self.epi_key = str()
        self.agent_params = dict()

        self.chkpt_check(write_flag, chkpt_dir)

    def chkpt_check(self, write_flag, chkpt_dir):
        if not os.path.exists(chkpt_dir) and write_flag:
            os.makedirs(chkpt_dir)
        self.chkpoint_dir = chkpt_dir

    def save_params(self, L, lc):
        self.agent_params['Box'] = L
        self.agent_params['Cutoff'] = lc
    
    def append_dict(self, episode):
        # for i in range(self.n):
        self.epi_key = str('epi_') + str(episode)
        self.trajectories[self.epi_key] = []
        self.target[self.epi_key] = []
        self.action_data[self.epi_key] = []
        self.reward_value[self.epi_key] = []
        self.epi_lengths[self.epi_key] = []
        self.states[self.epi_key] = []
        self.time_values[self.epi_key] = []
        self.learn_iterations[self.epi_key] = []
    
    def save_trajectory(self, position):
        self.trajectories[self.epi_key].append(position)
    
    def save_target(self, targets):
        self.target[self.epi_key].append(targets)
    
    def save_action(self, action, phase):
        self.action_data[self.epi_key].append(np.array([action, phase]))
    
    def save_reward(self, r):
        self.reward_value[self.epi_key].append(r)
    
    def save_state(self, state):
        self.states[self.epi_key].append(state)
    
    def save_length(self, L):
        self.epi_lengths[self.epi_key].append(L)

    def learn_iteration(self, iters):
        self.learn_iterations[self.epi_key].append(iters)

    def save_time(self, dt):
        self.time_values[self.epi_key].append(dt)

    def save_dict(self, name):
        data = self.__dict__
        chkpoint_file = os.path.join(self.chkpoint_dir , str(name) + '_rl_opts.pkl')
        with open(chkpoint_file, 'wb') as f:
            pickle.dump(data, f)
    
    def open_dict(self, name):
        # Load Data
        datafile = str(name) + '_rl_opts.pkl'
        data_path = os.path.join(self.chkpoint_dir, datafile)
        with open(data_path, 'rb') as file:
            load_data = pickle.load(file)
        return load_data