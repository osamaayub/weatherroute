import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        route: {
          night: "#0b1720",
          surface: "#111f29",
          panel: "#14232d",
          teal: "#27c5a5",
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
