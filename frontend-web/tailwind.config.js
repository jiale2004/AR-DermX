/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        /** Header and display text — Roboto for application chrome and titles */
        heading: ["Arial", "system-ui", "-apple-system", "sans-serif"],
        /** Readable serif — section / card titles */
        subheading: ["Arial", "Georgia", "serif"],
        /** UI body — Source Sans Pro (Google Fonts: weights 400 / 600 / 700) */
        body: [
          '"Source Sans Pro"',
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
      },
      fontWeight: {
        regular: "400",
        /** No 500 from Google-hosted Source Sans Pro; semibold matches UI “medium” */
        medium: "600",
        semibold: "600",
        bold: "700",
      },
      maxWidth: {
        "13xl": "128rem",
      },
      colors: {
        /**
         * Brand palette (exact hex):
         * 1. #E4E0E1 — dominant surfaces / page wash
         * 2. #D6C0B3 — secondary panels, borders, warm neutrals
         * 3. #AB886D — accent / CTAs / focus
         * 4. #493628 — dark UI chrome + primary body ink on light surfaces
         */
        primary: {
          DEFAULT: "#E4E0E1",
          50: "#F2F0F1",
          100: "#EBE8E9",
          200: "#DDD8DA",
          surface: "#FAFAFA",
          ink: "#493628",
        },
        secondary: {
          DEFAULT: "#493628",
          50: "#F5F1EE",
          100: "#E8E2DE",
          200: "#D6C0B3",
          300: "#C9B6A9",
          500: "#8B786C",
          600: "#6E5E54",
          700: "#5A4A42",
          800: "#513F36",
          900: "#493628",
          ink: "#F5F2F0",
        },
        accent: {
          DEFAULT: "#AB886D",
          200: "#D4BCAE",
          500: "#AB886D",
          600: "#957359",
          700: "#7F614E",
          ink: "#FFFFFF",
        },
      },
      ringColor: {
        focus: "#AB886D",
      },
    },
  },
  plugins: [],
};
