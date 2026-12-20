'use client';

import React from 'react';
import { Recipe } from '@/types';
import { MarkdownText } from '../MarkdownText';
import { InlineRecipeCard } from '../InlineRecipeCard';

interface MarkdownWithRecipesProps {
  content: string;
  recipes?: Recipe[];
}

interface ContentPart {
  type: 'text' | 'recipe';
  content?: string;
  recipeId?: string;
  key: number;
}

export function MarkdownWithRecipes({ content, recipes = [] }: MarkdownWithRecipesProps) {
  // Create a map for quick recipe lookup by ID
  const recipeMap = React.useMemo(() => {
    const map = new Map<string, Recipe>();
    recipes.forEach((recipe) => {
      map.set(String(recipe.id), recipe);
    });
    return map;
  }, [recipes]);

  // Parse content to find [ID: xxx] patterns
  const parts = React.useMemo(() => {
    const idPattern = /\[ID:\s*([^\]]+)\]/g;
    const result: ContentPart[] = [];
    let lastIndex = 0;
    let match;
    let key = 0;

    while ((match = idPattern.exec(content)) !== null) {
      // Add text before [ID: xxx]
      if (match.index > lastIndex) {
        result.push({
          type: 'text',
          content: content.slice(lastIndex, match.index),
          key: key++,
        });
      }

      // Add recipe component
      result.push({
        type: 'recipe',
        recipeId: match[1].trim(),
        key: key++,
      });

      lastIndex = match.index + match[0].length;
    }

    // Add remaining text
    if (lastIndex < content.length) {
      result.push({
        type: 'text',
        content: content.slice(lastIndex),
        key: key++,
      });
    }

    return result;
  }, [content]);

  // If no [ID: xxx] patterns found, just render as markdown
  if (parts.length === 0) {
    return <MarkdownText content={content} />;
  }

  return (
    <div>
      {parts.map((part) => {
        if (part.type === 'recipe' && part.recipeId) {
          const recipe = recipeMap.get(part.recipeId);
          if (recipe) {
            return <InlineRecipeCard key={part.key} recipe={recipe} />;
          }
          // Recipe not found in list, show placeholder
          return (
            <div
              key={part.key}
              className="my-2 p-2 bg-muted rounded-lg text-sm text-muted-foreground"
            >
              🍽️ Món ăn ID: {part.recipeId}
            </div>
          );
        }
        // Render text part
        return <MarkdownText key={part.key} content={part.content || ''} />;
      })}
    </div>
  );
}

export default MarkdownWithRecipes;
