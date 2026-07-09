import { Link } from "react-router-dom";

/**
 * Marketing header matching Figma 01 Home / Landing.
 */
export default function MarketingHeader() {
  return (
    <header className="site-header-dark">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 md:px-8">
        <Link to="/" className="font-heading text-xl font-semibold text-white">
          AR-DermX
        </Link>
        <nav aria-label="Site" className="flex items-center gap-3 md:gap-4">
          <Link to="/login" className="btn-figma-secondary min-h-9 px-4 py-2">
            Sign in
          </Link>
          <Link to="/register" className="btn-accent min-h-9 px-4 py-2">
            Create account
          </Link>
        </nav>
      </div>
    </header>
  );
}
