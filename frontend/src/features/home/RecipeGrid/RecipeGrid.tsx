'use client';

import { Recipe } from '@/types';
import { RecipeCard } from './components/RecipeCard';
import { Skeleton } from '@/components/ui/skeleton';

interface RecipeGridProps {
  recipes: Recipe[];
  isLoading?: boolean;
  emptyMessage?: string;
}

function RecipeGridSkeleton() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      {Array.from({ length: 8 }).map((_, i) => (
        <div key={i} className="space-y-3">
          <Skeleton className="aspect-[4/3] rounded-lg" />
          <Skeleton className="h-6 w-3/4" />
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-2/3" />
        </div>
      ))}
    </div>
  );
}

export function RecipeGrid({ recipes, isLoading, emptyMessage = 'No recipes available' }: RecipeGridProps) {
  if (isLoading) {
    return <RecipeGridSkeleton />;
  }

  if (!recipes || recipes.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center">
        <div className="text-6xl mb-4">🍽️</div>
        <p className="text-xl text-muted-foreground">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      {recipes.map((recipe) => (
        <RecipeCard key={recipe.id} recipe={recipe} />
      ))}
    </div>
  );
}

export default RecipeGrid;
