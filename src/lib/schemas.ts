import { z } from 'zod';

export const LoginSchema = z.object({
  email: z.string().email('Enter a valid email'),
  password: z.string().min(1, 'Password is required'),
});

export const RegisterSchema = z
  .object({
    email: z.string().email('Enter a valid email'),
    password: z.string().min(8, 'Password must be at least 8 characters'),
    confirmPassword: z.string().min(1, 'Please confirm your password'),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword'],
  });

export const GameSchema = z.object({
  id: z.string().uuid(),
  external_id: z.string(),
  sport: z.string(),
  home_team: z.string(),
  away_team: z.string(),
  game_time: z.string(),
  status: z.enum(['scheduled', 'live', 'final']),
  home_score: z.number().nullable().optional(),
  away_score: z.number().nullable().optional(),
  home_win_rate: z.number().nullable().optional(),
  away_win_rate: z.number().nullable().optional(),
  home_avg_score: z.number().nullable().optional(),
  away_avg_score: z.number().nullable().optional(),
});

export const PredictionSchema = z.object({
  id: z.string().uuid(),
  user_id: z.string(),          // Firebase UID
  game_id: z.string().uuid(),
  predicted_winner: z.enum(['home', 'away']),
  confidence: z.number().nullable().optional(),
  is_correct: z.boolean().nullable().optional(),
  created_at: z.string(),
});

export const CreatePredictionSchema = z.object({
  game_id: z.string().uuid(),
  predicted_winner: z.enum(['home', 'away']),
});

export type LoginInput = z.infer<typeof LoginSchema>;
export type RegisterInput = z.infer<typeof RegisterSchema>;
export type Game = z.infer<typeof GameSchema>;
export type Prediction = z.infer<typeof PredictionSchema>;
export type CreatePrediction = z.infer<typeof CreatePredictionSchema>;
