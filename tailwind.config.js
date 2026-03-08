/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["Outfit", "system-ui", "sans-serif"],
        sans: ["DM Sans", "system-ui", "sans-serif"],
      },
      colors: {
        background: "#0f0f12",
        foreground: "#fafafa",
        muted: {
          DEFAULT: "#71717a",
          foreground: "#a1a1aa",
        },
        primary: {
          DEFAULT: "#f97316",
          foreground: "#0f0f12",
        },
        border: "rgba(255,255,255,0.08)",
      },
      backgroundImage: {
        "gradient-warm": "linear-gradient(135deg, #f97316 0%, #fb923c 50%, #fdba74 100%)",
        "gradient-cool": "linear-gradient(135deg, #06b6d4 0%, #22d3ee 50%, #67e8f9 100%)",
        "gradient-text": "linear-gradient(135deg, #f97316 0%, #fb923c 100%)",
      },
      boxShadow: {
        glass: "0 8px 32px rgba(0,0,0,0.2), inset 0 1px 0 rgba(255,255,255,0.05)",
      },
      animation: {
        "pulse-slow": "pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
    },
  },
  plugins: [],
};
