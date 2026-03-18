import { initializeApp, getApps } from 'firebase/app';
import { getAuth, type Auth } from 'firebase/auth';

const firebaseConfig = {
  apiKey:            process.env.NEXT_PUBLIC_FIREBASE_API_KEY ?? '',
  authDomain:        process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN ?? '',
  projectId:         process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID ?? '',
  storageBucket:     process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET ?? '',
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID ?? '',
  appId:             process.env.NEXT_PUBLIC_FIREBASE_APP_ID ?? '',
};

// Firebase Auth is client-only. Skip init during SSR or when env vars are missing.
const configured = Boolean(firebaseConfig.apiKey);

const app =
  typeof window !== 'undefined' && configured
    ? getApps().length
      ? getApps()[0]
      : initializeApp(firebaseConfig)
    : undefined;

export const firebaseAuth: Auth | null = app ? getAuth(app) : null;
