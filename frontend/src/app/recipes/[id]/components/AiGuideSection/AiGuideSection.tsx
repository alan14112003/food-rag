'use client';

import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Sparkles, RotateCw, ChefHat, Loader2, CheckCircle2, Languages, BookOpen } from 'lucide-react';
import { toast } from 'sonner';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Skeleton } from '@/components/ui/skeleton';
import { Separator } from '@/components/ui/separator';
import { recipeService } from '@/services';
import { MarkdownText } from '@/features/search/ChatSection/components/MarkdownText';
import { AiGuideSectionProps, GuideLanguage } from '../../types';
import { AI_GUIDE_LANGUAGES } from '../../constants';

export function AiGuideSection({ recipeId, recipeTitle }: AiGuideSectionProps) {
  const queryClient = useQueryClient();
  const [selectedLanguage, setSelectedLanguage] = useState<GuideLanguage>('vi');
  const [hasRequested, setHasRequested] = useState<boolean>(false);

  // Query to fetch AI guide (enabled when user requests it)
  const {
    data: guideData,
    isLoading,
    isFetching,
    error,
    refetch,
  } = useQuery({
    queryKey: ['recipe', recipeId, 'ai-guide', selectedLanguage],
    queryFn: () => recipeService.getAiGuide(recipeId, selectedLanguage, false),
    enabled: hasRequested,
    staleTime: 1000 * 60 * 60, // 1 hour cache
  });

  // Mutation to force-regenerate fresh guide
  const regenerateMutation = useMutation({
    mutationFn: () => recipeService.getAiGuide(recipeId, selectedLanguage, true),
    onSuccess: (data) => {
      queryClient.setQueryData(['recipe', recipeId, 'ai-guide', selectedLanguage], data);
      toast.success('AI Guide regenerated successfully!');
    },
    onError: (err: any) => {
      toast.error(err?.response?.data?.detail || 'Failed to regenerate AI guide. Please try again.');
    },
  });

  const handleGenerateClick = () => {
    setHasRequested(true);
    refetch();
  };

  const handleLanguageChange = (lang: GuideLanguage) => {
    setSelectedLanguage(lang);
    if (hasRequested) {
      // Will trigger useQuery with the new language
    }
  };

  const isBusy = isLoading || isFetching || regenerateMutation.isPending;

  return (
    <Card className="w-full max-w-full overflow-hidden border-orange-500/20 shadow-md">
      {/* Header Banner */}
      <CardHeader className="bg-gradient-to-r from-orange-500/10 via-amber-500/10 to-transparent p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 w-full max-w-full">
          <div className="flex items-center gap-3 max-w-full min-w-0">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-orange-500 to-amber-600 text-white shadow-sm">
              <ChefHat className="h-5 w-5" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2 flex-wrap">
                <CardTitle 
                  className="text-lg md:text-xl font-bold truncate max-w-full"
                  title="AI Detailed Cooking Guide"
                >
                  AI Detailed Cooking Guide
                </CardTitle>
                <Badge variant="secondary" className="bg-orange-100 text-orange-800 dark:bg-orange-950 dark:text-orange-300 flex items-center gap-1 text-xs">
                  <Sparkles className="h-3 w-3" />
                  Masterclass
                </Badge>
              </div>
              <CardDescription 
                className="text-xs md:text-sm text-muted-foreground truncate max-w-full mt-0.5"
                title="Deep step-by-step instructions, preparation secrets, and culinary tips"
              >
                Deep step-by-step instructions, preparation secrets, and culinary tips
              </CardDescription>
            </div>
          </div>

          {/* Action buttons & Language Switcher */}
          <div className="flex items-center gap-2 flex-wrap shrink-0">
            {/* Language Selection */}
            <div className="flex items-center rounded-lg border bg-background/80 p-0.5 text-xs">
              <Languages className="h-3.5 w-3.5 mx-1.5 text-muted-foreground" />
              {AI_GUIDE_LANGUAGES.map((lang) => (
                <button
                  key={lang.code}
                  onClick={() => handleLanguageChange(lang.code as GuideLanguage)}
                  disabled={isBusy}
                  className={`px-2.5 py-1 rounded-md font-medium transition-all ${
                    selectedLanguage === lang.code
                      ? 'bg-orange-500 text-white shadow-xs'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                  title={`Switch to ${lang.label}`}
                >
                  {lang.label}
                </button>
              ))}
            </div>

            {/* Action Button: Generate or Regenerate */}
            {!guideData?.guide ? (
              <Button
                onClick={handleGenerateClick}
                disabled={isBusy}
                className="bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white shadow-sm"
                title="Generate detailed cooking guide with AI"
              >
                {isBusy ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Sparkles className="mr-2 h-4 w-4" />
                    AI Cooking Guide
                  </>
                )}
              </Button>
            ) : (
              <Button
                variant="outline"
                size="sm"
                onClick={() => regenerateMutation.mutate()}
                disabled={isBusy}
                className="text-xs"
                title="Regenerate guide with fresh insights"
              >
                {regenerateMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" />
                ) : (
                  <RotateCw className="mr-1.5 h-3.5 w-3.5" />
                )}
                Regenerate
              </Button>
            )}
          </div>
        </div>
      </CardHeader>

      <Separator />

      {/* Content Area */}
      <CardContent className="p-6">
        {/* State 1: Loading state */}
        {isBusy && (
          <div className="flex flex-col items-center justify-center py-12 px-4 text-center space-y-4">
            <div className="relative flex items-center justify-center">
              <div className="h-16 w-16 rounded-full border-4 border-orange-500/20 border-t-orange-500 animate-spin" />
              <ChefHat className="h-6 w-6 text-orange-500 absolute" />
            </div>
            <div className="max-w-md w-full space-y-2">
              <h4 
                className="text-base font-semibold text-foreground truncate max-w-full"
                title="Chef AI is analyzing your recipe..."
              >
                Chef AI is analyzing your recipe...
              </h4>
              <p className="text-xs md:text-sm text-muted-foreground w-full break-words">
                Structuring step-by-step cooking steps, ingredient measurements, culinary secrets, and pairing ideas.
              </p>
            </div>
            <div className="w-full max-w-md space-y-2 pt-2">
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-5/6 mx-auto" />
              <Skeleton className="h-4 w-4/6 mx-auto" />
            </div>
          </div>
        )}

        {/* State 2: Error state */}
        {!isBusy && error && (
          <div className="py-8 px-4 text-center space-y-3">
            <div className="text-3xl">⚠️</div>
            <h4 className="text-base font-semibold text-destructive">Could not generate AI guide</h4>
            <p className="text-xs text-muted-foreground max-w-md mx-auto">
              Please check your backend connection and try again.
            </p>
            <Button variant="outline" size="sm" onClick={() => refetch()}>
              Try Again
            </Button>
          </div>
        )}

        {/* State 3: Guide is available */}
        {!isBusy && guideData?.guide && (
          <div className="w-full max-w-full space-y-4">
            {/* Cache notice if loaded from cache */}
            <div className="flex items-center justify-between text-xs text-muted-foreground flex-wrap gap-2">
              <div className="flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
                <span>
                  {guideData.cached ? 'Loaded from instant cache' : 'Generated by Gemini 2.5 Flash'}
                </span>
              </div>
              <span className="text-[11px] bg-muted px-2 py-0.5 rounded">
                Language: {selectedLanguage === 'vi' ? 'Vietnamese' : 'English'}
              </span>
            </div>

            {/* Scrollable Guide Content with explicit height */}
            <ScrollArea className="h-[550px] md:h-[650px] w-full max-w-full rounded-lg border bg-muted/15 p-5 md:p-7">
              <div className="w-full max-w-full break-words pr-4">
                <MarkdownText content={guideData.guide} />
              </div>
            </ScrollArea>
          </div>
        )}

        {/* State 4: Initial empty state before user clicks */}
        {!isBusy && !guideData && !error && (
          <div className="flex flex-col items-center justify-center py-10 px-4 text-center space-y-4 bg-muted/10 rounded-lg border border-dashed border-orange-500/30">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-orange-100 text-orange-600 dark:bg-orange-950/60 dark:text-orange-400">
              <BookOpen className="h-7 w-7" />
            </div>
            <div className="max-w-md w-full space-y-1.5">
              <h3 
                className="text-base md:text-lg font-semibold text-foreground truncate max-w-full"
                title="Want an in-depth Chef Guide for this recipe?"
              >
                Want an in-depth Chef Guide for this recipe?
              </h3>
              <p className="text-xs md:text-sm text-muted-foreground w-full break-words">
                Get step-by-step masterclass instructions, Vietnamese ingredient substitutions, seasoning secrets, and professional plating tips.
              </p>
            </div>
            <Button
              onClick={handleGenerateClick}
              size="lg"
              className="bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white shadow-md mt-2"
              title="Click to generate full AI cooking article"
            >
              <Sparkles className="mr-2 h-4 w-4" />
              Generate AI Guide
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

export default AiGuideSection;

