import type { Config } from "tailwindcss"
const config: Config = {
  darkMode: ["class"],
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: { colors: {
    background: "hsl(222 47% 6%)", foreground: "hsl(210 40% 98%)",
    card: "hsl(222 47% 8%)", "card-foreground": "hsl(210 40% 98%)",
    primary: "hsl(217 91% 60%)", "primary-foreground": "hsl(222 47% 6%)",
    secondary: "hsl(217 33% 17%)", "secondary-foreground": "hsl(210 40% 98%)",
    muted: "hsl(217 33% 17%)", "muted-foreground": "hsl(215 20% 65%)",
    accent: "hsl(217 91% 60%)", "accent-foreground": "hsl(222 47% 6%)",
    destructive: "hsl(0 63% 31%)", border: "hsl(217 33% 17%)",
    input: "hsl(217 33% 17%)", ring: "hsl(217 91% 60%)",
    chart: { "1": "hsl(217 91% 60%)", "2": "hsl(142 71% 45%)", "3": "hsl(38 92% 50%)", "4": "hsl(0 84% 60%)", "5": "hsl(280 65% 60%)" }
  }, borderRadius: { lg: "0.75rem", md: "calc(0.75rem - 2px)", sm: "calc(0.75rem - 4px)" } } },
  plugins: [require("tailwindcss-animate")],
}
export default config
