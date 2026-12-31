import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

const buildYear = {
    name: 'build-year',
    transformIndexHtml: html => html.replace('%BUILD_YEAR%', `${new Date().getFullYear()}`),
};

export default defineConfig({
    base: './',
    plugins: [tailwindcss(), buildYear],
});
