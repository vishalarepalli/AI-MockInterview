import React, { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { interviewApi } from '../services/api';
import { extractErrorMessage } from '../utils/error';
import {
  Sparkles,
  Briefcase,
  Layers,
  Gauge,
  Mic,
  MessageSquare,
  HelpCircle,
  Clock,
  ArrowRight,
  Loader2,
  Check,
  ShieldAlert
} from 'lucide-react';

const ROLES = [
  { id: 'Full Stack Developer', label: 'Full Stack Developer', desc: 'Architecture, frontend frameworks, backend APIs, databases' },
  { id: 'Python Developer', label: 'Python Developer', desc: 'CPython internals, async IO, data structures, backend pipelines' },
  { id: 'Java Developer', label: 'Java Developer', desc: 'JVM memory model, multithreading, Spring Boot, GC tuning' },
  { id: 'Frontend Developer', label: 'Frontend Developer', desc: 'React internals, performance, CSS box model, Core Web Vitals' },
  { id: 'Backend Developer', label: 'Backend Developer', desc: 'Distributed systems, indexing, REST/GraphQL, concurrency' },
  { id: 'SQL Developer', label: 'SQL Developer', desc: 'Analytical queries, indexing, query execution plans, partitioning' },
  { id: 'Software Engineer', label: 'Software Engineer', desc: 'SOLID principles, system design, algorithm optimization, testing' },
];

const TYPES = [
  { id: 'Technical', label: 'Technical Round', desc: 'Deep domain concepts, systems architecture, coding heuristics' },
  { id: 'Behavioral', label: 'Behavioral (STAR)', desc: 'Conflict resolution, leadership, failure recovery, teamwork' },
  { id: 'HR', label: 'HR & Cultural Fit', desc: 'Career path, stakeholder alignment, motivation, work ethic' },
];

const DIFFICULTIES = [
  { id: 'Beginner', label: 'Beginner', badge: 'Junior / Intern (0-2 YOE)' },
  { id: 'Intermediate', label: 'Intermediate', badge: 'Mid-Level (2-5 YOE)' },
  { id: 'Advanced', label: 'Advanced', badge: 'Senior / Staff (5+ YOE)' },
];

const QUESTION_COUNTS = [5, 10, 15];

export const InterviewConfigPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const initialRole = searchParams.get('role') || 'Full Stack Developer';

  const [jobRole, setJobRole] = useState(initialRole);
  const [interviewType, setInterviewType] = useState('Technical');
  const [difficulty, setDifficulty] = useState('Intermediate');
  const [mode, setMode] = useState<'Text' | 'Voice'>('Text');
  const [questionCount, setQuestionCount] = useState(5);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      const interview = await interviewApi.create({
        job_role: jobRole,
        interview_type: interviewType,
        difficulty,
        mode,
        total_questions: questionCount,
      });

      navigate(`/interview/${interview.id}`);
    } catch (err: unknown) {
      console.error("Failed to launch interview:", err);
      setError(extractErrorMessage(err, 'Failed to start interview. Please check your network or try again.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-electric-500/10 border border-electric-500/20 text-xs font-mono text-electric-400">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Interactive Setup</span>
        </div>
        <h1 className="text-3xl font-extrabold text-brandWhite">Configure Mock Interview</h1>
        <p className="text-sm text-coolGrey">
          Tailor your interview simulation to replicate the exact seniority and technical stack of your target company.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-xs text-red-400 flex items-center gap-2.5">
          <ShieldAlert className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-8">
        {/* Step 1: Select Target Role */}
        <div className="glow-card rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-brandWhite flex items-center gap-2">
              <Briefcase className="w-4 h-4 text-electric-400" />
              <span>1. Target Engineering Role</span>
            </h2>
            <span className="text-xs font-mono text-coolGrey">{ROLES.length} Specialized Tracks</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {ROLES.map((role) => {
              const selected = jobRole === role.id;
              return (
                <button
                  type="button"
                  key={role.id}
                  onClick={() => setJobRole(role.id)}
                  className={`text-left p-4 rounded-xl border transition-all relative ${
                    selected
                      ? 'bg-electric-500/10 border-electric-500 shadow-glow'
                      : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                  }`}
                >
                  {selected && (
                    <div className="absolute top-3 right-3 w-5 h-5 rounded-full bg-electric-500 flex items-center justify-center text-white">
                      <Check className="w-3 h-3 stroke-[3]" />
                    </div>
                  )}
                  <p className="font-semibold text-sm text-brandWhite">{role.label}</p>
                  <p className="text-xs text-coolGrey mt-1 line-clamp-2">{role.desc}</p>
                </button>
              );
            })}
          </div>
        </div>

        {/* Step 2: Interview Type & Difficulty */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Interview Type */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <h2 className="text-base font-bold text-brandWhite flex items-center gap-2">
              <Layers className="w-4 h-4 text-violet-400" />
              <span>2. Interview Format</span>
            </h2>
            <div className="space-y-3">
              {TYPES.map((type) => {
                const selected = interviewType === type.id;
                return (
                  <button
                    type="button"
                    key={type.id}
                    onClick={() => setInterviewType(type.id)}
                    className={`w-full text-left p-3.5 rounded-xl border transition-all flex items-center justify-between ${
                      selected
                        ? 'bg-violet-500/10 border-violet-500'
                        : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                    }`}
                  >
                    <div>
                      <p className="font-semibold text-sm text-brandWhite">{type.label}</p>
                      <p className="text-xs text-coolGrey mt-0.5">{type.desc}</p>
                    </div>
                    {selected && (
                      <div className="w-5 h-5 rounded-full bg-violet-500 flex items-center justify-center text-white shrink-0 ml-3">
                        <Check className="w-3 h-3 stroke-[3]" />
                      </div>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Difficulty */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <h2 className="text-base font-bold text-brandWhite flex items-center gap-2">
              <Gauge className="w-4 h-4 text-emerald-400" />
              <span>3. Target Seniority / Difficulty</span>
            </h2>
            <div className="space-y-3">
              {DIFFICULTIES.map((diff) => {
                const selected = difficulty === diff.id;
                return (
                  <button
                    type="button"
                    key={diff.id}
                    onClick={() => setDifficulty(diff.id)}
                    className={`w-full text-left p-3.5 rounded-xl border transition-all flex items-center justify-between ${
                      selected
                        ? 'bg-emerald-500/10 border-emerald-500'
                        : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                    }`}
                  >
                    <div>
                      <p className="font-semibold text-sm text-brandWhite">{diff.label}</p>
                      <p className="text-xs text-coolGrey mt-0.5 font-mono">{diff.badge}</p>
                    </div>
                    {selected && (
                      <div className="w-5 h-5 rounded-full bg-emerald-500 flex items-center justify-center text-white shrink-0 ml-3">
                        <Check className="w-3 h-3 stroke-[3]" />
                      </div>
                    )}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* Step 3: Mode & Question Count */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Interaction Mode */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <h2 className="text-base font-bold text-brandWhite flex items-center gap-2">
              <MessageSquare className="w-4 h-4 text-electric-400" />
              <span>4. Interaction Mode</span>
            </h2>
            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => setMode('Text')}
                className={`p-4 rounded-xl border text-center transition-all ${
                  mode === 'Text'
                    ? 'bg-electric-500/15 border-electric-500'
                    : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                }`}
              >
                <MessageSquare className="w-6 h-6 mx-auto mb-2 text-electric-400" />
                <p className="font-semibold text-sm text-brandWhite">Text Editor</p>
                <p className="text-[11px] text-coolGrey mt-1">Written keyboard answers</p>
              </button>

              <button
                type="button"
                onClick={() => setMode('Voice')}
                className={`p-4 rounded-xl border text-center transition-all ${
                  mode === 'Voice'
                    ? 'bg-violet-500/15 border-violet-500'
                    : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                }`}
              >
                <Mic className="w-6 h-6 mx-auto mb-2 text-violet-400" />
                <p className="font-semibold text-sm text-brandWhite">Voice Speech</p>
                <p className="text-[11px] text-coolGrey mt-1">Live microphone + transcript</p>
              </button>
            </div>
          </div>

          {/* Question Count */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <h2 className="text-base font-bold text-brandWhite flex items-center gap-2">
              <HelpCircle className="w-4 h-4 text-violet-400" />
              <span>5. Question Count</span>
            </h2>
            <div className="grid grid-cols-3 gap-3">
              {QUESTION_COUNTS.map((count) => {
                const selected = questionCount === count;
                return (
                  <button
                    type="button"
                    key={count}
                    onClick={() => setQuestionCount(count)}
                    className={`py-4 rounded-xl border text-center transition-all ${
                      selected
                        ? 'bg-gradient-to-tr from-electric-500/20 to-violet-500/20 border-electric-500 font-bold'
                        : 'bg-slate-900/60 border-slate-800 text-coolGrey hover:border-slate-700'
                    }`}
                  >
                    <span className="text-2xl font-mono text-brandWhite block">{count}</span>
                    <span className="text-[10px] text-coolGrey uppercase tracking-wider">
                      ~{count * 3} Mins
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* Configuration Review Summary & Submit Button */}
        <div className="glow-card rounded-2xl p-6 border border-electric-500/30 bg-slate-900/90 flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="space-y-1 text-center md:text-left">
            <p className="text-xs font-mono uppercase tracking-wider text-electric-400">Ready to Launch Session</p>
            <h3 className="text-lg font-bold text-brandWhite">
              {jobRole} • {interviewType} • {difficulty}
            </h3>
            <p className="text-xs text-coolGrey flex items-center justify-center md:justify-start gap-3">
              <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> ~{questionCount * 3} minutes</span>
              <span>•</span>
              <span>{questionCount} Questions</span>
              <span>•</span>
              <span className="font-semibold text-brandWhite">{mode} Mode</span>
            </p>
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full md:w-auto px-8 py-3.5 rounded-xl font-bold text-sm bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow hover:shadow-glow-lg transition-all flex items-center justify-center gap-2 active:scale-95 disabled:opacity-50"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Generating Adaptive Questions...</span>
              </>
            ) : (
              <>
                <span>Enter Interview Room</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default InterviewConfigPage;
