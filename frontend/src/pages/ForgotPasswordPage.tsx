import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { authApi } from '../services/api';
import { extractErrorMessage } from '../utils/error';
import { Mail, ArrowRight, CheckCircle2, AlertCircle, Loader2, KeyRound } from 'lucide-react';

export const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState('');
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [demoToken, setDemoToken] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setStatusMsg(null);
    setIsSubmitting(true);

    try {
      const res: any = await authApi.forgotPassword(email.trim());
      setStatusMsg(res.message);
      if (res.reset_token) {
        setDemoToken(res.reset_token);
      }
    } catch (err: unknown) {
      setError(extractErrorMessage(err, 'Failed to request reset. Please try again.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-[85vh] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md glow-card rounded-2xl p-8 border border-slate-800 bg-slate-900/60 backdrop-blur-xl">
        <div className="text-center space-y-2 mb-8">
          <div className="w-10 h-10 rounded-xl bg-electric-500/10 border border-electric-500/30 mx-auto flex items-center justify-center text-electric-400">
            <KeyRound className="w-5 h-5" />
          </div>
          <h1 className="text-2xl font-bold text-brandWhite">Reset Password</h1>
          <p className="text-xs text-coolGrey">Enter your account email to receive reset instructions</p>
        </div>

        {statusMsg && (
          <div className="mb-6 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-400 space-y-2">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{statusMsg}</span>
            </div>
            {demoToken && (
              <div className="pt-2 border-t border-emerald-500/20 text-[11px]">
                <p className="font-mono text-coolGrey mb-1">Testing Demo Token:</p>
                <Link
                  to={`/reset-password?token=${demoToken}`}
                  className="font-mono text-electric-400 underline break-all"
                >
                  Click to proceed to password reset form
                </Link>
              </div>
            )}
          </div>
        )}

        {error && (
          <div className="mb-6 p-3 rounded-xl bg-red-500/10 border border-red-500/30 flex items-start gap-2.5 text-xs text-red-400">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-coolGrey mb-1.5">Registered Email Address</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="your-email@example.com"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full mt-2 py-3 rounded-xl font-semibold text-sm bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow transition-all flex items-center justify-center gap-2 disabled:opacity-50 active:scale-98"
          >
            {isSubmitting ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <>
                <span>Send Reset Link</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>

        <div className="mt-6 pt-6 border-t border-slate-800 text-center text-xs text-coolGrey">
          Remembered your password?{' '}
          <Link to="/login" className="font-semibold text-electric-400 hover:underline">
            Back to login
          </Link>
        </div>
      </div>
    </div>
  );
};

export default ForgotPasswordPage;
