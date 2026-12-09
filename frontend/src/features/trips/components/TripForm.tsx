import { memo, type ChangeEvent, type FormEvent } from "react";
import type { TripFormValues, TripRequest } from "../types";

interface TripFormProps {
  values: TripFormValues;
  isLoading: boolean;
  onChange: (event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => void;
  onSubmit: (query: TripRequest) => void;
}

function TripFormComponent({
  values,
  isLoading,
  onChange,
  onSubmit,
}: TripFormProps) {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit({
      origin: values.origin.trim(),
      destination: values.destination.trim(),
      departure_at: new Date(values.departure_at).toISOString(),
      load_weight_lb: Number(values.load_weight_lb),
      interval_miles: Number(values.interval_miles),
      forecast_offset_hours: 0,
    });
  }

  return (
    <form className="trip-form rounded-lg border border-white/10 bg-[#14232d] p-4" onSubmit={handleSubmit}>
      <div className="section-heading flex items-center gap-2">
        <span className="step-number">01</span>
        <span>Trip details</span>
      </div>

      <div className="location-fields relative mt-4">
        <label className="field relative z-[1] flex min-w-0 flex-col gap-2">
          <span>ORIGIN</span>
          <span className="input-wrap flex h-[37px] items-center gap-2.5 rounded border border-white/10 bg-[#101e27] px-2.5">
            <i className="location-dot origin-dot" />
            <input
              name="origin"
              value={values.origin}
              onChange={onChange}
              placeholder="City, state or address"
              required
            />
          </span>
        </label>
        <div className="route-connector" />
        <label className="field relative z-[1] mt-3 flex min-w-0 flex-col gap-2">
          <span>DESTINATION</span>
          <span className="input-wrap flex h-[37px] items-center gap-2.5 rounded border border-white/10 bg-[#101e27] px-2.5">
            <i className="location-dot destination-dot" />
            <input
              name="destination"
              value={values.destination}
              onChange={onChange}
              placeholder="City, state or address"
              required
            />
          </span>
        </label>
      </div>

      <label className="field departure-field mt-4 flex flex-col gap-2">
        <span>DEPARTURE</span>
        <input
          type="datetime-local"
          name="departure_at"
          value={values.departure_at}
          onChange={onChange}
          required
        />
      </label>

      <div className="form-row mt-3 grid grid-cols-2 gap-2.5">
        <label className="field flex min-w-0 flex-col gap-2">
          <span>LOAD WEIGHT</span>
          <span className="input-with-suffix flex h-[37px] items-center rounded border border-white/10 bg-[#101e27] px-2.5">
            <input
              type="number"
              name="load_weight_lb"
              min="1"
              max="200000"
              step="1"
              value={values.load_weight_lb}
              onChange={onChange}
              required
            />
            <span>lb</span>
          </span>
        </label>
        <label className="field flex min-w-0 flex-col gap-2">
          <span>WEATHER CHECK</span>
          <span className="select-wrap flex h-[37px] items-center rounded border border-white/10 bg-[#101e27] px-2">
            <select
              name="interval_miles"
              value={values.interval_miles}
              onChange={onChange}
            >
              <option value="10">Every 10 mi</option>
              <option value="25">Every 25 mi</option>
              <option value="50">Every 50 mi</option>
            </select>
          </span>
        </label>
      </div>

      <button
        type="submit"
        className="analyze-button mt-4 flex h-10 w-full items-center justify-center gap-2.5 rounded bg-emerald-400 font-semibold text-emerald-950 transition hover:bg-emerald-300 disabled:cursor-progress disabled:opacity-80"
        disabled={isLoading}
      >
        {isLoading ? (
          <>
            <span className="button-spinner" />
            Checking routes...
          </>
        ) : (
          <>
            Compare routes <span aria-hidden="true">→</span>
          </>
        )}
      </button>
      <p className="form-footnote">Weather + load risk, tuned to your checkpoints.</p>
    </form>
  );
}

export const TripForm = memo(TripFormComponent);
