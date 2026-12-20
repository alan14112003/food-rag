'use client';

import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';

interface RequireAuthMessageProps {
  title?: string;
  message?: string;
  buttonText?: string;
}

export function RequireAuthMessage({
  title = 'Please Sign In',
  message = 'You need to sign in to access this feature',
  buttonText = 'Sign In Now',
}: RequireAuthMessageProps) {
  const router = useRouter();

  return (
    <div className="container mx-auto px-4 py-16 text-center">
      <div className="text-8xl mb-6">🔒</div>
      <h2 className="text-2xl font-bold mb-4">{title}</h2>
      <p className="text-muted-foreground mb-6 max-w-md mx-auto">{message}</p>
      <Button
        onClick={() => router.push('/login')}
        className="bg-gradient-to-r from-orange-500 to-red-500"
      >
        {buttonText}
      </Button>
    </div>
  );
}
