'use client';

import Image from 'next/image';
import Link from 'next/link';
import { Recipe } from '@/types';
import { cn } from '@/lib/utils';
import { capitalizeTitle } from '@/utils';

interface InlineRecipeCardProps {
  recipe: Recipe;
}

export function InlineRecipeCard({ recipe }: InlineRecipeCardProps) {
  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  const imageUrl = recipe.image_name
    ? `${API_URL}/images/${recipe.image_name}.jpg`
    : '/placeholder-food.svg';

  return (
    <Link href={`/recipes/${recipe.id}`} className="block my-3">
      <div
        className={cn(
          'group flex items-center gap-3 p-3',
          'bg-gradient-to-r from-orange-50 to-amber-50',
          'dark:from-orange-950/30 dark:to-amber-950/30',
          'border-2 border-orange-200 dark:border-orange-800',
          'rounded-xl shadow-sm',
          'hover:shadow-md hover:border-orange-400 dark:hover:border-orange-600',
          'hover:-translate-y-0.5',
          'transition-all duration-300',
          'cursor-pointer'
        )}
      >
        {/* Recipe Image */}
        <div className="relative w-14 h-14 rounded-lg overflow-hidden flex-shrink-0 ring-2 ring-orange-200 dark:ring-orange-700">
          <Image
            src={imageUrl}
            alt={recipe.title}
            fill
            className="object-cover transition-transform duration-300 group-hover:scale-110"
            sizes="56px"
          />
        </div>

        {/* Recipe Info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-0.5">
            <span className="text-lg">🍽️</span>
          </div>
          <h4 className="font-semibold text-sm text-foreground line-clamp-1 group-hover:text-orange-600 dark:group-hover:text-orange-400 transition-colors">
            {capitalizeTitle(recipe.title)}
          </h4>
        </div>

        {/* View Button */}
        <div
          className={cn(
            'px-3 py-1.5 text-xs font-medium',
            'bg-gradient-to-r from-orange-500 to-red-500',
            'text-white rounded-lg',
            'opacity-80 group-hover:opacity-100',
            'transition-opacity duration-200'
          )}
        >
          View
        </div>
      </div>
    </Link>
  );
}

export default InlineRecipeCard;
