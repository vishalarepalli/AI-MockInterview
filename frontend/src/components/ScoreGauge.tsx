import React from 'react';

interface ScoreGaugeProps {
  score: number;
  size?: number;
  label?: string;
  showGrade?: boolean;
}

export const ScoreGauge: React.FC<ScoreGaugeProps> = ({
  score,
  size = 140,
  label = "Overall Score",
  showGrade = true
}) => {
  const strokeWidth = 10;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const normalizedScore = Math.max(0, Math.min(100, score));
  const strokeDashoffset = circumference - (normalizedScore / 100) * circumference;

  let strokeColor = "#7189FF";
  let grade = "C";
  if (normalizedScore >= 85) {
    strokeColor = "#34d399"; // emerald
    grade = "A";
  } else if (normalizedScore >= 70) {
    strokeColor = "#7189FF"; // electric
    grade = "B";
  } else if (normalizedScore >= 50) {
    strokeColor = "#fbbf24"; // amber
    grade = "C";
  } else {
    strokeColor = "#f87171"; // red
    grade = "Needs Practice";
  }

  return (
    <div className="flex flex-col items-center justify-center">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="transform -rotate-90">
          {/* Background Track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="#1b243b"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          {/* Animated Progress Track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={strokeColor}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            fill="transparent"
            className="transition-all duration-1000 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-extrabold tracking-tight text-brandWhite">
            {Math.round(normalizedScore)}%
          </span>
          {showGrade && (
            <span className="text-[11px] font-mono uppercase tracking-wider text-coolGrey">
              Tier {grade}
            </span>
          )}
        </div>
      </div>
      {label && <p className="mt-2 text-xs font-medium text-coolGrey">{label}</p>}
    </div>
  );
};

export default ScoreGauge;
