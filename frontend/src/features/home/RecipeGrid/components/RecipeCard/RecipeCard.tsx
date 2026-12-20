'use client';

import Image from 'next/image';
import Link from 'next/link';
import { Clock, Users } from 'lucide-react';
import { Card, CardContent, CardFooter } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Recipe } from '@/types';
import { truncateText, capitalizeTitle } from '@/utils';
import { cn } from '@/lib/utils';

interface RecipeCardProps {
  recipe: Recipe;
  compact?: boolean;
}

export function RecipeCard({ recipe, compact = false }: RecipeCardProps) {
  // Lấy ảnh từ backend API, fallback về placeholder nếu không có
  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  const imageUrl = recipe.image_name 
    ? `${API_URL}/images/${recipe.image_name}.jpg`
    : '/placeholder-food.svg';

  if (compact) {
    return (
      <Link href={`/recipes/${recipe.id}`}>
        <Card className="group overflow-hidden transition-all duration-300 hover:shadow-lg hover:-translate-y-0.5 cursor-pointer">
          <div className="flex items-center gap-3 p-3">
            <div className="relative w-16 h-16 rounded-lg overflow-hidden flex-shrink-0">
              <Image
                src={imageUrl}
                alt={recipe.title}
                fill
                className="object-cover transition-transform duration-300 group-hover:scale-110"
                sizes="64px"
              />
            </div>
            <div className="flex-1 min-w-0">
              <h4 className="font-medium text-sm line-clamp-1 group-hover:text-orange-500 transition-colors">
                {capitalizeTitle(recipe.title)}
              </h4>
              <p className="text-xs text-muted-foreground mt-1 line-clamp-1">
                {truncateText(recipe.ingredients, 50)}
              </p>
            </div>
          </div>
        </Card>
      </Link>
    );
  }

  return (
    <Link href={`/recipes/${recipe.id}`}>
      <Card className="group overflow-hidden transition-all duration-300 hover:shadow-xl hover:-translate-y-1 cursor-pointer h-full">
        <div className="relative aspect-[4/3] overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent z-10" />
          <Image
            src={imageUrl}
            alt={recipe.title}
            fill
            className="object-cover transition-transform duration-300 group-hover:scale-110"
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
          />
          {recipe.similarity_score && (
            <Badge className="absolute top-3 right-3 z-20 bg-gradient-to-r from-orange-500 to-red-500">
              {Math.round(recipe.similarity_score * 100)}% match
            </Badge>
          )}
        </div>
        <CardContent className="p-4">
          <h3 className="font-semibold text-lg line-clamp-2 group-hover:text-orange-500 transition-colors">
            {capitalizeTitle(recipe.title)}
          </h3>
          <p className="text-sm text-muted-foreground mt-2 line-clamp-2">
            {truncateText(recipe.ingredients, 100)}
          </p>
        </CardContent>
        <CardFooter className="p-4 pt-0 flex items-center gap-4 text-sm text-muted-foreground">
          {recipe.matched_ingredients && recipe.matched_ingredients.length > 0 && (
            <div className="flex items-center gap-1">
              <Users className="h-4 w-4" />
              <span>{recipe.matched_ingredients.length} ingredients matched</span>
            </div>
          )}
        </CardFooter>
      </Card>
    </Link>
  );
}

export default RecipeCard;

