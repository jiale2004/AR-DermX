/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        heading: [
          "Inter",
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
        subheading: [
          "Inter",
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
        body: [
          "Inter",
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
        figma: {
          navy: "#1A2B5E",
          "bg-start": "#0B1020",
          "bg-end": "#0F766E",
          cyan: "#00B4D8",
          lavender: "#A5B4FC",
          sky: "#E0F2FE",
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
      boxShadow: {
        figma: "0 12px 28px 0 rgb(0 0 0 / 0.15)",
        "figma-sm": "0 8px 18px 0 rgb(0 0 0 / 0.15)",
        "figma-btn": "0 10px 22px 0 rgb(0 0 0 / 0.15)",
      },
    },
  },
  plugins: [],
};
