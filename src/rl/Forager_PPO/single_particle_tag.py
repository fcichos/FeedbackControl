'''
This program takes multi particle coordinates as input
and tags the particle to indices
'''
import numpy as np

class Particles():
    def __init__(self):
        self.history_length = 20
#        self.step = 0
        self.n = 1
        self.thresh_dist = 50
        
        # counter variable
        self.reset()
    
    def reset(self):
        '''
        Function for resetting the end of each episode
        '''
        self.particles = np.zeros((self.n, self.history_length, 2))
        self.traj_len = 0

    def calculate_dist_flag(self, curr_pos, prev_pos):
        '''
        Function for calculating the position between current and previous positions
        '''
        dist = np.linalg.norm(np.array(curr_pos) - np.array(prev_pos))
        if dist>self.thresh_dist:
            dist_flag = True
        else:
            dist_flag = False
        return dist_flag

    def tag_particles(self, X, Y, first_call):
        '''
        Function for tagging the particles
        '''
        # For first_Call = True
        if first_call == 1:
            self.reset()
        
        if self.traj_len < self.history_length:
            for i in range(self.n):
                x = X[i]
                y = Y[i]
                self.particles[i, self.traj_len] = x,y
            self.traj_len += 1
        else:
            for i in range(self.n):
                prev_pos = self.particles[i, -1]
                for (x,y) in (zip(X,Y)):
                    curr_pos = np.array([x,y])
                    dist_flag = self.calculate_dist_flag(curr_pos, prev_pos)
                    if not dist_flag:
                        self.particles[i,:-1] =  self.particles[i, 1:]
                        self.particles[i,-1] = x,y

# Labview Functions
def tag_init():
    '''
    Init function for initializing the Partcles object
    '''
    global parts
    parts  = Particles()
    return('Tag Initiated')

def tag_run(X,Y, first_call):
    '''
    Function for tagging the particle
    :X: List of X coordinates
    :Y: List of Y coordinates
    :first_call: First call flag, 0= False, 1=True
    '''
    global parts
    parts.tag_particles(X,Y, first_call)
    p0 = parts.particles[parts.n-1, parts.traj_len-1]
    return p0[0], p0[1]