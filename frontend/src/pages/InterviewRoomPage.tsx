import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { interviewApi } from '../services/api';
import { extractErrorMessage } from '../utils/error';
import { Interview, Question, Feedback } from '../types';
import AudioWaveform from '../components/AudioWaveform';
import ScoreGauge from '../components/ScoreGauge';
import {
  Mic,
  MicOff,
  Send,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  ArrowRight,
  LogOut,
  Sparkles,
  HelpCircle,
  Volume2,
  RefreshCw,
  Loader2,
  ChevronRight,
  Check
} from 'lucide-react';

export const InterviewRoomPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [interview, setInterview] = useState<Interview | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<Question | null>(null);
  const [answerText, setAnswerText] = useState('');
  const [loading, setLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Real-time evaluation feedback for the just-answered question
  const [latestFeedback, setLatestFeedback] = useState<Feedback | null>(null);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showExitConfirm, setShowExitConfirm] = useState(false);

  // Voice recognition states
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);
  const recognitionRef = useRef<any>(null);
  const [audioStartTime, setAudioStartTime] = useState<number | null>(null);
  const [audioDuration, setAudioDuration] = useState<number>(0);

  // Timers
  const [sessionSeconds, setSessionSeconds] = useState(0);
  const [questionSeconds, setQuestionSeconds] = useState(0);

  // Load interview details
  const fetchInterview = async () => {
    if (!id) return;
    try {
      setLoading(true);
      const data = await interviewApi.getDetail(id);
      setInterview(data);

      if (data.status === 'completed') {
        navigate(`/interview/${id}/report`, { replace: true });
        return;
      }

      // Find current unanswered question
      const unanswered = data.questions?.find((q) => !q.answer);
      if (unanswered) {
        setCurrentQuestion(unanswered);
        // Load any saved draft for this question
        const savedDraft = localStorage.getItem(`draft_${id}_${unanswered.id}`);
        if (savedDraft) {
          setAnswerText(savedDraft);
        } else {
          setAnswerText('');
        }
      } else if (data.questions && data.questions.length > 0) {
        // Last answered
        setCurrentQuestion(data.questions[data.questions.length - 1]);
      }
    } catch (err: unknown) {
      console.error('Failed to load interview room:', err);
      setError(extractErrorMessage(err, 'Failed to load interview session.'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInterview();
  }, [id]);

  // Session elapsed timer
  useEffect(() => {
    const timer = setInterval(() => {
      setSessionSeconds((prev) => prev + 1);
      setQuestionSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // Autosave draft
  useEffect(() => {
    if (id && currentQuestion && answerText) {
      localStorage.setItem(`draft_${id}_${currentQuestion.id}`, answerText);
    }
  }, [id, currentQuestion, answerText]);

  // Initialize Web Speech API for voice mode
  useEffect(() => {
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setSpeechSupported(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onresult = (event: any) => {
      let interimTranscript = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript + ' ';
        } else {
          interimTranscript += transcript;
        }
      }

      if (finalTranscript) {
        setAnswerText((prev) => (prev ? `${prev.trim()} ${finalTranscript.trim()}` : finalTranscript.trim()));
      }
    };

    recognition.onerror = (event: any) => {
      console.warn('Speech recognition error:', event.error);
      if (event.error === 'not-allowed') {
        setError('Microphone access denied. Please enable microphone permissions or use text mode.');
      }
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;

    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch (e) {}
      }
    };
  }, []);

  const toggleListening = () => {
    if (!speechSupported) {
      setError('Web Speech API is not supported in this browser. Please use text mode.');
      return;
    }

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
      if (audioStartTime) {
        setAudioDuration((Date.now() - audioStartTime) / 1000);
      }
    } else {
      try {
        setError(null);
        recognitionRef.current?.start();
        setIsListening(true);
        setAudioStartTime(Date.now());
      } catch (e) {
        console.error('Error starting recognition:', e);
      }
    }
  };

  // Text to speech for reading question aloud
  const handleSpeakQuestion = () => {
    if (!currentQuestion || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(currentQuestion.question_text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    window.speechSynthesis.speak(utterance);
  };

  // Submit Answer
  const handleSubmitAnswer = async () => {
    if (!id || !currentQuestion) return;
    if (!answerText.trim()) {
      setError('Please provide an answer before submitting.');
      return;
    }

    if (isListening) {
      toggleListening();
    }

    setIsSubmitting(true);
    setError(null);

    try {
      const response = await interviewApi.submitAnswer(id, currentQuestion.id, {
        answer_text: answerText.trim(),
        audio_duration_seconds: audioDuration > 0 ? audioDuration : undefined,
      });

      // Clear draft
      localStorage.removeItem(`draft_${id}_${currentQuestion.id}`);

      setLatestFeedback(response.feedback);
      setShowFeedbackModal(true);

      // Check if session completed
      if (response.is_completed) {
        // Will navigate when user clicks "View Final Report"
      }
    } catch (err: unknown) {
      console.error('Answer submission failed:', err);
      setError(extractErrorMessage(err, 'Failed to evaluate answer. Please try again.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleProceedToNext = () => {
    setShowFeedbackModal(false);
    setLatestFeedback(null);
    setAnswerText('');
    setQuestionSeconds(0);
    setAudioDuration(0);
    fetchInterview();
  };

  const handleFinishAndShowReport = () => {
    if (!id) return;
    navigate(`/interview/${id}/report`);
  };

  const formatTimer = (totalSecs: number) => {
    const mins = Math.floor(totalSecs / 60);
    const secs = totalSecs % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  if (loading) {
    return (
      <div className="min-h-[80vh] flex flex-col items-center justify-center text-coolGrey">
        <Loader2 className="w-8 h-8 text-electric-400 animate-spin mb-3" />
        <p className="text-sm font-medium">Connecting to AI Interview Room...</p>
      </div>
    );
  }

  if (!interview || !currentQuestion) {
    return (
      <div className="max-w-xl mx-auto py-20 text-center space-y-4">
        <p className="text-base text-coolGrey">Interview session not found or already finished.</p>
        <button
          onClick={() => navigate('/dashboard')}
          className="px-4 py-2 bg-slate-800 text-white rounded-xl text-xs font-semibold"
        >
          Return to Dashboard
        </button>
      </div>
    );
  }

  const currentNumber = currentQuestion.sequence_order || (interview.current_question_index + 1);
  const totalNumber = interview.total_questions;
  const progressPercent = Math.min(100, Math.round((currentNumber / totalNumber) * 100));

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
      {/* Top Session Status Bar */}
      <div className="glow-card rounded-2xl px-6 py-4 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-electric-500/10 border border-electric-500/30 flex items-center justify-center text-electric-400">
            <Sparkles className="w-4 h-4" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-brandWhite">{interview.job_role}</h2>
            <p className="text-xs text-coolGrey">
              {interview.interview_type} Round • {interview.difficulty} Level • {interview.mode} Mode
            </p>
          </div>
        </div>

        {/* Center Progress Bar */}
        <div className="w-full sm:w-64 space-y-1.5">
          <div className="flex items-center justify-between text-[11px] font-mono text-coolGrey">
            <span>Question {currentNumber} of {totalNumber}</span>
            <span className="text-electric-400">{progressPercent}%</span>
          </div>
          <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-electric-500 to-violet-500 transition-all duration-300"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>

        {/* Timers & Exit */}
        <div className="flex items-center gap-4 text-xs font-mono">
          <div className="flex items-center gap-1.5 text-coolGrey bg-slate-900 px-3 py-1.5 rounded-lg border border-slate-800">
            <Clock className="w-3.5 h-3.5 text-electric-400" />
            <span>{formatTimer(sessionSeconds)}</span>
          </div>

          <button
            onClick={() => setShowExitConfirm(true)}
            className="p-2 rounded-lg text-coolGrey hover:text-red-400 hover:bg-red-500/10 transition-colors"
            title="Leave Interview"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-xs text-red-400 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-xs font-bold underline ml-3">
            Dismiss
          </button>
        </div>
      )}

      {/* Main Interview Stage */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: AI Question Card */}
        <div className="lg:col-span-5 space-y-6">
          <div className="glow-card rounded-2xl p-6 space-y-4 border border-electric-500/20 relative">
            <div className="flex items-center justify-between">
              <span className="px-2.5 py-1 rounded-full bg-electric-500/10 border border-electric-500/20 text-xs font-mono text-electric-400 font-semibold">
                Question {currentNumber}
              </span>
              <span className="text-[11px] font-mono text-coolGrey uppercase px-2 py-0.5 rounded bg-slate-800">
                {currentQuestion.category}
              </span>
            </div>

            <h3 className="text-lg sm:text-xl font-semibold text-brandWhite leading-relaxed">
              "{currentQuestion.question_text}"
            </h3>

            <div className="pt-2 flex items-center justify-between border-t border-slate-800">
              <button
                onClick={handleSpeakQuestion}
                className="inline-flex items-center gap-1.5 text-xs text-coolGrey hover:text-brandWhite transition-colors font-medium"
              >
                <Volume2 className="w-4 h-4 text-violet-400" />
                <span>Read Aloud</span>
              </button>

              <span className="text-[11px] font-mono text-coolGrey">
                Question time: {formatTimer(questionSeconds)}
              </span>
            </div>
          </div>

          {/* Mode Guidance & Voice Visualizer */}
          {interview.mode === 'Voice' ? (
            <div className="glow-card rounded-2xl p-6 space-y-4 text-center">
              <div className="space-y-1">
                <h4 className="text-sm font-semibold text-brandWhite">Speech Interaction Active</h4>
                <p className="text-xs text-coolGrey">
                  Click the microphone to toggle recording. You can freely edit the transcript before submitting.
                </p>
              </div>

              {!speechSupported && (
                <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-xs text-amber-400 text-left">
                  Web Speech API is not supported in this browser. Text input remains fully active as a fallback.
                </div>
              )}

              <AudioWaveform isListening={isListening} />

              <div className="pt-2">
                <button
                  type="button"
                  onClick={toggleListening}
                  className={`w-14 h-14 rounded-full flex items-center justify-center mx-auto transition-all shadow-glow ${
                    isListening
                      ? 'bg-red-500 hover:bg-red-600 text-white animate-pulse'
                      : 'bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white'
                  }`}
                >
                  {isListening ? <MicOff className="w-6 h-6" /> : <Mic className="w-6 h-6" />}
                </button>
                <p className="text-[11px] font-mono text-coolGrey mt-2">
                  {isListening ? 'Click to pause recording' : 'Click to speak answer'}
                </p>
              </div>
            </div>
          ) : (
            <div className="glow-card rounded-2xl p-5 space-y-2 text-xs text-coolGrey">
              <div className="flex items-center gap-2 text-brandWhite font-semibold">
                <Lightbulb className="w-4 h-4 text-electric-400" />
                <span>Interviewer Tip</span>
              </div>
              <p className="leading-relaxed">
                Structure your answer clearly: state the direct core concept, describe its internal working mechanism, and highlight real-world production trade-offs.
              </p>
            </div>
          )}
        </div>

        {/* Right Column: Answer Editor & Submit */}
        <div className="lg:col-span-7 flex flex-col space-y-4">
          <div className="glow-card rounded-2xl p-6 flex-1 flex flex-col space-y-4">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-brandWhite">
                {interview.mode === 'Voice' ? 'Recognized Transcript (Editable)' : 'Your Response'}
              </span>
              <div className="flex items-center gap-3 text-coolGrey font-mono text-[11px]">
                <span>{answerText.trim() ? answerText.trim().split(/\s+/).length : 0} words</span>
                <span>•</span>
                <span>{answerText.length} chars</span>
              </div>
            </div>

            <textarea
              value={answerText}
              onChange={(e) => setAnswerText(e.target.value)}
              placeholder={
                interview.mode === 'Voice'
                  ? 'Speak or type your answer here... Transcript updates live.'
                  : 'Type your answer here in detail. Mention architecture, edge cases, and best practices...'
              }
              rows={12}
              className="w-full flex-1 p-4 rounded-xl bg-slate-950 border border-slate-800 text-sm text-brandWhite placeholder-slate-600 focus:outline-none focus:border-electric-500 transition-colors resize-none leading-relaxed font-sans"
            />

            <div className="flex items-center justify-between pt-2">
              <span className="text-[11px] text-coolGrey flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                <span>Draft autosaved</span>
              </span>

              <button
                type="button"
                onClick={handleSubmitAnswer}
                disabled={isSubmitting || !answerText.trim()}
                className="px-6 py-2.5 rounded-xl font-bold text-xs bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow transition-all flex items-center gap-2 disabled:opacity-50 active:scale-95"
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    <span>Gemini is evaluating...</span>
                  </>
                ) : (
                  <>
                    <span>Submit Answer</span>
                    <Send className="w-3.5 h-3.5" />
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Real-time Answer Feedback Modal / Step */}
      {showFeedbackModal && latestFeedback && (
        <div className="fixed inset-0 z-50 bg-navy-950/80 backdrop-blur-md flex items-center justify-center p-4">
          <div className="glow-card rounded-3xl max-w-2xl w-full p-6 sm:p-8 space-y-6 max-h-[90vh] overflow-y-auto border border-electric-500/30">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-electric-500/10 border border-electric-500/30 flex items-center justify-center text-electric-400">
                  <Sparkles className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-brandWhite">AI Evaluation Result</h3>
                  <p className="text-xs text-coolGrey">Question {currentNumber} of {totalNumber}</p>
                </div>
              </div>
              <div className="text-right">
                <span className="text-2xl font-black text-electric-400">
                  {Math.round(latestFeedback.overall_score)}%
                </span>
                <p className="text-[10px] font-mono uppercase text-coolGrey">Question Score</p>
              </div>
            </div>

            {/* Granular Dimension Ratings */}
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 text-center">
              {[
                { label: 'Technical', score: latestFeedback.technical_score },
                { label: 'Comm', score: latestFeedback.communication_score },
                { label: 'Relevance', score: latestFeedback.relevance_score },
                { label: 'Complete', score: latestFeedback.completeness_score },
                { label: 'Problem Solv', score: latestFeedback.problem_solving_score },
              ].map((dim, i) => (
                <div key={i} className="p-2 rounded-xl bg-slate-900 border border-slate-800">
                  <p className="text-[10px] text-coolGrey font-mono uppercase">{dim.label}</p>
                  <p className="text-sm font-bold text-brandWhite mt-0.5">{Math.round(dim.score)}%</p>
                </div>
              ))}
            </div>

            {/* Strengths & Missing Concepts */}
            <div className="space-y-4 text-xs">
              {latestFeedback.strengths && latestFeedback.strengths.length > 0 && (
                <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 space-y-1.5">
                  <p className="font-semibold text-emerald-400 flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Identified Strengths</span>
                  </p>
                  <ul className="list-disc list-inside space-y-1 text-brandWhite">
                    {latestFeedback.strengths.map((str, idx) => (
                      <li key={idx}>{str}</li>
                    ))}
                  </ul>
                </div>
              )}

              {latestFeedback.missing_concepts && latestFeedback.missing_concepts.length > 0 && (
                <div className="p-3.5 rounded-xl bg-amber-500/10 border border-amber-500/30 space-y-1.5">
                  <p className="font-semibold text-amber-400 flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>Missing Concepts & Gaps</span>
                  </p>
                  <ul className="list-disc list-inside space-y-1 text-brandWhite">
                    {latestFeedback.missing_concepts.map((concept, idx) => (
                      <li key={idx}>{concept}</li>
                    ))}
                  </ul>
                </div>
              )}

              {latestFeedback.sample_answer && (
                <div className="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-1.5">
                  <p className="font-semibold text-violet-400 flex items-center gap-1.5">
                    <Lightbulb className="w-3.5 h-3.5" />
                    <span>Exemplary Senior-Level Answer</span>
                  </p>
                  <p className="text-coolGrey leading-relaxed italic">
                    "{latestFeedback.sample_answer}"
                  </p>
                </div>
              )}
            </div>

            {/* Modal Navigation */}
            <div className="pt-4 border-t border-slate-800 flex items-center justify-end">
              {currentNumber >= totalNumber ? (
                <button
                  type="button"
                  onClick={handleFinishAndShowReport}
                  className="px-6 py-3 rounded-xl font-bold text-xs bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600 text-white shadow-glow transition-all flex items-center gap-2"
                >
                  <span>Generate Final Performance Report</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleProceedToNext}
                  className="px-6 py-3 rounded-xl font-bold text-xs bg-gradient-to-r from-electric-500 to-violet-500 hover:from-electric-600 hover:to-violet-600 text-white shadow-glow transition-all flex items-center gap-2"
                >
                  <span>Proceed to Adaptive Question {currentNumber + 1}</span>
                  <ChevronRight className="w-4 h-4" />
                </button>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Exit Confirmation Modal */}
      {showExitConfirm && (
        <div className="fixed inset-0 z-50 bg-navy-950/80 backdrop-blur-md flex items-center justify-center p-4">
          <div className="glow-card rounded-2xl max-w-sm w-full p-6 space-y-4 border border-slate-800 text-center">
            <h3 className="text-base font-bold text-brandWhite">Leave Interview Session?</h3>
            <p className="text-xs text-coolGrey">
              Your answered questions and scores have been securely saved to the database. You can resume this session anytime from your dashboard.
            </p>
            <div className="flex items-center justify-center gap-3 pt-2">
              <button
                onClick={() => setShowExitConfirm(false)}
                className="px-4 py-2 rounded-xl text-xs font-medium text-coolGrey hover:text-brandWhite bg-slate-900 border border-slate-800"
              >
                Stay & Continue
              </button>
              <button
                onClick={() => navigate('/dashboard')}
                className="px-4 py-2 rounded-xl text-xs font-semibold text-white bg-red-500 hover:bg-red-600"
              >
                Exit to Dashboard
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default InterviewRoomPage;
