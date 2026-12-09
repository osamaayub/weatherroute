import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        configure(proxy) {
          proxy.on("error", (error) => {
            console.error(
              "Django API proxy failed. Start the backend with `python manage.py runserver 127.0.0.1:8000`.",
              error.message,
            );
          });
        },
      },
    },
  },
});
