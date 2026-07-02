/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        heading: ["Arial", "system-ui", "-apple-system", "sans-serif"],
        subheading: ["Arial", "Georgia", "serif"],
        body: [
          '"Source Sans Pro"',
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
      },
      fontWeight: {
        regular: "400",
        medium: "600",
        semibold: "600",
        bold: "700",
      },
      maxWidth: {
        "13xl": "128rem",
      },
      colors: {
        /**
         * Global clinical design system (exact hex):
         * Base #FFFFFF · Ink #2F353A · Accent #0057B7 · Border #E1E5E8
         */
        primary: {
          DEFAULT: "#ECEFF2",
          50: "#E3E7EB",
          100: "#D8DDE2",
          200: "#CDD3D9",
          surface: "#F3F5F7",
          ink: "#2F353A",
        },
        secondary: {
          DEFAULT: "#2F353A",
          50: "#ECEFF2",
          100: "#CDD3D9",
          200: "#B8BFC6",
          500: "#6B7280",
          600: "#5A6168",
          700: "#454B51",
          800: "#353A3F",
          900: "#2F353A",
          ink: "#FFFFFF",
        },
        accent: {
          DEFAULT: "#0057B7",
          200: "#B3D4F0",
          500: "#0057B7",
          600: "#004494",
          700: "#003372",
          ink: "#FFFFFF",
        },
        clinical: {
          base: "#F8F9FA",
          ink: "#2F353A",
          accent: "#0057B7",
          border: "#CDD3D9",
          muted: "#6B7280",
          "fluid-teal": "#00796B",
          "fluid-mint": "#B2DFDB",
          triage: {
            red: "#D32F2F",
            orange: "#F57C00",
            green: "#388E3C",
          },
        },
      },
      ringColor: {
        focus: "#0057B7",
        clinical: "#0057B7",
      },
    },
  },
  plugins: [],
};
