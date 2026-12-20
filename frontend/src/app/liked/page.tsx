'use client';

import { useQuery } from '@tanstack/react-query';
import { Heart } from 'lucide-react';
import { RecipeGrid } from '@/features/home/RecipeGrid';
import { RequireAuthMessage } from '@/components/common/RequireAuthMessage';
import { userService } from '@/services';
import { useAppSelector } from '@/store/hooks';

export default function LikedRecipesPage() {
  const { isAuthenticated, isLoading: authLoading } = useAppSelector((state) => state.auth);

  const { data: likedRecipes, isLoading } = useQuery({
    queryKey: ['user', 'likes'],
    queryFn: userService.getUserLikes,
    enabled: isAuthenticated,
  });

  // Redirect to login if not authenticated
  if (!authLoading && !isAuthenticated) {
    return (
      <RequireAuthMessage
        message="You need to sign in to view your favorite recipes"
      />
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <section className="text-center mb-8">
        <h1 className="text-3xl md:text-4xl font-bold mb-4 flex items-center justify-center gap-3">
          <Heart className="h-8 w-8 text-red-500 fill-red-500" />
          <span className="bg-gradient-to-r from-orange-500 to-red-500 bg-clip-text text-transparent">
            Favorite Recipes
          </span>
        </h1>
        <p className="text-muted-foreground">
          Your saved recipes collection
        </p>
      </section>

      {/* Liked Recipes Grid */}
      <RecipeGrid
        recipes={likedRecipes || []}
        isLoading={isLoading || authLoading}
        emptyMessage="You don't have any favorite recipes yet. Explore and add some!"
      />
    </div>
  );
}
