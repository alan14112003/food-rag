import axiosInstance from '@/lib/axios';
import { Recipe } from '@/types';

export const userService = {
  /**
   * Get list of recipes liked by the current user
   */
  getUserLikes: async (): Promise<Recipe[]> => {
    const response = await axiosInstance.get<Recipe[]>('/users/likes');
    return response.data;
  },

  /**
   * Toggle like/unlike a recipe
   */
  toggleLike: async (recipeId: string): Promise<{ liked: boolean; recipe_id: string }> => {
    const response = await axiosInstance.post<{ liked: boolean; recipe_id: string }>(
      `/users/likes/${recipeId}`
    );
    return response.data;
  },
};

export default userService;
