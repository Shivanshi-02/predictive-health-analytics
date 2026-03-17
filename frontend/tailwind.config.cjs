/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#f0f7ff",
          100: "#e0f0ff",
          500: "#2f7fe6",
          600: "#1e6ad1"
        },
        accent: {
          100: "#e7f9f3",
          500: "#16a085"
        }
      }
    }
  },
  plugins: []
};

