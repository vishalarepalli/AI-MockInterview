import React from 'react';

interface AudioWaveformProps {
  isListening: boolean;
  intensity?: number;
}

export const AudioWaveform: React.FC<AudioWaveformProps> = ({ isListening }) => {
  return (
    <div className="flex items-center justify-center gap-1.5 h-12 px-4 py-2 rounded-xl bg-slate-900/80 border border-slate-800">
      {[16, 28, 44, 20, 36, 48, 24, 40, 18, 32, 46, 22].map((height, idx) => (
        <span
          key={idx}
          className={`w-1 rounded-full transition-all duration-150 ${
            isListening
              ? 'bg-gradient-to-t from-electric-500 to-violet-400'
              : 'bg-slate-700'
          }`}
          style={{
            height: isListening
              ? `${Math.max(8, Math.sin((idx + Date.now() / 200)) * height + 14)}px`
              : '8px',
            animation: isListening ? `pulse 1.${(idx % 4) + 2}s ease-in-out infinite` : 'none',
          }}
        />
      ))}
      <span className="ml-2 text-xs font-mono font-medium text-electric-400">
        {isListening ? 'Listening...' : 'Microphone Ready'}
      </span>
    </div>
  );
};

export default AudioWaveform;
