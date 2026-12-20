'use client';

import React from 'react';

interface MarkdownTextProps {
  content: string;
}

export function MarkdownText({ content }: MarkdownTextProps) {
  const lines = content.split('\n');

  return (
    <div className="prose prose-sm max-w-none dark:prose-invert">
      {lines.map((line, index) => {
        // Headers
        if (line.startsWith('### ')) {
          return (
            <h4 key={index} className="text-base font-semibold mt-3 mb-1.5 text-foreground">
              {line.slice(4)}
            </h4>
          );
        }
        if (line.startsWith('## ')) {
          return (
            <h3 key={index} className="text-lg font-semibold mt-4 mb-2 text-foreground">
              {line.slice(3)}
            </h3>
          );
        }
        if (line.startsWith('# ')) {
          return (
            <h2 key={index} className="text-xl font-bold mt-4 mb-2 text-foreground">
              {line.slice(2)}
            </h2>
          );
        }

        // List items
        if (line.trim().startsWith('- ') || line.trim().startsWith('* ')) {
          const listContent = line.trim().slice(2);
          return (
            <li key={index} className="ml-4 text-sm text-foreground/90">
              {processInlineFormatting(listContent)}
            </li>
          );
        }

        // Numbered list
        const numberedMatch = line.trim().match(/^(\d+)\.\s(.*)$/);
        if (numberedMatch) {
          return (
            <li key={index} className="ml-4 text-sm text-foreground/90 list-decimal">
              {processInlineFormatting(numberedMatch[2])}
            </li>
          );
        }

        // Empty line
        if (line.trim() === '') {
          return <div key={index} className="h-2" />;
        }

        // Regular paragraph
        return (
          <p key={index} className="text-sm leading-relaxed text-foreground/90 mb-1">
            {processInlineFormatting(line)}
          </p>
        );
      })}
    </div>
  );
}

// Process bold and italic formatting
function processInlineFormatting(text: string): React.ReactNode {
  // Split by bold pattern first, then italic
  const parts: React.ReactNode[] = [];
  let remaining = text;
  let key = 0;

  // Process bold (**text**)
  const boldRegex = /\*\*(.*?)\*\*/g;
  let lastIndex = 0;
  let match;

  while ((match = boldRegex.exec(text)) !== null) {
    // Add text before match
    if (match.index > lastIndex) {
      parts.push(
        <span key={key++}>
          {processItalic(text.slice(lastIndex, match.index))}
        </span>
      );
    }
    // Add bold text
    parts.push(
      <strong key={key++} className="font-semibold">
        {match[1]}
      </strong>
    );
    lastIndex = match.index + match[0].length;
  }

  // Add remaining text
  if (lastIndex < text.length) {
    parts.push(
      <span key={key++}>
        {processItalic(text.slice(lastIndex))}
      </span>
    );
  }

  if (parts.length === 0) {
    return processItalic(text);
  }

  return <>{parts}</>;
}

// Process italic (*text*)
function processItalic(text: string): React.ReactNode {
  const parts: React.ReactNode[] = [];
  const italicRegex = /\*(.*?)\*/g;
  let lastIndex = 0;
  let match;
  let key = 0;

  while ((match = italicRegex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push(<span key={key++}>{text.slice(lastIndex, match.index)}</span>);
    }
    parts.push(
      <em key={key++} className="italic">
        {match[1]}
      </em>
    );
    lastIndex = match.index + match[0].length;
  }

  if (lastIndex < text.length) {
    parts.push(<span key={key++}>{text.slice(lastIndex)}</span>);
  }

  if (parts.length === 0) {
    return text;
  }

  return <>{parts}</>;
}

export default MarkdownText;
