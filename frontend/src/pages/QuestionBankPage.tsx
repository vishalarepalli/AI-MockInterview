import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { questionBankApi, interviewApi } from '../services/api';
import { extractErrorMessage } from '../utils/error';
import { QuestionBankItem } from '../types';
import {
  BookOpen,
  Search,
  Bookmark,
  BookmarkCheck,
  Play,
  Lightbulb,
  Layers,
  Sparkles,
  CheckCircle2,
  X,
  Loader2,
  Filter
} from 'lucide-react';

const CATEGORIES = [
  "All",
  "Python",
  "Java",
  "SQL",
  "DBMS",
  "Operating Systems",
  "Computer Networks",
  "Data Structures",
  "HTML/CSS/JavaScript",
  "HR",
  "Behavioral Questions"
];

const DIFFICULTIES = ["All", "Beginner", "Intermediate", "Advanced"];

export const QuestionBankPage: React.FC = () => {
  const navigate = useNavigate();
  const [questions, setQuestions] = useState<QuestionBankItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedDifficulty, setSelectedDifficulty] = useState('All');
  const [searchTerm, setSearchTerm] = useState('');
  const [favoritesOnly, setFavoritesOnly] = useState(false);

  // Active question modal
  const [activeModalItem, setActiveModalItem] = useState<QuestionBankItem | null>(null);
  const [isLaunchingPractice, setIsLaunchingPractice] = useState(false);

  // Dynamic question generation state
  const [isGenerating, setIsGenerating] = useState(false);
  const [generateError, setGenerateError] = useState<string | null>(null);
  const [generateSuccess, setGenerateSuccess] = useState<string | null>(null);

  const fetchQuestions = async () => {
    try {
      setLoading(true);
      const data = await questionBankApi.list({
        category: selectedCategory !== 'All' ? selectedCategory : undefined,
        difficulty: selectedDifficulty !== 'All' ? selectedDifficulty : undefined,
        search: searchTerm.trim() ? searchTerm.trim() : undefined,
        favorites_only: favoritesOnly ? true : undefined,
      });
      setQuestions(data);
    } catch (err) {
      console.error("Failed to load questions:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQuestions();
  }, [selectedCategory, selectedDifficulty, favoritesOnly]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchQuestions();
  };

  const handleToggleFavorite = async (e: React.MouseEvent, item: QuestionBankItem) => {
    e.stopPropagation();
    try {
      const res = await questionBankApi.toggleFavorite(item.id);
      setQuestions((prev) =>
        prev.map((q) => (q.id === item.id ? { ...q, is_favorited: res.is_favorited } : q))
      );
      if (activeModalItem && activeModalItem.id === item.id) {
        setActiveModalItem({ ...activeModalItem, is_favorited: res.is_favorited });
      }
    } catch (err) {
      console.error("Failed to toggle favorite:", err);
    }
  };

  // Launch single question practice session
  const handlePracticeQuestion = async (item: QuestionBankItem) => {
    setIsLaunchingPractice(true);
    try {
      let role = "Software Engineer";
      if (item.category.includes("Python")) role = "Python Developer";
      else if (item.category.includes("Java")) role = "Java Developer";
      else if (item.category.includes("SQL") || item.category.includes("DBMS")) role = "SQL Developer";
      else if (item.category.includes("HTML")) role = "Frontend Developer";

      const interview = await interviewApi.create({
        job_role: role,
        interview_type: item.category.includes("HR") ? "HR" : item.category.includes("Behavioral") ? "Behavioral" : "Technical",
        difficulty: item.difficulty,
        mode: "Text",
        total_questions: 1
      });

      navigate(`/interview/${interview.id}`);
    } catch (err) {
      console.error("Failed to launch question practice:", err);
    } finally {
      setIsLaunchingPractice(false);
    }
  };

  // Generate dynamic questions with Gemini AI
  const handleGenerateQuestions = async () => {
    setIsGenerating(true);
    setGenerateError(null);
    setGenerateSuccess(null);
    try {
      const newItems = await questionBankApi.generate({
        category: selectedCategory,
        difficulty: selectedDifficulty,
      });

      const count = newItems.length;
      setGenerateSuccess(`Successfully generated ${count} fresh question${count > 1 ? 's' : ''}!`);
      setTimeout(() => setGenerateSuccess(null), 5000);

      // Prepend the newly generated questions directly to the list
      setQuestions((prev) => {
        const existingIds = new Set(prev.map((q) => q.id));
        const uniqueNew = newItems.filter((q) => !existingIds.has(q.id));
        return [...uniqueNew, ...prev];
      });
    } catch (err: unknown) {
      console.error("Failed to generate questions:", err);
      setGenerateError(extractErrorMessage(err, "AI question generation failed. Please check your connection and try again."));
      setTimeout(() => setGenerateError(null), 6000);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div className="space-y-1">
        <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-electric-500/10 border border-electric-500/20 text-xs font-mono text-electric-400">
          <BookOpen className="w-3.5 h-3.5" />
          <span>Curated Question Repository</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-brandWhite">
          Technical & Behavioral Question Bank
        </h1>
        <p className="text-xs sm:text-sm text-coolGrey">
          Browse verified interview questions across 10 engineering domains with detailed sample answers.
        </p>
      </div>

      {/* Search and Filters Bar */}
      <div className="glow-card rounded-2xl p-5 space-y-4">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          {/* Search Bar */}
          <form onSubmit={handleSearchSubmit} className="relative w-full sm:w-96">
            <Search className="w-4 h-4 text-coolGrey absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search concepts, questions, or keywords..."
              className="w-full pl-10 pr-4 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors"
            />
          </form>

          {/* Difficulty and Favorites Quick Toggles */}
          <div className="flex items-center gap-3 w-full sm:w-auto justify-end">
            <select
              value={selectedDifficulty}
              onChange={(e) => setSelectedDifficulty(e.target.value)}
              className="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-brandWhite focus:outline-none focus:border-electric-500"
            >
              {DIFFICULTIES.map((diff) => (
                <option key={diff} value={diff}>Difficulty: {diff}</option>
              ))}
            </select>

            <button
              onClick={() => setFavoritesOnly(!favoritesOnly)}
              className={`px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-1.5 border transition-all ${
                favoritesOnly
                  ? 'bg-amber-500/20 text-amber-400 border-amber-500/40'
                  : 'bg-slate-950 text-coolGrey border-slate-800 hover:text-brandWhite'
              }`}
            >
              <Bookmark className={`w-3.5 h-3.5 ${favoritesOnly ? 'fill-current' : ''}`} />
              <span>Saved Only</span>
            </button>

            {/* Generate Questions Button */}
            <button
              onClick={handleGenerateQuestions}
              disabled={isGenerating}
              className="px-3.5 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-400 hover:to-violet-400 text-white shadow-glow transition-all disabled:opacity-60 disabled:cursor-not-allowed"
              title="Generate new unique questions with Gemini AI"
            >
              {isGenerating ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>Generating...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Generate Questions</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Dynamic Generation Feedback Alerts */}
        {generateSuccess && (
          <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
            <span>{generateSuccess}</span>
          </div>
        )}

        {generateError && (
          <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
            <X className="w-4 h-4 flex-shrink-0 cursor-pointer" onClick={() => setGenerateError(null)} />
            <span>{generateError}</span>
          </div>
        )}

        {/* Category Horizontal Pills */}
        <div className="flex items-center gap-2 overflow-x-auto pb-1 pt-2 scrollbar-none">
          {CATEGORIES.map((cat) => {
            const active = selectedCategory === cat;
            return (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-3 py-1 rounded-lg text-xs font-medium whitespace-nowrap transition-colors ${
                  active
                    ? 'bg-electric-500 text-white font-semibold'
                    : 'bg-slate-900 text-coolGrey hover:text-brandWhite border border-slate-800 hover:border-slate-700'
                }`}
              >
                {cat}
              </button>
            );
          })}
        </div>
      </div>

      {/* Questions Grid */}
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center text-coolGrey">
          <Loader2 className="w-8 h-8 text-electric-400 animate-spin mb-3" />
          <p className="text-sm font-medium">Loading question repository...</p>
        </div>
      ) : questions.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {questions.map((item) => (
            <div
              key={item.id}
              onClick={() => setActiveModalItem(item)}
              className="glow-card rounded-2xl p-5 border border-slate-800/80 hover:border-electric-500/40 cursor-pointer space-y-3 flex flex-col justify-between group transition-all"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-slate-900 text-electric-400 border border-electric-500/20">
                      {item.category}
                    </span>
                    <span className="text-[10px] font-mono text-coolGrey">
                      {item.difficulty}
                    </span>
                  </div>

                  <button
                    type="button"
                    onClick={(e) => handleToggleFavorite(e, item)}
                    className="p-1 rounded-lg text-coolGrey hover:text-amber-400 transition-colors"
                    title={item.is_favorited ? "Remove favorite" : "Bookmark question"}
                  >
                    <Bookmark className={`w-4 h-4 ${item.is_favorited ? 'fill-amber-400 text-amber-400' : ''}`} />
                  </button>
                </div>

                <h3 className="font-semibold text-sm text-brandWhite group-hover:text-electric-300 transition-colors">
                  {item.title}
                </h3>

                <p className="text-xs text-coolGrey line-clamp-2 leading-relaxed">
                  {item.question_text}
                </p>
              </div>

              {/* Bottom tag strip */}
              <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-coolGrey">
                <span className="font-mono truncate max-w-[200px]">
                  {item.key_concepts?.slice(0, 2).join(', ')}
                </span>
                <span className="text-electric-400 group-hover:underline font-medium">
                  View Answer & Details →
                </span>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="glow-card rounded-2xl p-12 text-center space-y-3">
          <p className="text-sm text-coolGrey">No questions found matching your filter criteria.</p>
          <button
            onClick={() => {
              setSelectedCategory('All');
              setSelectedDifficulty('All');
              setSearchTerm('');
              setFavoritesOnly(false);
            }}
            className="px-4 py-2 bg-slate-900 border border-slate-800 text-xs font-semibold rounded-xl text-electric-400 hover:border-slate-700"
          >
            Clear Filters
          </button>
        </div>
      )}

      {/* Question Detail Modal */}
      {activeModalItem && (
        <div className="fixed inset-0 z-50 bg-navy-950/80 backdrop-blur-md flex items-center justify-center p-4">
          <div className="glow-card rounded-3xl max-w-2xl w-full p-6 sm:p-8 space-y-6 max-h-[90vh] overflow-y-auto border border-electric-500/30">
            <div className="flex items-start justify-between pb-4 border-b border-slate-800 gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono uppercase px-2 py-0.5 rounded bg-electric-500/10 text-electric-400 border border-electric-500/20 font-semibold">
                    {activeModalItem.category}
                  </span>
                  <span className="text-xs font-mono text-coolGrey">
                    {activeModalItem.difficulty} Level
                  </span>
                </div>
                <h2 className="text-xl font-bold text-brandWhite pt-1">{activeModalItem.title}</h2>
              </div>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={(e) => handleToggleFavorite(e, activeModalItem)}
                  className="p-2 rounded-xl bg-slate-900 border border-slate-800 text-coolGrey hover:text-amber-400"
                >
                  <Bookmark className={`w-4 h-4 ${activeModalItem.is_favorited ? 'fill-amber-400 text-amber-400' : ''}`} />
                </button>
                <button
                  onClick={() => setActiveModalItem(null)}
                  className="p-2 rounded-xl bg-slate-900 border border-slate-800 text-coolGrey hover:text-brandWhite"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Question prompt */}
            <div className="space-y-1.5">
              <p className="text-[10px] font-mono uppercase text-coolGrey">Question Prompt</p>
              <p className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-sm font-medium text-brandWhite leading-relaxed">
                "{activeModalItem.question_text}"
              </p>
            </div>

            {/* Expected Key Concepts */}
            {activeModalItem.key_concepts && activeModalItem.key_concepts.length > 0 && (
              <div className="space-y-2">
                <p className="text-[10px] font-mono uppercase text-coolGrey">Expected Key Concepts</p>
                <div className="flex flex-wrap gap-2">
                  {activeModalItem.key_concepts.map((concept, idx) => (
                    <span
                      key={idx}
                      className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs font-mono text-violet-400"
                    >
                      ✓ {concept}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Sample Ideal Answer */}
            <div className="space-y-1.5">
              <p className="text-[10px] font-mono uppercase text-emerald-400 flex items-center gap-1.5">
                <Lightbulb className="w-3.5 h-3.5" />
                <span>Model Answer Breakdown</span>
              </p>
              <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-coolGrey leading-relaxed whitespace-pre-wrap">
                {activeModalItem.sample_answer}
              </div>
            </div>

            {/* Footer Action */}
            <div className="pt-4 border-t border-slate-800 flex items-center justify-between">
              <button
                onClick={() => setActiveModalItem(null)}
                className="px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-coolGrey hover:text-brandWhite"
              >
                Close
              </button>

              <button
                type="button"
                onClick={() => handlePracticeQuestion(activeModalItem)}
                disabled={isLaunchingPractice}
                className="px-6 py-2.5 rounded-xl text-xs font-bold bg-gradient-to-r from-electric-500 to-violet-500 text-white shadow-glow transition-all flex items-center gap-2 active:scale-95"
              >
                {isLaunchingPractice ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <>
                    <Play className="w-3.5 h-3.5 fill-current" />
                    <span>Practice in AI Mock Room</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default QuestionBankPage;
