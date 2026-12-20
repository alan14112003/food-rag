'use client';

import { useQuery } from '@tanstack/react-query';
import { RecipeGrid } from '@/features/home/RecipeGrid';
import { recipeService } from '@/services';

export default function HomePage() {
  const { data: recipes, isLoading } = useQuery({
    queryKey: ['recipes', 'random'],
    queryFn: () => recipeService.getRandomRecipes(12),
  });

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Hero Section */}
      <section className="text-center mb-12">
        <h1 className="text-4xl md:text-5xl font-bold mb-4">
          <span className="bg-gradient-to-r from-orange-500 to-red-500 bg-clip-text text-transparent">
            Discover Delicious Recipes
          </span>
        </h1>
        <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
          Search for recipes based on the ingredients you have. 
          Our AI will suggest the best dishes for you.
        </p>
      </section>

      {/* Discover Recipes */}
      <section>
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold flex items-center gap-2">
            ✨ Discover Recipes
          </h2>
        </div>
        <RecipeGrid 
          recipes={recipes || []} 
          isLoading={isLoading}
          emptyMessage="No recipes yet. Try searching for recipes by ingredients!"
        />
      </section>
    </div>
  );
}
