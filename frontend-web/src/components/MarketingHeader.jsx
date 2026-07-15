import { Link } from "react-router-dom";

/**
 * Marketing header matching Figma 01 Home / Landing.
 */
export default function MarketingHeader() {
  return (
    <header className="site-header-dark h-[72px]">
      <div className="mx-auto flex h-full w-full max-w-[94.5rem] items-center justify-between px-4 md:px-12">
        <Link to="/" className="font-heading text-xl font-semibold text-white">
          AR-DermX
        </Link>
        <nav aria-label="Site" className="flex items-center gap-3 md:gap-4">
          <Link to="/login" className="btn-figma-secondary min-h-9 px-4 py-2">
            Sign in
          </Link>
          <Link to="/register" className="btn-marketing-header-primary">
            Create account
          </Link>
        </nav>
      </div>
    </header>
  );
}
