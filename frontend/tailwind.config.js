/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      colors: {
        primary: {
          50: "#eff6ff",
          100: "#dbeafe",
          200: "#bfdbfe",
          300: "#93c5fd",
          400: "#60a5fa",
          500: "#3b82f6",
          600: "#2563eb",
          700: "#1d4ed8",
          800: "#1e40af",
          900: "#1e3a8a",
        },
        chat: {
          canvas: "#f9fafb",
          sidebar: "#ffffff",
          "sidebar-hover": "#f3f4f6",
          outgoing: "#dbeafe",
          "outgoing-text": "#111827",
          incoming: "#ffffff",
          accent: "#2563eb",
          "accent-hover": "#1d4ed8",
          "accent-muted": "#dbeafe",
          header: "#f3f4f6",
          meta: "#6b7280",
          warn: "#fff8e1",
        },
      },
      boxShadow: {
        bubble: "0 1px 2px rgba(0, 0, 0, 0.08)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(6px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.22s ease-out",
      },
    },
  },
  plugins: [],
};