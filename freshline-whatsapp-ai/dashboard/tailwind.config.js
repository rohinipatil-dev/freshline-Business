/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0c1f1a",
          900: "#122e26",
          800: "#1a3f35",
          700: "#245447",
          600: "#2f6b5a",
        },
        leaf: {
          400: "#6fbf8a",
          500: "#3d9a63",
          600: "#2d7a4d",
        },
        sand: {
          50: "#f7f5f0",
          100: "#efebe3",
          200: "#ddd5c6",
        },
        coral: {
          500: "#c45c3e",
          600: "#a84830",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "Georgia", "serif"],
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
