import { Link } from "react-router-dom";

export default function AppFooter({ compact = false }) {
  return (
    <footer className="border-t border-secondary-100 bg-primary-surface">
      <div
        className={
          "mx-auto flex max-w-7xl flex-col gap-4 px-4 md:flex-row md:items-center md:justify-between md:px-8 " +
          (compact ? "py-5" : "py-8")
        }
      >
        <div>
          <Link
            to="/"
            className="font-heading text-lg text-secondary-900 transition hover:text-accent-700"
          >
            AR-DermX
          </Link>
          <p className="mt-1 max-w-2xl font-body text-sm text-secondary-500">
            AR-DermX may make mistakes. Always seek professional medical advice. Use at your own risk.
          </p>
        </div>

        <nav
          aria-label="Footer"
          className="flex flex-wrap gap-x-4 gap-y-2 font-body text-sm text-secondary-600"
        >
          <Link to="/" className="transition hover:text-accent-700">
            Home
          </Link>
          <Link to="/account" className="transition hover:text-accent-700">
            My results
          </Link>
          <Link to="/admin" className="transition hover:text-accent-700">
            Admin
          </Link>
        </nav>
      </div>
    </footer>
  );
}
