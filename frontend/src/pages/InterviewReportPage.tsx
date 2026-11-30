import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { interviewApi } from '../services/api';
import { Interview, PerformanceReport } from '../types';
import ScoreGauge from '../components/ScoreGauge';
import confetti from 'canvas-confetti';
import {
  Sparkles,
  Award,
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  ArrowRight,
  BookOpen,
  Printer,
  ChevronDown,
  ChevronUp,
  ShieldCheck,
  RefreshCw,
  Loader2,
  BarChart2
} from 'lucide-react';

export const InterviewReportPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [interview, setInterview] = useState<Interview | null>(null);
  const [report, setReport] = useState<PerformanceReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expandedQuestion, setExpandedQuestion] = useState<number | null>(null);

  useEffect(() => {
    const fetchReportData = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const interviewData = await interviewApi.getDetail(id);
        setInterview(interviewData);

        if (interviewData.performance_report) {
          setReport(interviewData.performance_report);
        } else {
          const reportData = await interviewApi.getReport(id);
          setReport(reportData);
        }

        // Trigger confetti celebration if overall score >= 75%
        if ((interviewData.overall_score || 0) >= 75) {
          confetti({
            particleCount: 80,
            spread: 70,
            origin: { y: 0.6 }
          });
        }
      } catch (err: any) {
        console.error("Failed to load interview report:", err);
        setError("Unable to retrieve performance report. Please ensure the interview is completed.");
      } finally {
        setLoading(false);
      }
    };

    fetchReportData();
  }, [id]);

  const handlePrint = () => {
    window.print();
  };

  const toggleAccordion = (idx: number) => {
    setExpandedQuestion(expandedQuestion === idx ? null : idx);
  };

  if (loading) {
    return (
      <div className="min-h-[80vh] flex flex-col items-center justify-center text-coolGrey">
        <Loader2 className="w-8 h-8 text-electric-400 animate-spin mb-3" />
        <p className="text-sm font-medium">Synthesizing comprehensive AI evaluation report...</p>
      </div>
    );
  }

  if (error || !interview || !report) {
    return (
      <div className="max-w-xl mx-auto py-20 text-center space-y-4">
        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs">
          {error || "Report not available."}
        </div>
        <Link
          to="/dashboard"
          className="inline-flex items-center gap-2 px-4 py-2 bg-slate-800 text-white rounded-xl text-xs font-semibold"
        >
          Return to Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 print:p-0">
      {/* Report Header Card */}
      <div className="glow-card rounded-2xl p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 relative overflow-hidden border border-electric-500/30">
        <div className="space-y-2 z-10">
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-electric-500/10 border border-electric-500/20 text-xs font-mono text-electric-400">
            <Sparkles className="w-3.5 h-3.5" />
            <span>AI Mock Performance Dossier</span>
          </div>
          <h1 className="text-3xl font-extrabold text-brandWhite">
            {interview.job_role} Analysis
          </h1>
          <p className="text-xs sm:text-sm text-coolGrey">
            Session completed on {new Date(report.created_at).toLocaleDateString()} • {interview.interview_type} • {interview.difficulty} • {interview.mode} Mode
          </p>
        </div>

        <div className="flex items-center gap-3 shrink-0 z-10 print:hidden">
          <button
            onClick={handlePrint}
            className="p-2.5 rounded-xl bg-slate-900 border border-slate-800 text-coolGrey hover:text-brandWhite hover:border-slate-700 transition-colors"
            title="Print or Export PDF"
          >
            <Printer className="w-4 h-4" />
          </button>
          <Link
            to="/interview/new"
            className="px-4 py-2.5 rounded-xl font-bold text-xs bg-gradient-to-r from-electric-500 to-violet-500 text-white shadow-glow transition-all"
          >
            Retake Another Mock
          </Link>
        </div>
      </div>

      {/* Primary Score & 5-Dimension Grid */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-stretch">
        {/* Overall Score Radial */}
        <div className="md:col-span-4 glow-card rounded-2xl p-6 flex flex-col items-center justify-center text-center space-y-3">
          <ScoreGauge score={report.final_score} size={150} label="Final Composite Rating" />
          <p className="text-xs text-coolGrey max-w-xs">
            Synthesized across {interview.total_questions} questions according to tier rubrics.
          </p>
        </div>

        {/* 5-Dimension Competency Scores */}
        <div className="md:col-span-8 glow-card rounded-2xl p-6 flex flex-col justify-between space-y-4">
          <div>
            <h3 className="text-sm font-bold text-brandWhite uppercase font-mono tracking-wider">
              5-Dimension Assessment Breakdown
            </h3>
            <p className="text-xs text-coolGrey mt-0.5">
              Individual category averages scored against senior industry standards.
            </p>
          </div>

          <div className="space-y-3">
            {[
              { label: 'Technical Knowledge', score: report.technical_avg, color: 'bg-electric-500' },
              { label: 'Communication Clarity', score: report.communication_avg, color: 'bg-violet-500' },
              { label: 'Answer Relevance', score: report.relevance_avg, color: 'bg-emerald-400' },
              { label: 'Completeness & Trade-offs', score: report.completeness_avg, color: 'bg-teal-400' },
              { label: 'Problem Solving Depth', score: report.problem_solving_avg, color: 'bg-amber-400' },
            ].map((dim, i) => (
              <div key={i} className="space-y-1">
                <div className="flex items-center justify-between text-xs font-medium">
                  <span className="text-brandWhite">{dim.label}</span>
                  <span className="font-mono text-coolGrey">{Math.round(dim.score)}%</span>
                </div>
                <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${dim.color} transition-all duration-700`}
                    style={{ width: `${Math.min(100, dim.score)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Executive Summary */}
      <div className="glow-card rounded-2xl p-6 space-y-3">
        <h3 className="text-sm font-bold text-brandWhite uppercase font-mono tracking-wider flex items-center gap-2">
          <Award className="w-4 h-4 text-electric-400" />
          <span>Executive Summary</span>
        </h3>
        <p className="text-xs sm:text-sm text-coolGrey leading-relaxed">
          {report.executive_summary}
        </p>
      </div>

      {/* Strengths & Weaknesses Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Key Strengths */}
        <div className="glow-card rounded-2xl p-6 space-y-3 border-l-4 border-l-emerald-400">
          <h4 className="text-xs font-bold font-mono uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4" />
            <span>Key Strengths Highlighted</span>
          </h4>
          <ul className="space-y-2 text-xs text-coolGrey">
            {report.key_strengths?.map((str, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-emerald-400 mt-0.5">•</span>
                <span className="text-brandWhite">{str}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Key Weaknesses / Gaps */}
        <div className="glow-card rounded-2xl p-6 space-y-3 border-l-4 border-l-amber-400">
          <h4 className="text-xs font-bold font-mono uppercase tracking-wider text-amber-400 flex items-center gap-1.5">
            <AlertTriangle className="w-4 h-4" />
            <span>Areas for Improvement</span>
          </h4>
          <ul className="space-y-2 text-xs text-coolGrey">
            {report.key_weaknesses?.map((weak, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-amber-400 mt-0.5">•</span>
                <span className="text-brandWhite">{weak}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Recommended Next Practice Topics */}
      <div className="glow-card rounded-2xl p-6 space-y-4">
        <div className="flex items-center gap-2 text-violet-400">
          <Lightbulb className="w-5 h-5" />
          <h3 className="text-base font-bold text-brandWhite">Targeted Study Plan</h3>
        </div>
        <p className="text-xs text-coolGrey">
          Review these specific technical concepts to raise your composite score on the next simulation:
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {report.recommended_topics?.map((topic, idx) => (
            <div
              key={idx}
              className="p-3.5 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between text-xs"
            >
              <span className="text-brandWhite font-medium">{topic}</span>
              <Link
                to="/question-bank"
                className="text-violet-400 hover:text-violet-300 font-mono text-[11px] ml-2 shrink-0"
              >
                Find Questions →
              </Link>
            </div>
          ))}
        </div>
      </div>

      {/* Question by Question Transcript Accordion */}
      <div className="glow-card rounded-2xl p-6 space-y-4">
        <h3 className="text-base font-bold text-brandWhite">Question-by-Question Audit</h3>
        <p className="text-xs text-coolGrey">
          Review each question prompt, your submitted response, and the exact AI critique.
        </p>

        <div className="space-y-3 pt-2">
          {interview.questions?.map((q, idx) => {
            const isExpanded = expandedQuestion === idx;
            const fb = q.answer?.feedback;

            return (
              <div key={q.id} className="rounded-xl border border-slate-800 overflow-hidden bg-slate-900/40">
                <button
                  type="button"
                  onClick={() => toggleAccordion(idx)}
                  className="w-full p-4 text-left flex items-center justify-between hover:bg-slate-900 transition-colors"
                >
                  <div className="space-y-1 pr-4">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono font-bold text-electric-400">Q{q.sequence_order}</span>
                      <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-slate-800 text-coolGrey">
                        {q.category}
                      </span>
                    </div>
                    <p className="text-sm font-semibold text-brandWhite line-clamp-1">
                      {q.question_text}
                    </p>
                  </div>

                  <div className="flex items-center gap-3 shrink-0">
                    {fb && (
                      <span className="font-mono text-sm font-bold text-emerald-400">
                        {Math.round(fb.overall_score)}%
                      </span>
                    )}
                    {isExpanded ? (
                      <ChevronUp className="w-4 h-4 text-coolGrey" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-coolGrey" />
                    )}
                  </div>
                </button>

                {isExpanded && (
                  <div className="p-4 border-t border-slate-800 bg-navy-950/70 space-y-4 text-xs">
                    <div>
                      <p className="font-mono uppercase text-[10px] text-coolGrey mb-1">Your Submitted Answer:</p>
                      <p className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-brandWhite whitespace-pre-wrap leading-relaxed">
                        {q.answer?.answer_text || "No answer recorded."}
                      </p>
                    </div>

                    {fb && (
                      <div className="space-y-3">
                        <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 text-center">
                          {[
                            { l: 'Tech', v: fb.technical_score },
                            { l: 'Comm', v: fb.communication_score },
                            { l: 'Relev', v: fb.relevance_score },
                            { l: 'Compl', v: fb.completeness_score },
                            { l: 'ProbSolv', v: fb.problem_solving_score },
                          ].map((d, i) => (
                            <div key={i} className="p-2 rounded bg-slate-900 border border-slate-800">
                              <p className="text-[9px] font-mono text-coolGrey uppercase">{d.l}</p>
                              <p className="text-xs font-bold text-brandWhite">{Math.round(d.v)}%</p>
                            </div>
                          ))}
                        </div>

                        {fb.sample_answer && (
                          <div className="p-3 rounded-xl bg-violet-500/10 border border-violet-500/20 space-y-1">
                            <p className="font-semibold text-violet-400">Exemplary Senior Answer:</p>
                            <p className="text-coolGrey leading-relaxed italic">"{fb.sample_answer}"</p>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Disclaimer */}
      <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex items-start gap-3 text-xs text-coolGrey">
        <ShieldCheck className="w-4 h-4 text-electric-400 shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <span className="font-semibold text-brandWhite">Assessment Disclaimer:</span> This AI performance report provides realistic educational estimates based on automated evaluation rubrics. It is designed to guide mock interview practice and does not constitute a definitive or contractual guarantee of hiring outcome at external organizations.
        </p>
      </div>
    </div>
  );
};

export default InterviewReportPage;
