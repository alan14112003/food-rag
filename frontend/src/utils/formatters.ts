/**
 * Format date to locale string
 */
export function formatDate(date: string | Date): string {
  return new Date(date).toLocaleDateString('vi-VN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
}

/**
 * Truncate text to specified length
 */
export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}

/**
 * Capitalize first letter of each word in a string
 */
export function capitalizeTitle(text: string): string {
  if (!text) return '';
  return text
    .split(' ')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(' ');
}

/**
 * Format ingredients string to array
 */
export function parseIngredients(ingredients: string): string[] {
  if (!ingredients) return [];
  // Try to parse as JSON array first
  try {
    const parsed = JSON.parse(ingredients);
    if (Array.isArray(parsed)) return parsed;
  } catch {
    // Not JSON, split by common delimiters
  }
  // Split by comma, newline, or semicolon
  return ingredients
    .split(/[,;\n]+/)
    .map((item) => item.trim())
    .filter((item) => item.length > 0);
}

/**
 * Format instructions string to steps
 */
export function parseInstructions(instructions: string): string[] {
  if (!instructions) return [];
  // Split by numbered steps or newlines
  return instructions
    .split(/\d+\.\s*|\n/)
    .map((step) => step.trim())
    .filter((step) => step.length > 0);
}

