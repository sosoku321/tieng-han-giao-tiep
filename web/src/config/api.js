// Dán link Web App URL từ Google Apps Script (xem backend/SETUP_GOOGLE_SHEET.md)
// Hoặc truyền qua biến môi trường VITE_API_URL khi build trên GitHub Actions.
export const API_URL = import.meta.env.VITE_API_URL || 'https://script.google.com/macros/s/AKfycbx9gxVVBtjo8ct8zoAh__C-0yRR1fmYaI41WZJ0wWyLgEGj2jJBQpkJA2gizYpR0eAl/exec';
