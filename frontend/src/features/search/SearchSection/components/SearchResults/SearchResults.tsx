'use client';

import { Recipe } from '@/types';
import { RecipeCard } from '@/features/home/RecipeGrid/components/RecipeCard';
import { Skeleton } from '@/components/ui/skeleton';
import { Card, CardContent } from '@/components/ui/card';

interface SearchResultsProps {
  recipes: Recipe[];
  llmResponse?: string;
  isLoading?: boolean;
  hasSearched?: boolean;
}

function SearchResultsSkeleton() {
  return (
    <div className="space-y-6">
      <Skeleton className="h-24 w-full rounded-lg" />
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="space-y-3">
            <Skeleton className="aspect-[4/3] rounded-lg" />
            <Skeleton className="h-6 w-3/4" />
            <Skeleton className="h-4 w-full" />
          </div>
        ))}
      </div>
    </div>
  );
}

export function SearchResults({ recipes, llmResponse, isLoading, hasSearched }: SearchResultsProps) {
  if (isLoading) {
    return <SearchResultsSkeleton />;
  }

  if (!hasSearched) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center">
        <div className="text-8xl mb-6">🔍</div>
        <h3 className="text-2xl font-semibold mb-2">Search for Recipes</h3>
        <p className="text-muted-foreground max-w-md">
          Enter the ingredients you have, and our AI will suggest the best dishes for you
        </p>
      </div>
    );
  }

  if (!recipes || recipes.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center">
        <div className="text-8xl mb-6">😕</div>
        <h3 className="text-2xl font-semibold mb-2">No Recipes Found</h3>
        <p className="text-muted-foreground">
          Try with different ingredients
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* AI Response */}
      {llmResponse && (
        <Card className="bg-gradient-to-r from-orange-50 to-red-50 dark:from-orange-950/20 dark:to-red-950/20 border-orange-200 dark:border-orange-800">
          <CardContent className="p-6">
            <div className="flex items-start gap-3">
              <span className="text-2xl">🤖</span>
              <div>
                <h4 className="font-semibold mb-2">AI Suggestion</h4>
                <p className="text-sm leading-relaxed whitespace-pre-wrap">{llmResponse}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Results Grid */}
      <div>
        <h3 className="text-xl font-semibold mb-4">
          Found {recipes.length} recipes
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {recipes.map((recipe) => (
            <RecipeCard key={recipe.id} recipe={recipe} />
          ))}
        </div>
      </div>
    </div>
  );
}

export default SearchResults;
