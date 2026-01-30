from environment_v5 import ForagerEnv, DataStore
from Agent import Agent
import numpy as np
import os
import csv
import pickle
import time


def init(lc, L, Nt):
    global env, agent, data_dict
    global N

    N = 50
    batch_size = int(N/2)
    env = ForagerEnv(L, Nt = Nt, lc = lc)  

    agent  = Agent(n_actions = 2, actor_state_size = 5, critic_state_size = 5, alpha = 1e-5, 
                   batch_size=batch_size, n_epochs = 5, gamma=0.99, seed=73)
    data_dict = DataStore()

    return ('Module Initialized')

def run_episode(first_call, Nt, particle):
    global env, agent, data_dict
    global actor_state, critic_state
    global learn_iters, counter, N, time_prev
    global action, prob, val, reward, done

    t_i = time.time()

    # for first_call True
    if first_call == 1:
        # Target number manual reset and reset env
        env.Nt = Nt

        # First observation
        position = np.array(particle)
        env.reset_env(xy=position)

        action = 0  # can be removed
        reward = 0
        learn_iters = 0
        counter = 0
        time_prev = t_i

        # Get state
        state = env.get_state()
        actor_state = [state[0], state[1], state[2], state[3], state[4]]
        critic_state = [state[0], state[1], state[2], state[3], state[4]]

        data_dict.append_dict(env.epoch)

    if not env.done:
        if env.t_ep != 0:
            position = np.array(particle)
            env.xy = position.copy()
            reward, done = env.step(action, env.xy)
            
            state = env.get_state()
            actor_state_ = [state[0], state[1], state[2], state[3], state[4]]
            critic_state_ = [state[0], state[1], state[2], state[3], state[4]]
            
            # Agent's memory
            agent.remember(actor_state, critic_state, action, prob, val, reward, done)
            counter += 1

            # Agent's learning
            if counter % N == 0:
                agent.learn()
                learn_iters += 1
                counter = 0
            
            actor_state = actor_state_
            critic_state = critic_state_

        # Take action and get reward
        action, prob, val = agent.choose_action(actor_state, critic_state)

        # Saving stuff
        data_dict.save_trajectory(env.xy.copy())
        data_dict.save_target(env.target_positions.copy())
        data_dict.save_action(action, env.current_phase)
        data_dict.save_reward(reward)
        data_dict.save_state(actor_state)

    
    target_positions = env.target_positions.copy()
    phi = env.get_phase(action)
    done = env.done

    epoch = env.epoch
    steps = env.t_ep

    dt = (t_i - time_prev)*1000
    data_dict.save_time(dt)
    time_prev = t_i

    return int(phi), int(done), int(reward), target_positions, steps, epoch


def reset_check(done, L, lc):
    global agent, env, data_dict
    global particle_pos, target_pos, phases, rewards
    global learn_iters

    if bool(done):

        # learn at the end of each episode
        agent.learn()
        learn_iters += 1

        # save data_dict
        data_dict.learn_iteration(learn_iters)
        data_dict.save_params(L, lc)
        data_dict.save_length(env.t_ep)
        data_dict.save_dict(env.epoch)

        # save actor and critic networks
        agent.save_models(str(env.epoch))
        env.reset_env()
        return ('Reset')
    else:
        return ('RL Running')
    

def load_model(name):
    '''
    Function that loads the model
    :name: str, model name as 'episode_step'
    '''
    agent.load_models(name)
    return 'Actor and Critic models loaded'