'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { toast } from 'sonner';
import { GoogleLogin, CredentialResponse } from '@react-oauth/google';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useAppDispatch } from '@/store/hooks';
import { setUser } from '@/store/slices/authSlice';
import { authService } from '@/services';
import { storeAuthData } from '@/helpers';

export default function LoginPage() {
  const [isLoading, setIsLoading] = useState(false);
  const router = useRouter();
  const dispatch = useAppDispatch();

  const handleGoogleSuccess = async (credentialResponse: CredentialResponse) => {
    if (!credentialResponse.credential) {
      toast.error('Did not receive login information from Google');
      return;
    }

    setIsLoading(true);
    try {
      const response = await authService.googleLogin(credentialResponse.credential);
      storeAuthData(response.access_token, response.user);
      dispatch(setUser(response.user));
      toast.success('Login successful!');
      router.push('/');
    } catch (error: unknown) {
      console.error('Login error:', error);
      const err = error as { response?: { data?: { detail?: string } } };
      const detail = err.response?.data?.detail;
      if (detail) {
        toast.error(`Login failed: ${detail}`);
      } else {
        toast.error('Unable to connect to server. Make sure the backend is running.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleGoogleError = () => {
    toast.error('Login failed. Please try again.');
  };

  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center px-4">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <div className="text-6xl mb-4">🍳</div>
          <CardTitle className="text-2xl font-bold">
            <span className="bg-gradient-to-r from-orange-500 to-red-500 bg-clip-text text-transparent">
              COOKING
            </span>
          </CardTitle>
          <CardDescription>
            Sign in to save your favorite recipes and get personalized suggestions
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex justify-center">
            {isLoading ? (
              <div className="flex items-center gap-2 text-muted-foreground">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-current" />
                <span>Signing in...</span>
              </div>
            ) : (
              <GoogleLogin
                onSuccess={handleGoogleSuccess}
                onError={handleGoogleError}
                theme="outline"
                size="large"
                text="signin_with"
                shape="rectangular"
                locale="en"
              />
            )}
          </div>
          
          <p className="text-sm text-center text-muted-foreground">
            By signing in, you agree to our terms of service.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

