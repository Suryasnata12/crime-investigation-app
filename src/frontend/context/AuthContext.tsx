import React, { createContext, useState, useContext, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

// Set default axios base URL to point to backend
axios.defaults.baseURL = 'http://localhost:5000';

interface User {
  id: number;
  username: string;
  full_name: string;
  role: string;
  department: string;
  email?: string;
  badge_number?: string;
  last_login?: string;
}

interface AuthContextType {
  isAuthenticated: boolean;
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  checkAuth: () => Promise<boolean>;
  hasPermission: (permission: string) => boolean;
  register: (username: string, password: string, email: string, fullName: string) => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);
  const [user, setUser] = useState<User | null>(null);
  const navigate = useNavigate();

  // Check if user is already authenticated
  useEffect(() => {
    const access = localStorage.getItem('access_token');
    if (access) {
      checkAuth();
    }
  }, []);

  // Configure axios with auth token
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [isAuthenticated]);

  const login = async (username: string, password: string) => {
    try {
      // Use the backend API for authentication (no local demo fallbacks)
      const response = await axios.post('/api/auth/login', { username, password });
      const { access_token, refresh_token, user } = response.data;

      localStorage.setItem('access_token', access_token);
      if (refresh_token) localStorage.setItem('refresh_token', refresh_token);
      localStorage.setItem('current_user', username);
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

      setUser(user);
      setIsAuthenticated(true);
      navigate('/');
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  };

  const register = async (username: string, password: string, email: string, fullName: string) => {
    try {
      // Call backend public registration endpoint
      const [first_name, ...rest] = fullName.split(' ');
      const last_name = rest.join(' ');
      await axios.post('/api/auth/register_public', {
        username,
        password,
        email,
        first_name,
        last_name
      });

      console.log('User registered successfully (backend)');
    } catch (error) {
      console.error('Registration failed:', error);
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('current_user');
    delete axios.defaults.headers.common['Authorization'];
    setUser(null);
    setIsAuthenticated(false);
    navigate('/login');
  };

  const checkAuth = async (): Promise<boolean> => {
    const access = localStorage.getItem('access_token');
    const refresh = localStorage.getItem('refresh_token');
    if (!access && !refresh) {
      setIsAuthenticated(false);
      setUser(null);
      return false;
    }
    // Try verify access token by fetching profile
    try {
      const response = await axios.get('/api/auth/profile');
      setUser(response.data);
      setIsAuthenticated(true);
      return true;
    } catch (error) {
      // If access token invalid/expired, try refresh token
      if (refresh) {
        try {
          const r = await axios.post('/api/auth/refresh', { refresh_token: refresh });
          const { access_token: newAccess, refresh_token: newRefresh } = r.data;
          if (newAccess) {
            localStorage.setItem('access_token', newAccess);
            if (newRefresh) localStorage.setItem('refresh_token', newRefresh);
            axios.defaults.headers.common['Authorization'] = `Bearer ${newAccess}`;
            const profile = await axios.get('/api/auth/profile');
            setUser(profile.data);
            setIsAuthenticated(true);
            return true;
          }
        } catch (refreshErr) {
          console.error('Token refresh failed:', refreshErr);
        }
      }

      console.error('Auth verification failed:', error);
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('current_user');
      setUser(null);
      setIsAuthenticated(false);
      return false;
    }
  };

  // Basic permission check based on role
  const hasPermission = (permission: string): boolean => {
    // If no user, no permissions
    if (!user) return false;

    // Admin has all permissions
    if (user.role === 'Administrator') return true;

    // Role-based permissions (simplified version)
    // Role hierarchy:
    // - Administrator: Full access to all features and user management
    // - Investigator: Can manage cases, evidence, suspects and create analyses
    // - Analyst: Can view cases and create/edit analyses
    // - Viewer: Read-only access to cases, evidence, suspects and analyses
    const rolePermissions: Record<string, string[]> = {
      'Investigator': [
        'case:view', 'case:create', 'case:update',
        'evidence:view', 'evidence:create', 'evidence:update',
        'suspect:view', 'suspect:create', 'suspect:update',
        'analysis:view', 'analysis:create'
      ],
      'Analyst': [
        'case:view',
        'evidence:view',
        'suspect:view',
        'analysis:view', 'analysis:create', 'analysis:update', 'analysis:run'
      ],
      'Viewer': [
        'case:view',
        'evidence:view',
        'suspect:view',
        'analysis:view'
      ]
    };

    const userPermissions = rolePermissions[user.role] || [];
    return userPermissions.includes(permission);
  };

  return (
    <AuthContext.Provider value={{ isAuthenticated, user, login, logout, checkAuth, hasPermission, register }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
