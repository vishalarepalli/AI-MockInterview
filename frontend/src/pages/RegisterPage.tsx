import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { extractErrorMessage } from '../utils/error';
import { Sparkles, Mail, Lock, User as UserIcon, Briefcase, ArrowRight, AlertCircle, Loader2 } from 'lucide-react';

const ROLES = [
  "Software Engineer",
  "Full Stack Developer",
  "Backend Developer",
  "Frontend Developer",
  "Python Developer",
  "Java Developer",
  "SQL Developer"
];

const EXPERIENCE_LEVELS = [
  "Beginner",
  "Intermediate",
  "Advanced"
];

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [targetRole, setTargetRole] = useState('Full Stack Developer');
  const [experienceLevel, setExperienceLevel] = useState('Intermediate');
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const trimmedName = fullName.trim();
    const trimmedEmail = email.trim();

    if (trimmedName.length < 2) {
      setError('Full name must be at least 2 characters.');
      return;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      setError('Please enter a valid email address.');
      return;
    }

    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }

    setIsSubmitting(true);
    try {
      await register({
        full_name: trimmedName,
        email: trimmedEmail,
        password,
        target_role: targetRole,
        experience_level: experienceLevel
      });
      navigate('/dashboard');
    } catch (err: unknown) {
      setError(extractErrorMessage(err, 'Failed to create account. Please check your information.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-[85vh] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-lg glow-card rounded-2xl p-8 border border-slate-800 bg-slate-900/60 backdrop-blur-xl">
        <div className="text-center space-y-2 mb-8">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-electric-500 to-violet-500 p-0.5 mx-auto flex items-center justify-center shadow-glow">
            <div className="w-full h-full bg-navy-950 rounded-[10px] flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-electric-400" />
            </div>
          </div>
          <h1 className="text-2xl font-bold text-brandWhite">Create Your Account</h1>
          <p className="text-xs text-coolGrey">Join thousands of engineers leveling up with AI interview practice</p>
        </div>

        {error && (
          <div className="mb-6 p-3 rounded-xl bg-red-500/10 border border-red-500/30 flex items-start gap-2.5 text-xs text-red-400">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-coolGrey mb-1.5">Full Name</label>
            <div className="relative">
              <UserIcon className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                required
                minLength={2}
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Alex Morgan (min. 2 characters)"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-coolGrey mb-1.5">Email Address</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="alex@example.com"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-coolGrey mb-1.5">Password</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Minimum 6 characters"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-coolGrey mb-1.5">Target Job Role</label>
              <div className="relative">
                <Briefcase className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
                <select
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite focus:outline-none focus:border-electric-500 transition-colors appearance-none"
                >
                  {ROLES.map((role) => (
                    <option key={role} value={role}>{role}</option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-coolGrey mb-1.5">Experience Level</label>
              <select
                value={experienceLevel}
                onChange={(e) => setExperienceLevel(e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite focus:outline-none focus:border-electric-500 transition-colors"
              >
                {EXPERIENCE_LEVELS.map((lvl) => (
                  <option key={lvl} value={lvl}>{lvl}</option>
                ))}
              </select>
            </div>
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full mt-4 py-3 rounded-xl font-semibold text-sm bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow transition-all flex items-center justify-center gap-2 disabled:opacity-50 active:scale-98"
          >
            {isSubmitting ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <>
                <span>Create Account</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>

        <div className="mt-6 pt-6 border-t border-slate-800 text-center text-xs text-coolGrey">
          Already registered?{' '}
          <Link to="/login" className="font-semibold text-electric-400 hover:underline">
            Sign in here
          </Link>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
