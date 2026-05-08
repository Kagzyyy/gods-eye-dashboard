/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: '#020914',
          secondary: '#060f1e',
          card: 'rgba(6, 15, 30, 0.85)',
        },
        neon: {
          cyan: '#00e5ff',
          green: '#00ff88',
          orange: '#ff8c00',
          red: '#ff2d55',
          purple: '#bf5af2',
          yellow: '#ffd60a',
          blue: '#0a84ff',
        },
        category: {
          monetary: '#0a84ff',
          energy: '#ff8c00',
          geopolitical: '#ff2d55',
          trade: '#ffd60a',
          inflation: '#bf5af2',
          markets: '#00ff88',
        },
      },
      fontFamily: {
        mono: ['"JetBrains Mono"', '"Fira Code"', 'monospace'],
        sans: ['"Inter"', 'system-ui', 'sans-serif'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'scan': 'scan 8s linear infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        glow: {
          '0%': { textShadow: '0 0 4px currentColor, 0 0 8px currentColor' },
          '100%': { textShadow: '0 0 8px currentColor, 0 0 20px currentColor, 0 0 40px currentColor' },
        },
        scan: {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100vh)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-8px)' },
        },
      },
      backdropBlur: {
        xs: '2px',
      },
    },
  },
  plugins: [],
}
