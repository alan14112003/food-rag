'use client';

import { ReactNode, useEffect } from 'react';
import { GoogleOAuthProvider } from '@react-oauth/google';
import { ReactQueryProvider } from '@/lib/react-query';
import { ReduxProvider } from '@/store/provider';
import { useAppDispatch } from '@/store/hooks';
import { initializeAuth } from '@/store/slices/authSlice';
import { Navbar } from '@/features/layout/Navbar';

const GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID || '';

function AuthInitializer({ children }: { children: ReactNode }) {
  const dispatch = useAppDispatch();

  useEffect(() => {
    dispatch(initializeAuth());
  }, [dispatch]);

  return <>{children}</>;
}

function AppLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        {children}
      </main>
    </div>
  );
}

export function Providers({ children }: { children: ReactNode }) {
  return (
    <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}>
      <ReduxProvider>
        <ReactQueryProvider>
          <AuthInitializer>
            <AppLayout>{children}</AppLayout>
          </AuthInitializer>
        </ReactQueryProvider>
      </ReduxProvider>
    </GoogleOAuthProvider>
  );
}
