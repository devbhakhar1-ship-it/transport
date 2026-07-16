import { create } from 'zustand';
import { User } from '../types';
import { storage } from '@/src/utils/storage';
import api from '../services/api';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  login: (mobile: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  loadUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isLoading: true,

  login: async (mobile: string, password: string) => {
    try {
      const response = await api.post('/auth/login', { mobile, password });
      const { token, user } = response.data;
      
      await storage.secureSet('auth_token', token);
      await storage.setItem('user', user);
      
      set({ user, token, isLoading: false });
    } catch (error: any) {
      console.error('Login error:', error);
      throw new Error(error.response?.data?.detail || 'Login failed');
    }
  },

  logout: async () => {
    await storage.secureRemove('auth_token');
    await storage.removeItem('user');
    set({ user: null, token: null });
  },

  loadUser: async () => {
    try {
      const token = await storage.secureGet('auth_token', null);
      const user = await storage.getItem('user', null);
      
      if (token && user) {
        set({ user, token, isLoading: false });
      } else {
        set({ isLoading: false });
      }
    } catch (error) {
      console.error('Load user error:', error);
      set({ isLoading: false });
    }
  },
}));