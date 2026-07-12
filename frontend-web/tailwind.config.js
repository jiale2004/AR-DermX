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
          DEFAULT: "#F0F4F8",
          50: "#F7FAFC",
          100: "#EEF4FA",
          200: "#D9E2EC",
          surface: "#FFFFFF",
          ink: "#0A2947",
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
          DEFAULT: "#4274D9",
          200: "#C8D7F5",
          500: "#4274D9",
          600: "#3563BE",
          700: "#294F99",
          ink: "#FFFFFF",
        },
        figma: {
          navy: "#0A2947",
          "bg-start": "#F7FAFC",
          "bg-end": "#EAF1FB",
          cyan: "#4274D9",
          lavender: "#64748B",
          border: "#D9E2EC",
          sky: "#EEF4FF",
        },
        clinical: {
          base: "#F0F4F8",
          ink: "#0A2947",
          accent: "#4274D9",
          border: "#D9E2EC",
          muted: "#64748B",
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
        focus: "#4274D9",
        clinical: "#4274D9",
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
