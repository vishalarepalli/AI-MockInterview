import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { userApi } from '../services/api';
import { extractErrorMessage } from '../utils/error';
import {
  User as UserIcon,
  Mail,
  Briefcase,
  Layers,
  FileText,
  Save,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Shield
} from 'lucide-react';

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

export const ProfilePage: React.FC = () => {
  const { user, updateUser } = useAuth();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [targetRole, setTargetRole] = useState(user?.target_role || 'Full Stack Developer');
  const [experienceLevel, setExperienceLevel] = useState(user?.experience_level || 'Intermediate');
  const [bio, setBio] = useState(user?.bio || '');

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setSuccessMsg(null);
    setErrorMsg(null);

    try {
      const updated = await userApi.updateProfile({
        full_name: fullName.trim(),
        target_role: targetRole,
        experience_level: experienceLevel,
        bio: bio.trim() ? bio.trim() : undefined,
      });

      updateUser(updated);
      setSuccessMsg('Profile updated successfully.');
      setTimeout(() => setSuccessMsg(null), 3500);
    } catch (err: unknown) {
      console.error("Failed to update profile:", err);
      setErrorMsg(extractErrorMessage(err, 'Failed to update profile settings.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div className="space-y-1">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-brandWhite">Account Settings</h1>
        <p className="text-xs sm:text-sm text-coolGrey">
          Update your candidate profile, target engineering track, and personal bio.
        </p>
      </div>

      {successMsg && (
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-400 flex items-center gap-2.5">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      {errorMsg && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-xs text-red-400 flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      <div className="glow-card rounded-2xl p-6 sm:p-8 space-y-6">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Identity info */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div>
              <label className="block text-xs font-medium text-coolGrey mb-1.5">Full Name</label>
              <div className="relative">
                <UserIcon className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite focus:outline-none focus:border-electric-500 transition-colors"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-coolGrey mb-1.5">Email Address (Immutable)</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-600 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  disabled
                  value={user?.email || ''}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900 border border-slate-800 text-sm text-coolGrey cursor-not-allowed font-mono text-xs"
                />
              </div>
            </div>
          </div>

          {/* Role and Level */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div>
              <label className="block text-xs font-medium text-coolGrey mb-1.5">Target Engineering Role</label>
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
              <label className="block text-xs font-medium text-coolGrey mb-1.5">Current Experience Level</label>
              <div className="relative">
                <Layers className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
                <select
                  value={experienceLevel}
                  onChange={(e) => setExperienceLevel(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite focus:outline-none focus:border-electric-500 transition-colors appearance-none"
                >
                  {EXPERIENCE_LEVELS.map((lvl) => (
                    <option key={lvl} value={lvl}>{lvl}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Bio / Background */}
          <div>
            <label className="block text-xs font-medium text-coolGrey mb-1.5">
              Professional Background / Candidate Bio (Optional)
            </label>
            <textarea
              rows={4}
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              placeholder="e.g. 3 years experience with distributed Python backends, FastAPI, PostgreSQL, and high-throughput Kafka streaming..."
              className="w-full p-4 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors resize-none leading-relaxed"
            />
          </div>

          <div className="flex items-center justify-between pt-4 border-t border-slate-800">
            <span className="text-[11px] font-mono text-coolGrey flex items-center gap-1.5">
              <Shield className="w-3.5 h-3.5 text-emerald-400" />
              <span>Encrypted User Credentials</span>
            </span>

            <button
              type="submit"
              disabled={isSubmitting}
              className="px-6 py-2.5 rounded-xl font-bold text-xs bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow transition-all flex items-center gap-2 active:scale-95 disabled:opacity-50"
            >
              {isSubmitting ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <>
                  <Save className="w-4 h-4" />
                  <span>Save Changes</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ProfilePage;
