import axiosInstance from '@/lib/axios';
import { AuthResponse } from '@/types';

export const authService = {
  /**
   * Login with Google ID Token
   */
  googleLogin: async (token: string): Promise<AuthResponse> => {
    const response = await axiosInstance.post<AuthResponse>('/auth/google', {
      token,
    });
    return response.data;
  },

  /**
   * Logout - clear local storage
   */
  logout: () => {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
    }
  },

  /**
   * Get stored access token
   */
  getToken: (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('access_token');
    }
    return null;
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated: (): boolean => {
    return !!authService.getToken();
  },
};

export default authService;
