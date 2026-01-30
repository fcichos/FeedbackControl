import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions.categorical import Categorical
import torch.nn.functional as F

torch.backends.cudnn.deterministic = True 

import os
import numpy as np

# The proximal policy optimization algorithm holds both actor and critic states
class PPOMemory:
    def __init__(self, batch_size):
        self.actor_states = []
        self.critic_states = []
        self.probs = []
        self.vals = []
        self.actions = []
        self.rewards = []
        self.dones = []

        self.batch_size = batch_size
    
    def generate_batches(self):
        n_states = len(self.actor_states)
        batch_start = np.arange(0, n_states, self.batch_size)
        indices = np.arange(n_states, dtype = np.int64)
        np.random.shuffle(indices)
        batches = [indices[i:i+self.batch_size] for i in batch_start]

        return np.array(self.actor_states), np.array(self.critic_states), np.array(self.actions), np.array(self.probs),\
                np.array(self.vals), np.array(self.rewards), np.array(self.dones), batches
    
    def store_memory(self, actor_state, critic_state, action, probs, vals, reward, done):
        self.actor_states.append(actor_state)
        self.critic_states.append(critic_state)
        self.actions.append(action)
        self.probs.append(probs)
        self.vals.append(vals)
        self.rewards.append(reward)
        self.dones.append(done)

    def clear_memory(self):
        self.actor_states = []
        self.critic_states = []
        self.probs = []
        self.actions = []
        self.vals = []
        self.rewards = []
        self.dones = []

class ActorNetwork(nn.Module):
    def __init__(self, n_actions, actor_state_size, alpha, fc1_dims=128, fc2_dims=128, seed=675,
                 chkpt_dir = 'rl_tmp/ppo/actor'):
        super(ActorNetwork, self).__init__()

        torch.manual_seed(seed)
        # torch.cuda.manual_seed_all(seed)
        
        self.actor = nn.Sequential(
                    nn.Linear(actor_state_size, fc1_dims),
                    nn.ReLU(),
                    nn.Linear(fc1_dims, fc2_dims),
                    nn.ReLU(),
                    nn.Linear(fc2_dims, n_actions),
                    nn.Softmax(dim = -1)
                    )

        self.optimizer = optim.Adam(self.parameters(), lr = alpha)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.to(self.device)

        if not os.path.exists(chkpt_dir):
            os.makedirs(chkpt_dir)
        self.chkpoint_dir = chkpt_dir
    
    def forward(self, actor_state):
        x = self.actor(actor_state)
        x = Categorical(x)
        return x
        
    def save_checkpoint(self, name):
        chkpoint_file = os.path.join(self.chkpoint_dir , name + '_ppo')
        torch.save(self.state_dict(), chkpoint_file)

    def load_checkpoint(self, name):
        chkpoint_file = os.path.join(self.chkpoint_dir , name + '_ppo')
        self.load_state_dict(torch.load(chkpoint_file))

class CriticNetwork(nn.Module):
    def __init__(self, critic_state_size, alpha, fc1_dims=128, fc2_dims=128, seed=675,
                 chkpt_dir = 'rl_tmp/ppo/critic'):
        super(CriticNetwork, self).__init__()
        torch.manual_seed(seed)
        # torch.cuda.manual_seed_all(seed)

        self.critic = nn.Sequential(
                    nn.Linear(critic_state_size, fc1_dims),
                    nn.ReLU(),
                    nn.Linear(fc1_dims, fc2_dims),
                    nn.ReLU(),
                    nn.Linear(fc2_dims, 1)
                    )

        self.optimizer = optim.Adam(self.parameters(), lr = alpha)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.to(self.device)

        if not os.path.exists(chkpt_dir):
            os.makedirs(chkpt_dir)
        self.chkpoint_dir = chkpt_dir
    
    def forward(self, critic_state):
        x = self.critic(critic_state)
        return x
    
    def save_checkpoint(self, name):
        chkpoint_file = os.path.join(self.chkpoint_dir , name + '_ppo')
        torch.save(self.state_dict(), chkpoint_file)

    def load_checkpoint(self, name):
        chkpoint_file = os.path.join(self.chkpoint_dir , name + '_ppo')
        self.load_state_dict(torch.load(chkpoint_file))

