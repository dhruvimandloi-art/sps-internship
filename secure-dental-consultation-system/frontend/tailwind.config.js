/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        heading: ["Space Grotesk", "sans-serif"],
        body: ["Manrope", "sans-serif"],
      },
      colors: {
        clinic: {
          50: "#eefbf8",
          100: "#d6f5ee",
          200: "#aee9dd",
          300: "#7ad7c5",
          400: "#4cc2ac",
          500: "#23a892",
          600: "#188677",
          700: "#156b61",
          800: "#15554f",
          900: "#154743"
        }
      },
      boxShadow: {
        glow: "0 15px 45px -20px rgba(35, 168, 146, 0.65)",
      },
      keyframes: {
        rise: {
          "0%": { opacity: 0, transform: "translateY(14px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
      },
      animation: {
        rise: "rise 0.45s ease-out forwards",
      },
    },
  },
  plugins: [],
};
