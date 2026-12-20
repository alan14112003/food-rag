import axiosInstance from '@/lib/axios';
import { Recipe, SearchRecipesResponse, AiGuideResponse } from '@/types';

export const recipeService = {
  /**
   * Search recipes by ingredients or natural language query
   */
  searchRecipes: async (query: string, topK: number = 10): Promise<SearchRecipesResponse> => {
    const response = await axiosInstance.get<SearchRecipesResponse>('/recipes/search', {
      params: { query, top_k: topK },
    });
    return response.data;
  },

  /**
   * Get random recipes
   */
  getRandomRecipes: async (limit: number = 10): Promise<Recipe[]> => {
    const response = await axiosInstance.get<Recipe[]>('/recipes/random', {
      params: { limit },
    });
    return response.data;
  },

  /**
   * Get recipe details by ID
   */
  getRecipeDetails: async (recipeId: string): Promise<Recipe> => {
    const response = await axiosInstance.get<Recipe>(`/recipes/${recipeId}`);
    return response.data;
  },

  /**
   * Generate or fetch an AI-powered detailed cooking guide
   */
  getAiGuide: async (recipeId: string, language: string = 'vi', forceRefresh: boolean = false): Promise<AiGuideResponse> => {
    const response = await axiosInstance.post<AiGuideResponse>(`/recipes/${recipeId}/ai-guide`, {
      language,
      force_refresh: forceRefresh,
    });
    return response.data;
  },
};

export default recipeService;
