/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#0B1020',
          900: '#0e152a',
          800: '#141e3a',
        },
        slate: {
          900: '#151C2E',
          850: '#182136',
          800: '#1e2942',
          700: '#283756',
        },
        electric: {
          300: '#9cb0ff',
          400: '#829bff',
          500: '#7189FF',
          600: '#546fe6',
        },
        violet: {
          300: '#c0b5ff',
          400: '#ad9fff',
          500: '#9B8CFF',
          600: '#8170e6',
        },
        brandWhite: '#F5F6FA',
        coolGrey: '#A0A8BA',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      boxShadow: {
        'glow': '0 0 35px -5px rgba(113, 137, 255, 0.25)',
        'glow-lg': '0 0 50px -5px rgba(155, 140, 255, 0.35)',
      },
      animation: {
        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        }
      }
    },
  },
  plugins: [],
}
