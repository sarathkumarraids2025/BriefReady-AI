/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#070D1F',
          900: '#0B1430',
          800: '#121F46',
          700: '#1C2E5E',
        },
        electric: {
          500: '#2563EB',
          400: '#3B82F6',
        },
      },
      fontFamily: {
        sans: ['Inter', 'Noto Sans Tamil', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 8px 30px rgba(15, 23, 42, 0.06)',
        glow: '0 10px 40px rgba(37, 99, 235, 0.18)',
      },
    },
  },
  plugins: [],
};
