import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:3001',
      '/reports': 'http://localhost:3001',
      '/logs': 'http://localhost:3001',
      // Airtest report assets — absolute paths like /Library/Frameworks/.../airtest/report/css/
      '/Library': 'http://localhost:3001',
      // Screenshot/template images — absolute paths like /Users/sakai/.../logs/xxx.jpg
      '/Users': 'http://localhost:3001',
      '/ws': {
        target: 'ws://localhost:3001',
        ws: true,
      },
    },
  },
});

