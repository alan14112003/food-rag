// Types for Recipe data
export interface Recipe {
  id: string;
  title: string;
  ingredients: string;
  instructions: string;
  image_name?: string;
  similarity_score?: number;
  matched_ingredients?: string[];
  missing_ingredients?: string[];
}

export interface SearchRecipesResponse {
  recipes: Recipe[];
  llm_response: string;
}

export interface AiGuideResponse {
  recipe_id: string;
  title: string;
  guide: string;
  language: string;
  cached: boolean;
}
