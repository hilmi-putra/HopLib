import './style.css';

export const metadata = {
  title: 'HopLib — Perpustakaan Digital',
  icons: {icon: {url: '/hoplib.svg', type: 'image/svg+xml', sizes: 'any'}}
};
export default function Layout({children}) {
  return <html lang="id"><body>{children}</body></html>;
}
