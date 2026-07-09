import { useMemo, useState } from "react";

import {
  DISEASE_ENCYCLOPEDIA,
  filterEncyclopediaEntries,
} from "../data/diseaseEncyclopedia.js";

export default function DiseaseEncyclopedia({ className = "mt-6" }) {
  const [query, setQuery] = useState("");
  const filtered = useMemo(
    () => filterEncyclopediaEntries(query, DISEASE_ENCYCLOPEDIA),
    [query],
  );

  return (
    <section
      aria-labelledby="disease-encyclopedia-heading"
      className={`${className} space-y-4`}
    >
      <div className="card p-4 md:p-6">
        <h3
          id="disease-encyclopedia-heading"
          className="text-lg font-bold text-figma-navy md:text-xl"
        >
          Supported condition encyclopedia
        </h3>
        <p className="mt-2 font-body text-sm text-figma-lavender">
          Reference notes for the ten classifier categories aligned with the
          EfficientNet-B0 triage model. Overviews paraphrase WHO or NIH public
          guidance; AR-DermX is screening support only and not a clinical
          diagnosis.
        </p>
        <label className="mt-4 block">
          <span className="sr-only">Search diseases</span>
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search by name, category, or symptom…"
            aria-label="Search diseases"
            className="figma-input"
          />
        </label>
      </div>

      {filtered.length === 0 ? (
        <p className="font-body text-sm text-figma-lavender">
          No conditions match “{query.trim()}”.
        </p>
      ) : (
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {filtered.map((disease) => (
            <article key={disease.id} className="card p-4 md:p-5">
              <div className="flex flex-col gap-1 border-b border-figma-lavender/40 pb-3">
                <h4 className="text-lg font-semibold text-figma-navy">{disease.name}</h4>
                <p className="font-body text-xs font-semibold uppercase tracking-wide text-figma-cyan">
                  {disease.category}
                </p>
              </div>

              <p className="mt-3 font-body text-sm leading-6 text-figma-navy/80">
                {disease.overview}
              </p>

              <div className="mt-4">
                <p className="font-body text-sm font-semibold text-figma-navy">
                  Common visual clues
                </p>
                <ul className="mt-2 list-disc space-y-1 pl-5 font-body text-sm text-figma-navy/80">
                  {disease.commonSigns.map((sign) => (
                    <li key={sign}>{sign}</li>
                  ))}
                </ul>
              </div>

              <div className="mt-4 rounded-lg border border-figma-cyan/30 bg-white/60 px-3 py-2">
                <p className="font-body text-sm text-figma-navy">
                  <span className="font-semibold">Triage note:</span>{" "}
                  {disease.guidance}
                </p>
              </div>

              <p className="mt-4 font-body text-xs text-figma-lavender">
                Source:{" "}
                <a
                  href={disease.source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-accent-700 underline decoration-accent/40 underline-offset-2 hover:text-accent-600"
                >
                  {disease.source.organization} — {disease.source.title}
                </a>
              </p>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
