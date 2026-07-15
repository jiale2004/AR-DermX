import { Link } from "react-router-dom";

export default function AppFooter({ compact = false, landing = false }) {
  return (
    <footer className="site-footer-dark">
      <div
        className={
          "mx-auto flex w-full max-w-[94.5rem] flex-col gap-4 px-4 md:flex-row md:items-center md:justify-between md:px-12 " +
          (landing ? "h-[72px] items-center py-0" : compact ? "py-5" : "py-8")
        }
      >
        <div>
          <Link
            to="/"
            className="font-heading text-base font-bold text-white transition hover:text-figma-sky"
          >
            AR-DermX
          </Link>
          <p className="mt-1 max-w-2xl font-body text-xs text-gray-400">
            Screening aid only. Always seek professional medical advice.
          </p>
        </div>

        <nav
          aria-label="Footer"
          className="flex flex-wrap items-center gap-2"
        >
          <Link to="/" className="btn-figma-secondary min-h-8 px-3 py-1.5 text-xs">
            Home
          </Link>
          <Link
            to="/account"
            className="btn-figma-secondary min-h-8 px-3 py-1.5 text-xs"
          >
            My results
          </Link>
          <Link
            to="/admin"
            className="btn-figma-secondary min-h-8 px-3 py-1.5 text-xs"
          >
            Admin
          </Link>
        </nav>
      </div>
    </footer>
  );
}
