'use client';

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { toast } from 'sonner';
import { SearchInput } from './components/SearchInput';
import { SearchResults } from './components/SearchResults';
import { recipeService } from '@/services';
import { Recipe } from '@/types';

interface SearchResponse {
  recipes?: Recipe[];
  llm_response?: string;
}

export function SearchSection() {
  const [searchResults, setSearchResults] = useState<Recipe[]>([]);
  const [llmResponse, setLlmResponse] = useState<string>('');
  const [hasSearched, setHasSearched] = useState(false);

  const searchMutation = useMutation({
    mutationFn: (query: string) => recipeService.searchRecipes(query, 12),
    onSuccess: (data: SearchResponse | Recipe[] | string) => {
      setHasSearched(true);
      
      // Handle different response formats from backend
      if (typeof data === 'string') {
        // If response is just a string (LLM response)
        setLlmResponse(data);
        setSearchResults([]);
      } else if (Array.isArray(data)) {
        // If response is an array of recipes
        setSearchResults(data);
        setLlmResponse('');
      } else if (data && typeof data === 'object') {
        // If response is an object with recipes and llm_response
        setSearchResults(data.recipes || []);
        setLlmResponse(data.llm_response || '');
      }
    },
    onError: (error: Error) => {
      toast.error('Search error. Please try again.');
      console.error('Search error:', error);
    },
  });

  const handleSearch = (query: string) => {
    searchMutation.mutate(query);
  };

  return (
    <div className="space-y-8">
      <SearchInput onSearch={handleSearch} isLoading={searchMutation.isPending} />
      <SearchResults
        recipes={searchResults}
        llmResponse={llmResponse}
        isLoading={searchMutation.isPending}
        hasSearched={hasSearched}
      />
    </div>
  );
}

export default SearchSection;
