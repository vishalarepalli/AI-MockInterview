import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { interviewApi } from '../services/api';
import { Interview } from '../types';
import {
  History,
  Calendar,
  Briefcase,
  Layers,
  ArrowRight,
  TrendingUp,
  Clock,
  CheckCircle2,
  AlertCircle,
  Loader2,
  PlusCircle,
  Filter
} from 'lucide-react';

export const InterviewHistoryPage: React.FC = () => {
  const [interviews, setInterviews] = useState<Interview[]>([]);
  const [loading, setLoading] = useState(true);
  const [roleFilter, setRoleFilter] = useState<string>('All');
  const [statusFilter, setStatusFilter] = useState<string>('All');

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setLoading(true);
        const data = await interviewApi.list();
        setInterviews(data);
      } catch (err) {
        console.error("Failed to load interview history:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  const filteredInterviews = interviews.filter((item) => {
    const matchesRole = roleFilter === 'All' || item.job_role === roleFilter;
    const matchesStatus = statusFilter === 'All' || item.status === statusFilter;
    return matchesRole && matchesStatus;
  });

  const completedScores = interviews
    .filter((i) => i.status === 'completed' && i.overall_score !== null && i.overall_score !== undefined)
    .map((i) => i.overall_score as number);

  const averageScore = completedScores.length > 0
    ? Math.round(completedScores.reduce((a, b) => a + b, 0) / completedScores.length)
    : 0;

  const rolesList = Array.from(new Set(interviews.map((i) => i.job_role)));

  if (loading) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center text-coolGrey">
        <Loader2 className="w-8 h-8 text-electric-400 animate-spin mb-3" />
        <p className="text-sm font-medium">Loading your mock interview archive...</p>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-electric-500/10 border border-electric-500/20 text-xs font-mono text-electric-400">
            <History className="w-3.5 h-3.5" />
            <span>Interview Archive</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-brandWhite">
            Past Interview Records & Reports
          </h1>
          <p className="text-xs text-coolGrey">
            Review detailed transcripts, AI evaluations, and benchmark your progress across sessions.
          </p>
        </div>

        <Link
          to="/interview/new"
          className="px-4 py-2.5 rounded-xl font-bold text-xs bg-gradient-to-r from-electric-500 to-violet-500 text-white shadow-glow hover:shadow-glow-lg transition-all flex items-center gap-2"
        >
          <PlusCircle className="w-4 h-4" />
          <span>New Session</span>
        </Link>
      </div>

      {/* Summary KPI Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="glow-card rounded-xl p-4 flex items-center justify-between">
          <span className="text-xs text-coolGrey">Total Sessions Logged</span>
          <span className="text-xl font-bold font-mono text-brandWhite">{interviews.length}</span>
        </div>
        <div className="glow-card rounded-xl p-4 flex items-center justify-between">
          <span className="text-xs text-coolGrey">Completed Evaluations</span>
          <span className="text-xl font-bold font-mono text-emerald-400">{completedScores.length}</span>
        </div>
        <div className="glow-card rounded-xl p-4 flex items-center justify-between">
          <span className="text-xs text-coolGrey">Candidate Historical Avg</span>
          <span className="text-xl font-bold font-mono text-electric-400">{averageScore}%</span>
        </div>
      </div>

      {/* Filters */}
      <div className="glow-card rounded-xl p-4 flex flex-wrap items-center gap-4 text-xs">
        <div className="flex items-center gap-1.5 text-coolGrey font-mono">
          <Filter className="w-3.5 h-3.5" />
          <span>Filters:</span>
        </div>

        <div>
          <select
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-brandWhite text-xs focus:outline-none focus:border-electric-500"
          >
            <option value="All">All Roles ({interviews.length})</option>
            {rolesList.map((role) => (
              <option key={role} value={role}>{role}</option>
            ))}
          </select>
        </div>

        <div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-brandWhite text-xs focus:outline-none focus:border-electric-500"
          >
            <option value="All">All Statuses</option>
            <option value="completed">Completed</option>
            <option value="in_progress">In Progress</option>
          </select>
        </div>
      </div>

      {/* Interviews Table / Cards */}
      {filteredInterviews.length > 0 ? (
        <div className="glow-card rounded-2xl overflow-hidden border border-slate-800">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-800 bg-slate-900/60 text-coolGrey font-mono uppercase text-[10px]">
                <tr>
                  <th className="py-3 px-5">Target Role</th>
                  <th className="py-3 px-4">Round Type</th>
                  <th className="py-3 px-4">Difficulty</th>
                  <th className="py-3 px-4">Mode</th>
                  <th className="py-3 px-4">Date</th>
                  <th className="py-3 px-4">Performance Score</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filteredInterviews.map((item) => {
                  const score = item.overall_score;
                  const scoreDiff = score !== null && score !== undefined && averageScore > 0
                    ? Math.round(score - averageScore)
                    : null;

                  return (
                    <tr key={item.id} className="hover:bg-slate-900/40 transition-colors">
                      <td className="py-4 px-5 font-semibold text-brandWhite">{item.job_role}</td>
                      <td className="py-4 px-4 text-coolGrey">{item.interview_type}</td>
                      <td className="py-4 px-4">
                        <span className="px-2 py-0.5 rounded-full bg-slate-800 text-[10px] font-mono text-coolGrey">
                          {item.difficulty}
                        </span>
                      </td>
                      <td className="py-4 px-4 text-coolGrey">{item.mode}</td>
                      <td className="py-4 px-4 text-coolGrey font-mono text-[11px]">
                        {new Date(item.created_at).toLocaleDateString()}
                      </td>
                      <td className="py-4 px-4">
                        {score !== null && score !== undefined ? (
                          <div className="flex items-center gap-2">
                            <span className={`font-mono font-bold text-sm ${score >= 75 ? 'text-emerald-400' : 'text-amber-400'}`}>
                              {Math.round(score)}%
                            </span>
                            {scoreDiff !== null && scoreDiff !== 0 && (
                              <span className={`text-[10px] font-mono ${scoreDiff > 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                                ({scoreDiff > 0 ? `+${scoreDiff}` : scoreDiff}% vs avg)
                              </span>
                            )}
                          </div>
                        ) : (
                          <span className="text-coolGrey italic font-mono text-[11px]">Pending</span>
                        )}
                      </td>
                      <td className="py-4 px-4">
                        {item.status === 'completed' ? (
                          <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-md border border-emerald-500/20">
                            <CheckCircle2 className="w-3 h-3" /> Completed
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-[11px] font-medium text-electric-400 bg-electric-500/10 px-2 py-0.5 rounded-md border border-electric-500/20">
                            <Clock className="w-3 h-3" /> In Progress
                          </span>
                        )}
                      </td>
                      <td className="py-4 px-5 text-right">
                        {item.status === 'completed' ? (
                          <Link
                            to={`/interview/${item.id}/report`}
                            className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-electric-400 text-xs font-semibold transition-colors"
                          >
                            <span>Dossier</span>
                            <ArrowRight className="w-3 h-3" />
                          </Link>
                        ) : (
                          <Link
                            to={`/interview/${item.id}`}
                            className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-electric-500 hover:bg-electric-600 text-white text-xs font-semibold transition-colors"
                          >
                            <span>Resume</span>
                            <ArrowRight className="w-3 h-3" />
                          </Link>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="glow-card rounded-2xl p-12 text-center space-y-4">
          <p className="text-sm text-coolGrey">No interview sessions match the selected filters.</p>
          <Link
            to="/interview/new"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold bg-electric-500 hover:bg-electric-600 text-white transition-all"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Start an Interview</span>
          </Link>
        </div>
      )}
    </div>
  );
};

export default InterviewHistoryPage;
