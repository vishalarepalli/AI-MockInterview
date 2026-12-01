import React from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, Shield, Cpu, Terminal, ArrowUpRight } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-navy-950 border-t border-slate-800/80 text-coolGrey text-sm pt-12 pb-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 pb-10 border-b border-slate-800/60">
          {/* Brand Col */}
          <div className="md:col-span-1 space-y-3">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-electric-500 to-violet-500 flex items-center justify-center shadow-glow">
                <Sparkles className="w-4 h-4 text-white" />
              </div>
              <span className="font-bold text-base text-brandWhite">AI Interview Buddy</span>
            </div>
            <p className="text-xs text-coolGrey leading-relaxed">
              Practice Smarter. Interview Better. Master technical, behavioral, and system design interviews with adaptive AI.
            </p>
            <div className="flex items-center gap-2 pt-1 text-[11px] font-mono text-electric-400">
              <span className="inline-block w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
              Gemini 2.0 Engine Online
            </div>
          </div>

          {/* Practice & Roles */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-brandWhite mb-3">Roles Covered</h4>
            <ul className="space-y-1.5 text-xs">
              <li><Link to="/interview/new?role=Full+Stack+Developer" className="hover:text-electric-400 transition-colors">Full Stack Developer</Link></li>
              <li><Link to="/interview/new?role=Python+Developer" className="hover:text-electric-400 transition-colors">Python Developer</Link></li>
              <li><Link to="/interview/new?role=Java+Developer" className="hover:text-electric-400 transition-colors">Java Developer</Link></li>
              <li><Link to="/interview/new?role=Frontend+Developer" className="hover:text-electric-400 transition-colors">Frontend Developer</Link></li>
              <li><Link to="/interview/new?role=SQL+Developer" className="hover:text-electric-400 transition-colors">SQL Developer</Link></li>
            </ul>
          </div>

          {/* Resources & Question Bank */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-brandWhite mb-3">Question Bank</h4>
            <ul className="space-y-1.5 text-xs">
              <li><Link to="/question-bank?category=Data+Structures" className="hover:text-electric-400 transition-colors">Data Structures & Algorithms</Link></li>
              <li><Link to="/question-bank?category=Operating+Systems" className="hover:text-electric-400 transition-colors">Operating Systems & Paging</Link></li>
              <li><Link to="/question-bank?category=Computer+Networks" className="hover:text-electric-400 transition-colors">Computer Networks & TCP</Link></li>
              <li><Link to="/question-bank?category=DBMS" className="hover:text-electric-400 transition-colors">DBMS & ACID Transactions</Link></li>
              <li><Link to="/question-bank?category=Behavioral+Questions" className="hover:text-electric-400 transition-colors">Behavioral STAR Framework</Link></li>
            </ul>
          </div>

          {/* Platform & Architecture */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-brandWhite mb-3">Platform Specs</h4>
            <ul className="space-y-2 text-xs">
              <li className="flex items-center gap-1.5 text-coolGrey">
                <Cpu className="w-3.5 h-3.5 text-violet-400" />
                <span>Google Gemini AI Engine</span>
              </li>
              <li className="flex items-center gap-1.5 text-coolGrey">
                <Terminal className="w-3.5 h-3.5 text-electric-400" />
                <span>FastAPI + PostgreSQL Architecture</span>
              </li>
              <li className="flex items-center gap-1.5 text-coolGrey">
                <Shield className="w-3.5 h-3.5 text-emerald-400" />
                <span>Strict User Isolation & JWT</span>
              </li>
              <li className="pt-2">
                <a
                  href="/api/docs"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-[11px] text-electric-400 hover:underline font-mono"
                >
                  Interactive Swagger API Docs <ArrowUpRight className="w-3 h-3" />
                </a>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Disclaimers */}
        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between text-xs text-coolGrey/70 gap-3">
          <p>© {new Date().getFullYear()} AI Interview Buddy. Practice Smarter. Interview Better.</p>
          <p className="text-[11px] italic max-w-lg text-center sm:text-right">
            Note: AI evaluations provide educational readiness estimates based on established hiring rubrics.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
