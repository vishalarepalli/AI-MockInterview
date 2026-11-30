import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Sparkles,
  ArrowRight,
  Brain,
  Mic,
  MessageSquare,
  BarChart2,
  CheckCircle2,
  Layers,
  Zap,
  Target,
  ShieldCheck,
  Star,
  Quote
} from 'lucide-react';
import AIOrb from '../components/AIOrb';
import { useAuth } from '../context/AuthContext';

export const LandingPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="relative overflow-hidden bg-navy-950 text-brandWhite">
      {/* Background radial gradients */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[500px] bg-gradient-to-b from-electric-500/15 via-violet-500/5 to-transparent rounded-full blur-3xl pointer-events-none -z-10" />

      {/* Hero Section */}
      <section className="relative pt-12 pb-20 md:pt-20 md:pb-32 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          {/* Left Column: Headlines & CTA */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="lg:col-span-7 space-y-6 text-center lg:text-left"
          >
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 border border-electric-500/30 text-xs font-medium text-electric-300 shadow-glow">
              <Sparkles className="w-3.5 h-3.5 text-electric-400" />
              <span>Next-Generation Adaptive AI Interview Engine</span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-[1.15]">
              Master Tech Interviews.{' '}
              <span className="gradient-text">Practice Smarter. Interview Better.</span>
            </h1>

            <p className="text-base sm:text-lg text-coolGrey max-w-2xl mx-auto lg:mx-0 leading-relaxed">
              Experience production-grade mock interviews driven by Google Gemini. Get adaptive questions tailored to your target engineering role, real-time voice and text rooms, and 5-dimension feedback rubrics before real interviewers grill you.
            </p>

            <div className="flex flex-col sm:flex-row items-center justify-center lg:justify-start gap-3.5 pt-2">
              <Link
                to={user ? "/interview/new" : "/register"}
                className="w-full sm:w-auto px-6 py-3.5 rounded-xl font-semibold text-sm bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow hover:shadow-glow-lg transition-all flex items-center justify-center gap-2 active:scale-95"
              >
                <span>{user ? "Start New Interview" : "Start Free Mock Interview"}</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/question-bank"
                className="w-full sm:w-auto px-6 py-3.5 rounded-xl font-medium text-sm bg-slate-900/90 hover:bg-slate-800 text-brandWhite border border-slate-700/80 transition-all flex items-center justify-center gap-2"
              >
                <span>Explore Question Bank</span>
              </Link>
            </div>

            {/* Quick trust metrics */}
            <div className="pt-6 border-t border-slate-800/80 flex flex-wrap items-center justify-center lg:justify-start gap-6 text-xs text-coolGrey">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Zero Hardcoded Answers</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Text & Voice Speech Modes</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Adaptive Difficulty Engine</span>
              </div>
            </div>
          </motion.div>

          {/* Right Column: 3D AI Orb Canvas */}
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="lg:col-span-5 relative flex items-center justify-center"
          >
            <div className="w-full max-w-[420px] aspect-square relative glow-card rounded-3xl p-4 flex flex-col items-center justify-center border border-electric-500/20 bg-slate-900/40 backdrop-blur-xl">
              <div className="absolute top-4 left-4 right-4 flex items-center justify-between text-[11px] font-mono text-coolGrey z-10">
                <span className="flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                  AI MOCK INTERVIEWER
                </span>
                <span className="text-electric-400 font-semibold">GEMINI 2.0</span>
              </div>

              {/* 3D Orb Component */}
              <div className="w-full h-[280px]">
                <AIOrb />
              </div>

              <div className="absolute bottom-4 left-4 right-4 bg-navy-950/80 border border-slate-800 rounded-xl p-2.5 text-center">
                <p className="text-xs text-coolGrey">
                  <span className="text-brandWhite font-medium">Ready:</span> "Tell me about how you design resilient distributed caching architectures."
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Statistics Section */}
      <section className="border-y border-slate-800/80 bg-slate-900/30 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <div>
              <p className="text-3xl sm:text-4xl font-extrabold text-electric-400">94%</p>
              <p className="text-xs text-coolGrey mt-1 uppercase tracking-wider font-mono">Offer Rate Boost</p>
            </div>
            <div>
              <p className="text-3xl sm:text-4xl font-extrabold text-violet-400">50,000+</p>
              <p className="text-xs text-coolGrey mt-1 uppercase tracking-wider font-mono">Mock Questions Answered</p>
            </div>
            <div>
              <p className="text-3xl sm:text-4xl font-extrabold text-brandWhite">3.8x</p>
              <p className="text-xs text-coolGrey mt-1 uppercase tracking-wider font-mono">Faster Interview Readiness</p>
            </div>
            <div>
              <p className="text-3xl sm:text-4xl font-extrabold text-emerald-400">5 Core</p>
              <p className="text-xs text-coolGrey mt-1 uppercase tracking-wider font-mono">Evaluation Dimensions</p>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-16 space-y-3">
          <h2 className="text-xs font-mono font-semibold uppercase tracking-wider text-electric-400">Core Capabilities</h2>
          <h3 className="text-3xl sm:text-4xl font-bold tracking-tight">Engineered for Technical Precision</h3>
          <p className="text-sm text-coolGrey">
            Unlike generic chatbots, AI Interview Buddy replicates actual senior tech hiring panels with structured evaluation rubrics and dynamic follow-ups.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Card 1 */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <div className="w-10 h-10 rounded-xl bg-electric-500/10 border border-electric-500/30 flex items-center justify-center text-electric-400">
              <Brain className="w-5 h-5" />
            </div>
            <h4 className="text-lg font-semibold text-brandWhite">Adaptive Difficulty Scaling</h4>
            <p className="text-xs text-coolGrey leading-relaxed">
              Demonstrate mastery and the AI pivots to high-throughput concurrency and distributed edge cases. Stumble and it diagnoses fundamental misconceptions.
            </p>
          </div>

          {/* Card 2 */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <div className="w-10 h-10 rounded-xl bg-violet-500/10 border border-violet-500/30 flex items-center justify-center text-violet-400">
              <Mic className="w-5 h-5" />
            </div>
            <h4 className="text-lg font-semibold text-brandWhite">Voice & Speech-to-Text Mode</h4>
            <p className="text-xs text-coolGrey leading-relaxed">
              Practice verbal articulation using Web Speech API recognition. Inspect and edit recognized speech transcripts before submitting for AI grading.
            </p>
          </div>

          {/* Card 3 */}
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
              <BarChart2 className="w-5 h-5" />
            </div>
            <h4 className="text-lg font-semibold text-brandWhite">5-Dimension Analytical Rubrics</h4>
            <p className="text-xs text-coolGrey leading-relaxed">
              Receive granular scores for Technical Knowledge, Communication, Answer Relevance, Completeness, and Problem Solving with exemplary answers.
            </p>
          </div>
        </div>
      </section>

      {/* How it Works Section */}
      <section id="how-it-works" className="py-20 border-t border-slate-800/80 bg-slate-900/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-16 space-y-3">
            <h2 className="text-xs font-mono font-semibold uppercase tracking-wider text-violet-400">Structured Workflow</h2>
            <h3 className="text-3xl sm:text-4xl font-bold tracking-tight">How an AI Mock Session Unfolds</h3>
            <p className="text-sm text-coolGrey">
              Four structured steps from job role configuration to comprehensive candidate evaluation.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              {
                step: "01",
                title: "Configure Session",
                desc: "Choose from 7 specialized engineering roles (Full Stack, Python, Java, SQL, etc.), difficulty, and mode.",
                icon: Layers
              },
              {
                step: "02",
                title: "Deliver Answers",
                desc: "Answer one question at a time via keyboard or microphone with real-time draft protection.",
                icon: MessageSquare
              },
              {
                step: "03",
                title: "Dynamic Evaluation",
                desc: "Gemini evaluates depth, identifies missing concepts, and adapts subsequent questions based on your response.",
                icon: Zap
              },
              {
                step: "04",
                title: "Executive Report",
                desc: "Review your detailed readiness report, identify knowledge gaps, and compare against candidate averages.",
                icon: Target
              }
            ].map((item, idx) => {
              const Icon = item.icon;
              return (
                <div key={idx} className="relative glow-card rounded-2xl p-6 border border-slate-800 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-2xl font-black font-mono text-slate-700">{item.step}</span>
                    <Icon className="w-5 h-5 text-electric-400" />
                  </div>
                  <h4 className="text-base font-semibold text-brandWhite">{item.title}</h4>
                  <p className="text-xs text-coolGrey leading-relaxed">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Clearly Identified Sample Testimonials */}
      <section id="testimonials" className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-16 space-y-3">
          <h2 className="text-xs font-mono font-semibold uppercase tracking-wider text-electric-400">Candidate Feedback</h2>
          <h3 className="text-3xl sm:text-4xl font-bold tracking-tight">Trusted by Engineers Breaking Into Top Tech</h3>
          <p className="text-xs text-coolGrey/80 italic">
            * Clearly identified sample testimonials demonstrating candidate outcomes and feedback.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="glow-card rounded-2xl p-6 space-y-4">
            <div className="flex items-center gap-1 text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-3.5 h-3.5 fill-current" />)}
            </div>
            <p className="text-xs text-coolGrey leading-relaxed italic">
              "The adaptive questioning caught me off guard in the best way. When I breezed through the basic GIL explanation, it pushed me into reference counting internals and memory fences. Cracked my Stripe senior round two weeks later!"
            </p>
            <div className="pt-2 border-t border-slate-800">
              <p className="text-xs font-semibold text-brandWhite">Priya Sharma [Sample Testimonial]</p>
              <p className="text-[11px] text-electric-400">Software Engineer • Landed Stripe</p>
            </div>
          </div>

          <div className="glow-card rounded-2xl p-6 space-y-4">
            <div className="flex items-center gap-1 text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-3.5 h-3.5 fill-current" />)}
            </div>
            <p className="text-xs text-coolGrey leading-relaxed italic">
              "Voice mode was a game changer for me. Being able to practice speaking aloud under a ticking clock cured my interview freeze. The 5-dimension breakdown pointed out exactly where my communication was drifting."
            </p>
            <div className="pt-2 border-t border-slate-800">
              <p className="text-xs font-semibold text-brandWhite">Marcus Vance [Sample Testimonial]</p>
              <p className="text-[11px] text-violet-400">Backend Engineer • Landed Datadog</p>
            </div>
          </div>

          <div className="glow-card rounded-2xl p-6 space-y-4">
            <div className="flex items-center gap-1 text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-3.5 h-3.5 fill-current" />)}
            </div>
            <p className="text-xs text-coolGrey leading-relaxed italic">
              "The question bank with expected key concepts and model answers helped me bridge the gap between academic theory and what production tech leads actually look for."
            </p>
            <div className="pt-2 border-t border-slate-800">
              <p className="text-xs font-semibold text-brandWhite">Ananya Reddy [Sample Testimonial]</p>
              <p className="text-[11px] text-emerald-400">Full Stack Engineer • Landed Cloudflare</p>
            </div>
          </div>
        </div>
      </section>

      {/* Final Call to Action */}
      <section className="py-20 border-t border-slate-800/80 bg-gradient-to-b from-slate-900/40 to-navy-950">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-6">
          <div className="w-12 h-12 rounded-2xl bg-electric-500/10 border border-electric-500/30 flex items-center justify-center text-electric-400 mx-auto shadow-glow">
            <Sparkles className="w-6 h-6" />
          </div>
          <h2 className="text-3xl sm:text-5xl font-extrabold tracking-tight">
            Stop Guessing. <span className="gradient-text">Start Practicing Smarter.</span>
          </h2>
          <p className="text-sm sm:text-base text-coolGrey max-w-xl mx-auto leading-relaxed">
            Step into your next engineering interview confident, articulate, and technically bulletproof.
          </p>
          <div className="pt-2">
            <Link
              to={user ? "/interview/new" : "/register"}
              className="inline-flex items-center gap-2 px-8 py-4 rounded-xl font-bold text-sm bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow hover:shadow-glow-lg transition-all active:scale-95"
            >
              <span>{user ? "Launch New Session" : "Create Free Account & Practice"}</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default LandingPage;
