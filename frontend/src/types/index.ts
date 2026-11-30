export interface User {
  id: string;
  email: string;
  full_name: string;
  target_role: string;
  experience_level: string;
  bio?: string;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Feedback {
  id: string;
  technical_score: number;
  communication_score: number;
  relevance_score: number;
  completeness_score: number;
  problem_solving_score: number;
  overall_score: number;
  strengths: string[];
  weaknesses: string[];
  missing_concepts: string[];
  sample_answer?: string;
  follow_up_prompt?: string;
  created_at: string;
}

export interface Answer {
  id: string;
  question_id: string;
  interview_id: string;
  answer_text: string;
  audio_duration_seconds?: number;
  submitted_at: string;
  feedback?: Feedback;
}

export interface Question {
  id: string;
  interview_id: string;
  question_text: string;
  category: string;
  difficulty: string;
  sequence_order: number;
  created_at: string;
  answer?: Answer | null;
}

export interface PerformanceReport {
  id: string;
  interview_id: string;
  user_id: string;
  technical_avg: number;
  communication_avg: number;
  relevance_avg: number;
  completeness_avg: number;
  problem_solving_avg: number;
  final_score: number;
  executive_summary: string;
  key_strengths: string[];
  key_weaknesses: string[];
  recommended_topics: string[];
  created_at: string;
}

export interface Interview {
  id: string;
  user_id: string;
  job_role: string;
  interview_type: string;
  difficulty: string;
  mode: 'Text' | 'Voice';
  total_questions: number;
  current_question_index: number;
  status: 'in_progress' | 'completed' | 'abandoned';
  overall_score?: number | null;
  summary?: string | null;
  created_at: string;
  completed_at?: string | null;
  questions?: Question[];
  performance_report?: PerformanceReport | null;
}

export interface QuestionBankItem {
  id: string;
  title: string;
  question_text: string;
  category: string;
  difficulty: string;
  role_relevance: string;
  key_concepts: string[];
  sample_answer: string;
  is_favorited: boolean;
  created_at: string;
}

export interface WeeklyScoreItem {
  day: string;
  date: string;
  score: number;
  interviews_count: number;
}

export interface SkillScoreItem {
  skill: string;
  score: number;
  fullMark: number;
}

export interface DashboardAnalytics {
  total_interviews: number;
  completed_interviews: number;
  average_score: number;
  weekly_scores: WeeklyScoreItem[];
  skill_breakdown: SkillScoreItem[];
  strongest_skills: string[];
  weakest_skills: string[];
  recommended_topics: string[];
  role_distribution: { name: string; value: number }[];
  recent_interviews: {
    id: string;
    job_role: string;
    interview_type: string;
    difficulty: string;
    mode: string;
    status: string;
    overall_score?: number;
    created_at: string;
    total_questions: number;
    current_question_index: number;
  }[];
}
