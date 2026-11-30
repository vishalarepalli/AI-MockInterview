import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { analyticsApi } from '../services/api';
import { DashboardAnalytics } from '../types';
import ScoreGauge from '../components/ScoreGauge';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts';
import {
  Sparkles,
  Play,
  TrendingUp,
  Award,
  AlertTriangle,
  Lightbulb,
  Clock,
  ArrowRight,
  BookOpen,
  Calendar,
  Layers,
  Loader2
} from 'lucide-react';

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<DashboardAnalytics | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await analyticsApi.getDashboard();
        setData(res);
      } catch (err: any) {
        console.error("Failed to load dashboard data:", err);
        setError("Unable to load performance metrics from the database.");
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, []);

  if (loading) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center text-coolGrey">
        <Loader2 className="w-8 h-8 text-electric-400 animate-spin mb-3" />
        <p className="text-sm font-medium">Aggregating interview performance metrics...</p>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Welcome Banner */}
      <div className="glow-card rounded-2xl p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 relative overflow-hidden">
        <div className="space-y-2 z-10">
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-electric-500/10 border border-electric-500/20 text-xs font-mono text-electric-400">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Target Role: {user?.target_role || "Software Engineer"}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-brandWhite">
            Welcome back, {user?.full_name?.split(' ')[0] || 'Engineer'}!
          </h1>
          <p className="text-xs sm:text-sm text-coolGrey max-w-xl">
            You are currently preparing for <span className="text-brandWhite font-semibold">{user?.target_role}</span> ({user?.experience_level} Level). Run another mock interview to calibrate your score.
          </p>
        </div>

        <div className="flex items-center gap-3 shrink-0 z-10">
          <Link
            to="/interview/new"
            className="px-5 py-3 rounded-xl font-bold text-sm bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow hover:shadow-glow-lg transition-all flex items-center gap-2 active:scale-95"
          >
            <Play className="w-4 h-4 fill-current" />
            <span>Start New Interview</span>
          </Link>
        </div>

        {/* Subtle decorative glow circle */}
        <div className="absolute right-0 top-0 w-80 h-80 bg-electric-500/10 rounded-full blur-3xl pointer-events-none -z-0" />
      </div>

      {/* Top 3 Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
        {/* Card 1: Completed Sessions */}
        <div className="glow-card rounded-2xl p-6 flex items-center justify-between">
          <div className="space-y-1">
            <span className="text-xs font-mono uppercase tracking-wider text-coolGrey">Completed Sessions</span>
            <p className="text-3xl font-extrabold text-brandWhite">{data?.completed_interviews || 0}</p>
            <p className="text-[11px] text-coolGrey">
              Total created: {data?.total_interviews || 0}
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-electric-500/10 border border-electric-500/30 flex items-center justify-center text-electric-400">
            <Layers className="w-6 h-6" />
          </div>
        </div>

        {/* Card 2: Average Score Gauge */}
        <div className="glow-card rounded-2xl p-6 flex items-center justify-between">
          <div className="space-y-1">
            <span className="text-xs font-mono uppercase tracking-wider text-coolGrey">Average Score</span>
            <p className="text-3xl font-extrabold text-brandWhite">{data?.average_score || 0}%</p>
            <p className="text-[11px] text-coolGrey">Across evaluated questions</p>
          </div>
          <div className="w-16 h-16 shrink-0">
            <ScoreGauge score={data?.average_score || 0} size={64} label="" showGrade={false} />
          </div>
        </div>

        {/* Card 3: Top Domain Strength */}
        <div className="glow-card rounded-2xl p-6 flex items-center justify-between">
          <div className="space-y-1">
            <span className="text-xs font-mono uppercase tracking-wider text-coolGrey">Key Strength</span>
            <p className="text-lg font-bold text-emerald-400 truncate max-w-[180px]">
              {data?.strongest_skills?.[0] || "Communication"}
            </p>
            <p className="text-[11px] text-coolGrey">Top evaluated dimension</p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <Award className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Main Analytics Grid: Weekly Chart & Skill Radar */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Weekly Performance Trend (Line Chart) */}
        <div className="lg:col-span-8 glow-card rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <h2 className="text-base font-bold text-brandWhite flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-electric-400" />
                <span>Weekly Performance Trend</span>
              </h2>
              <p className="text-xs text-coolGrey">Average score over the past 7 days</p>
            </div>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-coolGrey border border-slate-700">
              Last 7 Days
            </span>
          </div>

          <div className="h-[260px] w-full pt-4">
            {data?.weekly_scores && data.weekly_scores.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.weekly_scores}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1b243b" />
                  <XAxis dataKey="day" stroke="#A0A8BA" fontSize={11} tickLine={false} />
                  <YAxis domain={[0, 100]} stroke="#A0A8BA" fontSize={11} tickLine={false} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#151C2E',
                      borderColor: '#283756',
                      borderRadius: '12px',
                      color: '#F5F6FA',
                      fontSize: '12px',
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="score"
                    name="Score (%)"
                    stroke="#7189FF"
                    strokeWidth={3}
                    dot={{ fill: '#7189FF', strokeWidth: 2, r: 4 }}
                    activeDot={{ r: 6, fill: '#9B8CFF' }}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-coolGrey">
                No weekly sessions recorded yet. Start an interview to see trends!
              </div>
            )}
          </div>
        </div>

        {/* 5-Dimension Competency Radar */}
        <div className="lg:col-span-4 glow-card rounded-2xl p-6 space-y-4 flex flex-col justify-between">
          <div>
            <h2 className="text-base font-bold text-brandWhite">5-Dimension Matrix</h2>
            <p className="text-xs text-coolGrey">Core competencies evaluated by Gemini</p>
          </div>

          <div className="h-[230px] w-full flex items-center justify-center">
            {data?.skill_breakdown && data.skill_breakdown.some(s => s.score > 0) ? (
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={data.skill_breakdown}>
                  <PolarGrid stroke="#283756" />
                  <PolarAngleAxis dataKey="skill" stroke="#A0A8BA" fontSize={10} />
                  <PolarRadiusAxis domain={[0, 100]} stroke="#283756" tick={false} />
                  <Radar
                    name="Proficiency"
                    dataKey="score"
                    stroke="#9B8CFF"
                    fill="#7189FF"
                    fillOpacity={0.4}
                  />
                </RadarChart>
              </ResponsiveContainer>
            ) : (
              <div className="text-center p-4 text-xs text-coolGrey">
                Complete your first interview to generate your competency radar!
              </div>
            )}
          </div>

          <div className="pt-2 border-t border-slate-800 text-[11px] text-coolGrey flex justify-between">
            <span>Primary Focus:</span>
            <span className="font-semibold text-violet-400">{data?.weakest_skills?.[0] || "System Design"}</span>
          </div>
        </div>
      </div>

      {/* Weaknesses & Recommended Practice Topics */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Recommended Topics based on past weaknesses */}
        <div className="glow-card rounded-2xl p-6 space-y-4">
          <div className="flex items-center gap-2 text-violet-400">
            <Lightbulb className="w-5 h-5" />
            <h3 className="text-base font-bold text-brandWhite">Recommended Practice Topics</h3>
          </div>
          <p className="text-xs text-coolGrey">
            Generated by AI based on gaps identified in your recent answers.
          </p>
          <div className="space-y-2.5">
            {data?.recommended_topics?.map((topic, i) => (
              <div
                key={i}
                className="p-3 rounded-xl bg-slate-900 border border-slate-800 hover:border-violet-500/30 flex items-center justify-between text-xs transition-colors"
              >
                <div className="flex items-center gap-2.5">
                  <span className="w-5 h-5 rounded-md bg-violet-500/10 text-violet-400 font-mono text-[10px] flex items-center justify-center font-bold">
                    {i + 1}
                  </span>
                  <span className="text-brandWhite font-medium">{topic}</span>
                </div>
                <Link
                  to="/question-bank"
                  className="text-violet-400 hover:text-violet-300 font-mono text-[11px] shrink-0"
                >
                  Practice →
                </Link>
              </div>
            ))}
          </div>
        </div>

        {/* Identified Vulnerabilities / Weak Skills */}
        <div className="glow-card rounded-2xl p-6 space-y-4">
          <div className="flex items-center gap-2 text-amber-400">
            <AlertTriangle className="w-5 h-5" />
            <h3 className="text-base font-bold text-brandWhite">Areas Requiring Attention</h3>
          </div>
          <p className="text-xs text-coolGrey">
            Conceptual points where your responses scored below average.
          </p>
          <div className="space-y-3">
            {data?.weakest_skills?.map((weakness, i) => (
              <div key={i} className="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-brandWhite">{weakness}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 border border-amber-500/20">
                    Needs Practice
                  </span>
                </div>
                <p className="text-[11px] text-coolGrey">
                  Focus on explaining the underlying operational mechanics, performance trade-offs, and failure recovery.
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Interview Activity Table */}
      <div className="glow-card rounded-2xl p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-brandWhite">Recent Interview Activity</h3>
            <p className="text-xs text-coolGrey">Your latest mock interview sessions</p>
          </div>
          <Link
            to="/history"
            className="text-xs text-electric-400 hover:underline flex items-center gap-1 font-medium"
          >
            <span>View All History</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {data?.recent_interviews && data.recent_interviews.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-800 text-coolGrey font-mono uppercase text-[10px]">
                <tr>
                  <th className="py-3 px-4">Role</th>
                  <th className="py-3 px-4">Type</th>
                  <th className="py-3 px-4">Difficulty</th>
                  <th className="py-3 px-4">Mode</th>
                  <th className="py-3 px-4">Date</th>
                  <th className="py-3 px-4">Score</th>
                  <th className="py-3 px-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {data.recent_interviews.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-900/40 transition-colors">
                    <td className="py-3 px-4 font-semibold text-brandWhite">{item.job_role}</td>
                    <td className="py-3 px-4 text-coolGrey">{item.interview_type}</td>
                    <td className="py-3 px-4">
                      <span className="px-2 py-0.5 rounded-full bg-slate-800 text-[10px] font-mono text-coolGrey">
                        {item.difficulty}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-coolGrey">{item.mode}</td>
                    <td className="py-3 px-4 text-coolGrey font-mono text-[11px]">{item.created_at}</td>
                    <td className="py-3 px-4 font-mono font-bold">
                      {item.overall_score !== null && item.overall_score !== undefined ? (
                        <span className={item.overall_score >= 75 ? "text-emerald-400" : "text-amber-400"}>
                          {Math.round(item.overall_score)}%
                        </span>
                      ) : (
                        <span className="text-coolGrey font-normal italic">In Progress</span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-right">
                      {item.status === 'completed' ? (
                        <Link
                          to={`/interview/${item.id}/report`}
                          className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-electric-400 text-[11px] font-medium transition-colors"
                        >
                          View Report
                        </Link>
                      ) : (
                        <Link
                          to={`/interview/${item.id}`}
                          className="px-2.5 py-1 rounded bg-electric-500 hover:bg-electric-600 text-white text-[11px] font-medium transition-colors"
                        >
                          Resume
                        </Link>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-10 space-y-3">
            <p className="text-xs text-coolGrey">No interviews completed yet.</p>
            <Link
              to="/interview/new"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-electric-500 hover:bg-electric-600 text-white transition-colors"
            >
              <Play className="w-3.5 h-3.5 fill-current" />
              <span>Launch Your First Interview</span>
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardPage;
