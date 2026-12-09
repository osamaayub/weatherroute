export function BrandHeader() {
  return (
    <header className="topbar flex h-[66px] flex-none items-center justify-between border-b border-white/10 bg-[#0d1a23] px-[30px]">
      <a className="brand inline-flex items-center gap-3 text-inherit no-underline" href="/" aria-label="WeatherRoute home">
        <div className="brand-mark" aria-hidden="true">
          <span />
          <span />
          <span />
          <span />
        </div>
        <span className="brand-name">
          weather<span>route</span>
        </span>
      </a>
      <div className="topbar-right flex items-center gap-[18px]">
        <span className="live-status">
          <i /> Forecasts live
        </span>
        <span className="topbar-divider" />
        <span className="product-label">TRUCK ROUTE PLANNER</span>
      </div>
    </header>
  );
}
