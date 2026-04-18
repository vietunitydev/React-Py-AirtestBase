import React from 'react';
import ReactDOM from 'react-dom/client';
import './App.css';

// ── Route: ?report=<encoded-path> OR /core/reports/...html → standalone ReportPage
//           everything else → full IDE App

// Ưu tiên 1: ?report=<path> param (từ ReportPage link)
// Ưu tiên 2: pathname dạng /core/reports/...html (từ link trong iframe navigate top)
let reportPath = new URLSearchParams(window.location.search).get('report');
if (!reportPath) {
  const pathname = window.location.pathname;
  if (pathname.startsWith('/core/reports/') && pathname.endsWith('.html')) {
    // Bỏ dấu / đầu để thành relative path: core/reports/...
    reportPath = pathname.slice(1);
  }
}

async function bootstrap() {
  const root = ReactDOM.createRoot(document.getElementById('root'));

  if (reportPath) {
    const { default: ReportPage } = await import('./components/ReportPage');
    root.render(<ReportPage reportPath={reportPath} />);
  } else {
    const { default: App } = await import('./App');
    root.render(
      <React.StrictMode>
        <App />
      </React.StrictMode>
    );
  }
}

bootstrap();