## RL agent
class Agent:
    def __init__(self, n_actions, actor_state_size, critic_state_size, gamma = 0.99, alpha = 0.0003, gae_lambda = 0.95,
                policy_clip = 0.2, batch_size = 64, N =2048, n_epochs = 10, seed = 675):
        self.gamma = gamma
        self.policy_clip = policy_clip
        self.gae_lambda = gae_lambda
        self.n_epochs = n_epochs

        self.actor = ActorNetwork(n_actions, actor_state_size, alpha, seed=seed)
        self.critic = CriticNetwork(critic_state_size, alpha, seed=seed)
        self.memory = PPOMemory(batch_size)

    def remember(self, actor_state, critic_state, action, probs, vals, reward, done):
        self.memory.store_memory(actor_state, critic_state, action, probs, vals, reward, done)

    def choose_action(self, actor_state, critic_state):
        actor_state = torch.tensor([actor_state], dtype = torch.float).to(self.actor.device)
        critic_state = torch.tensor([critic_state], dtype = torch.float).to(self.critic.device)

        dist = self.actor(actor_state)
        value = self.critic(critic_state)
        action = dist.sample()

        probs = torch.squeeze(dist.log_prob(action)).item()
        action = torch.squeeze(action).item()
        value = torch.squeeze(value).item()

        return action, probs, value
    
    def learn(self):
        for _ in range(self.n_epochs):
            actor_state_arr, critic_state_arr, action_arr,  old_probs_arr, \
                vals_arr, reward_arr, done_arr, batches = self.memory.generate_batches()
            
            values = vals_arr
            advantage = np.zeros(len(reward_arr), dtype = np.float32)

            for t in range(len(reward_arr)-1):
                discount = 1
                a_t = 0
                for k in range(t, len(reward_arr)-1):
                    a_t += discount*(reward_arr[k] + self.gamma*values[k+1]*(1-int(done_arr[k])) - values[k])
                    discount *= self.gamma*self.gae_lambda
                advantage[t] = a_t
            advantage = torch.tensor(advantage).to(self.actor.device)

            values = torch.tensor(values, dtype = torch.float).to(self.actor.device)
            
            for batch in batches:
                actor_states = torch.tensor(actor_state_arr[batch], dtype = torch.float).to(self.actor.device)
                critic_states = torch.tensor(critic_state_arr[batch], dtype = torch.float).to(self.actor.device)
                old_probs = torch.tensor(old_probs_arr[batch], dtype = torch.float).to(self.actor.device)
                actions = torch.tensor(action_arr[batch], dtype = torch.float).to(self.actor.device)

                dist = self.actor(actor_states)
                critic_value = self.critic(critic_states)
                critic_value = torch.squeeze(critic_value)

                new_probs = dist.log_prob(actions)
                prob_ratio = new_probs.exp() / old_probs.exp()   ##Exponentiate the rator to get probability

                weighted_probs = advantage[batch]*prob_ratio
                weighted_clipped_probs = torch.clamp(prob_ratio, 1-self.policy_clip, 1+self.policy_clip)*advantage[batch]

                actor_loss = - torch.min(weighted_probs, weighted_clipped_probs).mean()
                returns = advantage[batch] + values[batch]
                critic_loss = F.mse_loss(returns, critic_value)

                total_loss  = actor_loss + 0.5*critic_loss

                self.actor.optimizer.zero_grad()
                self.critic.optimizer.zero_grad()
                total_loss.backward()
                self.actor.optimizer.step()
                self.critic.optimizer.step()
        
        self.memory.clear_memory()

    def save_models(self, name):
        actor_name = 'actor_' + str(name)
        critic_name = 'critic_' + str(name)
        self.actor.save_checkpoint(actor_name)
        self.critic.save_checkpoint(critic_name)

    def load_models(self, name):
        actor_name = 'actor_' + str(name)
        critic_name = 'critic_' + str(name)
        self.actor.load_checkpoint(actor_name)
        self.critic.load_checkpoint(critic_name)