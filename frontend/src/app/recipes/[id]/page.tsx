'use client';

import { use } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import Image from 'next/image';
import { ArrowLeft, Heart } from 'lucide-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { Separator } from '@/components/ui/separator';
import { recipeService, userService } from '@/services';
import { parseIngredients, parseInstructions, capitalizeTitle } from '@/utils';
import { useAppSelector } from '@/store/hooks';
import { AiGuideSection } from './components/AiGuideSection';

interface RecipeDetailPageProps {
  params: Promise<{ id: string }>;
}

function RecipeDetailSkeleton() {
  return (
    <div className="container mx-auto px-4 py-8 max-w-4xl">
      <Skeleton className="h-10 w-32 mb-6" />
      <Skeleton className="aspect-video rounded-xl mb-6" />
      <Skeleton className="h-10 w-3/4 mb-4" />
      <div className="space-y-4">
        <Skeleton className="h-48 w-full" />
        <Skeleton className="h-32 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    </div>
  );
}

export default function RecipeDetailPage({ params }: RecipeDetailPageProps) {
  const { id } = use(params);
  const router = useRouter();
  const queryClient = useQueryClient();
  const { isAuthenticated } = useAppSelector((state) => state.auth);

  const { data: recipe, isLoading, error } = useQuery({
    queryKey: ['recipe', id],
    queryFn: () => recipeService.getRecipeDetails(id),
  });

  const { data: likedRecipes } = useQuery({
    queryKey: ['user', 'likes'],
    queryFn: userService.getUserLikes,
    enabled: isAuthenticated,
  });

  const isLiked = likedRecipes?.some((r) => r.id === id) ?? false;

  const toggleLikeMutation = useMutation({
    mutationFn: () => userService.toggleLike(id),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['user', 'likes'] });
      toast.success(data.liked ? 'Added to favorites!' : 'Removed from favorites');
    },
    onError: () => {
      toast.error('Error. Please try again.');
    },
  });

  const handleToggleLike = () => {
    if (!isAuthenticated) {
      toast.error('Please sign in to save favorite recipes');
      router.push('/login');
      return;
    }
    toggleLikeMutation.mutate();
  };

  if (isLoading) {
    return <RecipeDetailSkeleton />;
  }

  if (error || !recipe) {
    return (
      <div className="container mx-auto px-4 py-16 text-center">
        <div className="text-8xl mb-6">😕</div>
        <h2 className="text-2xl font-bold mb-4" title="Recipe Not Found">Recipe Not Found</h2>
        <Button onClick={() => router.back()} title="Go Back">
          <ArrowLeft className="mr-2 h-4 w-4" />
          Go Back
        </Button>
      </div>
    );
  }

  const ingredients = parseIngredients(recipe.ingredients);
  const instructions = parseInstructions(recipe.instructions);
  
  // Image URL from backend API with fallback
  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  const imageUrl = recipe.image_name 
    ? `${API_URL}/images/${recipe.image_name}.jpg`
    : '/placeholder-food.svg';

  return (
    <div className="container mx-auto px-4 py-8 max-w-4xl w-full">
      {/* Back Button */}
      <Button 
        variant="ghost" 
        onClick={() => router.back()} 
        className="mb-6"
        title="Return to previous page"
      >
        <ArrowLeft className="mr-2 h-4 w-4" />
        Go Back
      </Button>

      {/* Recipe Image */}
      <div className="relative aspect-video rounded-xl overflow-hidden mb-6 w-full max-w-full shadow-md">
        <Image
          src={imageUrl}
          alt={recipe.title}
          fill
          className="object-cover"
          priority
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent" />
      </div>

      {/* Title and Like Button */}
      <div className="flex items-start justify-between gap-4 mb-4 w-full max-w-full">
        <h1 
          className="text-2xl sm:text-3xl md:text-4xl font-bold break-words max-w-full flex-1"
          title={capitalizeTitle(recipe.title)}
        >
          {capitalizeTitle(recipe.title)}
        </h1>
        <Button
          variant={isLiked ? 'default' : 'outline'}
          size="lg"
          onClick={handleToggleLike}
          disabled={toggleLikeMutation.isPending}
          className={isLiked ? 'bg-red-500 hover:bg-red-600 shrink-0' : 'shrink-0'}
          title={isLiked ? 'Remove from favorites' : 'Add to favorites'}
        >
          <Heart className={`h-5 w-5 ${isLiked ? 'fill-current' : ''}`} />
        </Button>
      </div>

      {/* Matched Ingredients Badge */}
      {recipe.matched_ingredients && recipe.matched_ingredients.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-6 w-full max-w-full">
          {recipe.matched_ingredients.map((ing, idx) => (
            <Badge key={idx} variant="secondary" className="bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-300">
              ✓ {ing}
            </Badge>
          ))}
        </div>
      )}

      {/* Featured AI Cooking Guide Section */}
      <div className="my-8 w-full max-w-full">
        <AiGuideSection recipeId={recipe.id} recipeTitle={recipe.title} />
      </div>

      <Separator className="my-8" />

      {/* Original Ingredients */}
      <Card className="mb-6 w-full max-w-full">
        <CardContent className="p-6 w-full max-w-full">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2" title="Ingredients">
            🥗 Ingredients
          </h2>
          {ingredients.length > 0 ? (
            <ul className="grid grid-cols-1 md:grid-cols-2 gap-2 w-full max-w-full">
              {ingredients.map((ingredient, idx) => (
                <li key={idx} className="flex items-center gap-2 w-full max-w-full break-words">
                  <span className="w-2 h-2 rounded-full bg-orange-500 shrink-0" />
                  <span className="text-sm">{ingredient}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-muted-foreground text-sm w-full break-words">{recipe.ingredients}</p>
          )}
        </CardContent>
      </Card>

      {/* Original Instructions */}
      <Card className="w-full max-w-full">
        <CardContent className="p-6 w-full max-w-full">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2" title="Original Cooking Instructions">
            👨‍🍳 Cooking Instructions
          </h2>
          {instructions.length > 0 ? (
            <ol className="space-y-4 w-full max-w-full">
              {instructions.map((step, idx) => (
                <li key={idx} className="flex gap-4 w-full max-w-full">
                  <span className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-r from-orange-500 to-red-500 text-white flex items-center justify-center font-semibold text-sm">
                    {idx + 1}
                  </span>
                  <p className="pt-1 text-sm leading-relaxed w-full break-words">{step}</p>
                </li>
              ))}
            </ol>
          ) : (
            <p className="whitespace-pre-wrap text-sm leading-relaxed w-full break-words">{recipe.instructions}</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
