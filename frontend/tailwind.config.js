/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      screens: {
        'xs': '360px',  // Mobile minimum
        'sm': '640px',
        'md': '768px',
        'lg': '1024px',
        'xl': '1280px', // Desktop target
        '2xl': '1536px',
      },
    },
  },
  plugins: [],
}
