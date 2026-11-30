import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Sparkles, Compass, BarChart3, BookOpen, LogOut, User as UserIcon, PlusCircle } from 'lucide-react';

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const isActive = (path: string) => location.pathname === path;

  return (
    <header className="sticky top-0 z-50 backdrop-blur-md bg-navy-950/80 border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand */}
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-electric-600 to-violet-500 p-0.5 flex items-center justify-center shadow-glow group-hover:scale-105 transition-transform duration-200">
            <div className="w-full h-full bg-navy-950 rounded-[10px] flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-electric-400" />
            </div>
          </div>
          <div>
            <span className="font-bold text-lg tracking-tight text-brandWhite group-hover:text-electric-400 transition-colors">
              AI Interview Buddy
            </span>
            <span className="hidden sm:inline-block ml-2 text-[10px] uppercase font-mono tracking-wider px-1.5 py-0.5 rounded bg-electric-500/10 text-electric-400 border border-electric-500/20">
              v2.0 AI
            </span>
          </div>
        </Link>

        {/* Center Links */}
        <nav className="hidden md:flex items-center gap-1">
          {user ? (
            <>
              <Link
                to="/dashboard"
                className={`px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${
                  isActive('/dashboard')
                    ? 'text-electric-400 bg-slate-900 border border-electric-500/20'
                    : 'text-coolGrey hover:text-brandWhite hover:bg-slate-900/50'
                }`}
              >
                Dashboard
              </Link>
              <Link
                to="/question-bank"
                className={`px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${
                  isActive('/question-bank')
                    ? 'text-electric-400 bg-slate-900 border border-electric-500/20'
                    : 'text-coolGrey hover:text-brandWhite hover:bg-slate-900/50'
                }`}
              >
                Question Bank
              </Link>
              <Link
                to="/history"
                className={`px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${
                  isActive('/history')
                    ? 'text-electric-400 bg-slate-900 border border-electric-500/20'
                    : 'text-coolGrey hover:text-brandWhite hover:bg-slate-900/50'
                }`}
              >
                History & Reports
              </Link>
            </>
          ) : (
            <>
              <a
                href="#features"
                className="px-3 py-1.5 text-sm font-medium text-coolGrey hover:text-brandWhite transition-colors"
              >
                Features
              </a>
              <a
                href="#how-it-works"
                className="px-3 py-1.5 text-sm font-medium text-coolGrey hover:text-brandWhite transition-colors"
              >
                How It Works
              </a>
              <Link
                to="/question-bank"
                className="px-3 py-1.5 text-sm font-medium text-coolGrey hover:text-brandWhite transition-colors"
              >
                Question Bank
              </Link>
              <a
                href="#testimonials"
                className="px-3 py-1.5 text-sm font-medium text-coolGrey hover:text-brandWhite transition-colors"
              >
                Reviews
              </a>
            </>
          )}
        </nav>

        {/* Right CTA */}
        <div className="flex items-center gap-3">
          {user ? (
            <div className="flex items-center gap-3">
              <Link
                to="/interview/new"
                className="hidden sm:inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow transition-all active:scale-95"
              >
                <PlusCircle className="w-3.5 h-3.5" />
                <span>Start Interview</span>
              </Link>

              <Link
                to="/profile"
                className="flex items-center gap-2 px-2.5 py-1 rounded-lg hover:bg-slate-800 text-coolGrey hover:text-brandWhite transition-colors border border-transparent hover:border-slate-700"
                title="Profile Settings"
              >
                <div className="w-7 h-7 rounded-full bg-slate-800 border border-electric-500/30 flex items-center justify-center text-xs font-semibold text-electric-400">
                  {user.full_name?.charAt(0) || 'U'}
                </div>
                <span className="hidden lg:inline text-xs font-medium text-brandWhite truncate max-w-[120px]">
                  {user.full_name}
                </span>
              </Link>

              <button
                onClick={handleLogout}
                className="p-1.5 rounded-lg text-coolGrey hover:text-red-400 hover:bg-red-500/10 transition-colors"
                title="Sign out"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2.5">
              <Link
                to="/login"
                className="px-3.5 py-1.5 text-sm font-medium text-coolGrey hover:text-brandWhite hover:bg-slate-900 rounded-lg transition-colors"
              >
                Sign In
              </Link>
              <Link
                to="/register"
                className="px-4 py-1.5 text-sm font-semibold rounded-lg bg-electric-500 hover:bg-electric-600 text-white shadow-glow transition-all active:scale-95"
              >
                Get Started
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

export default Navbar;
