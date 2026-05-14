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
      colors: {
        // 60-30-10 palette (values are WCAG-AA compatible against their pair)
        // 60% — dominant primary: page background + broad surfaces
        primary: {
          DEFAULT: "#F7F5F1",
          50: "#FBFAF7",
          100: "#F7F5F1",
          200: "#EDE9E2",
          surface: "#FFFFFF",
          ink: "#1F2937", // body copy on primary surfaces (contrast ≥ 7:1)
        },
        // 30% — secondary: cards, nav chrome, side panels
        secondary: {
          DEFAULT: "#1F2937",
          50: "#F3F4F6",
          100: "#E5E7EB",
          500: "#4B5563",
          700: "#1F2937",
          900: "#111827",
          ink: "#F9FAFB", // text on dark secondary surfaces (contrast ≥ 12:1)
        },
        // 10% — accent: CTAs, focus rings, highlights
        accent: {
          DEFAULT: "#B08545",
          500: "#B08545",
          600: "#8E6A34",
          700: "#6F5326",
          ink: "#FFFFFF",
        },
      },
      ringColor: {
        focus: "#B08545",
      },
    },
  },
  plugins: [],
};
