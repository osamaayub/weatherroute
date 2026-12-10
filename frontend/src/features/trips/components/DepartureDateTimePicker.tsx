import { useEffect, useRef, useState } from "react";
import { DayPicker } from "react-day-picker";

interface DepartureDateTimePickerProps {
  value: string;
  onChange: (value: string) => void;
}

const calendarClassNames = {
  root: "relative w-full",
  months: "flex w-full",
  month: "w-full space-y-3",
  month_caption: "relative flex h-9 items-center justify-center",
  caption_label: "text-sm font-semibold text-slate-100",
  nav: "absolute inset-x-0 top-0 flex h-9 items-center justify-between",
  button_previous:
    "inline-flex size-8 items-center justify-center rounded text-slate-400 hover:bg-slate-700 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400",
  button_next:
    "inline-flex size-8 items-center justify-center rounded text-slate-400 hover:bg-slate-700 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400",
  chevron: "size-4 fill-none stroke-current",
  month_grid: "w-full border-collapse",
  weekdays: "grid grid-cols-7",
  weekday: "flex h-8 items-center justify-center text-xs font-medium text-slate-400",
  weeks: "flex flex-col gap-1",
  week: "grid grid-cols-7",
  day: "flex h-9 items-center justify-center",
  day_button:
    "inline-flex size-8 items-center justify-center rounded text-xs text-slate-200 transition hover:bg-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400",
  selected: "rounded bg-emerald-400 text-slate-950 hover:bg-emerald-300",
  today: "font-bold text-emerald-300",
  outside: "text-slate-600",
  disabled: "cursor-not-allowed text-slate-600 opacity-50",
};

const timeOptions = Array.from({ length: 96 }, (_, index) => {
  const hours = Math.floor(index / 4);
  const minutes = (index % 4) * 15;
  return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
});

function parseLocalDateTime(value: string): Date | undefined {
  if (!value) return undefined;
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? undefined : date;
}

function toLocalDateTime(date: Date): string {
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 16);
}

function formatDepartureDate(date: Date | undefined): string {
  if (!date) return "Choose date";
  return new Intl.DateTimeFormat("en-US", {
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(date);
}

function formatTimeLabel(value: string): string {
  if (!value) return "Choose time";
  const [hours, minutes] = value.split(":").map(Number);
  const date = new Date();
  date.setHours(hours, minutes, 0, 0);
  return new Intl.DateTimeFormat("en-US", {
    hour: "numeric",
    minute: "2-digit",
  }).format(date);
}

export function DepartureDateTimePicker({
  value,
  onChange,
}: DepartureDateTimePickerProps) {
  const [openPicker, setOpenPicker] = useState<"date" | "time" | null>(null);
  const pickerRef = useRef<HTMLDivElement>(null);
  const dateButtonRef = useRef<HTMLButtonElement>(null);
  const timeButtonRef = useRef<HTMLButtonElement>(null);
  const selectedTimeRef = useRef<HTMLButtonElement>(null);
  const departure = parseLocalDateTime(value);
  const timeValue = departure
    ? `${String(departure.getHours()).padStart(2, "0")}:${String(departure.getMinutes()).padStart(2, "0")}`
    : "";

  useEffect(() => {
    if (!openPicker) return undefined;

    function handlePointerDown(event: PointerEvent) {
      if (event.target instanceof Node && !pickerRef.current?.contains(event.target)) {
        setOpenPicker(null);
      }
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key !== "Escape") return;
      setOpenPicker(null);
      if (openPicker === "date") dateButtonRef.current?.focus();
      else timeButtonRef.current?.focus();
    }

    document.addEventListener("pointerdown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("pointerdown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [openPicker]);

  useEffect(() => {
    if (openPicker === "time") {
      selectedTimeRef.current?.scrollIntoView({ block: "nearest" });
    }
  }, [openPicker, timeValue]);

  function handleDateSelect(date: Date | undefined) {
    if (!date) return;
    const nextDeparture = new Date(date);
    if (departure) {
      nextDeparture.setHours(departure.getHours(), departure.getMinutes(), 0, 0);
    }
    onChange(toLocalDateTime(nextDeparture));
    setOpenPicker(null);
  }

  function handleTimeSelect(time: string) {
    const [hours, minutes] = time.split(":").map(Number);
    const nextDeparture = departure ? new Date(departure) : new Date();
    nextDeparture.setHours(hours, minutes, 0, 0);
    onChange(toLocalDateTime(nextDeparture));
    setOpenPicker(null);
  }

  return (
    <div
      className="grid grid-cols-[minmax(0,1fr)_104px] gap-2"
      ref={pickerRef}
    >
      <div className="relative min-w-0">
        <button
          ref={dateButtonRef}
          type="button"
          className="flex h-[37px] w-full items-center justify-between rounded-[5px] border border-white/10 bg-[#101e27] px-2.5 text-left text-[11px] text-slate-200 transition hover:border-emerald-400/50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400"
          aria-haspopup="dialog"
          aria-expanded={openPicker === "date"}
          aria-controls="departure-calendar"
          aria-label={`Departure date: ${formatDepartureDate(departure)}`}
          onClick={() =>
            setOpenPicker((current) => (current === "date" ? null : "date"))
          }
        >
          <span className="truncate">{formatDepartureDate(departure)}</span>
          <span className="ml-2 text-emerald-300" aria-hidden="true">▦</span>
        </button>
        {openPicker === "date" && (
          <div
            id="departure-calendar"
            className="absolute left-0 top-full z-30 mt-2 w-[292px] rounded-lg border border-white/10 bg-[#14232d] p-3 shadow-2xl"
            role="dialog"
            aria-label="Choose departure date"
          >
            <DayPicker
              mode="single"
              selected={departure}
              defaultMonth={departure}
              onSelect={handleDateSelect}
              classNames={calendarClassNames}
            />
          </div>
        )}
      </div>

      <div className="relative">
        <button
          ref={timeButtonRef}
          type="button"
          className="flex h-[37px] w-full items-center justify-between rounded-[5px] border border-white/10 bg-[#101e27] px-2 text-left text-[11px] text-slate-200 transition hover:border-emerald-400/50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400"
          aria-haspopup="listbox"
          aria-expanded={openPicker === "time"}
          aria-controls="departure-time-options"
          aria-label={`Departure time: ${formatTimeLabel(timeValue)}`}
          onClick={() =>
            setOpenPicker((current) => (current === "time" ? null : "time"))
          }
        >
          <span>{formatTimeLabel(timeValue)}</span>
          <span className="ml-1 text-emerald-300" aria-hidden="true">◷</span>
        </button>
        {openPicker === "time" && (
          <div
            id="departure-time-options"
            className="absolute right-0 top-full z-30 mt-2 max-h-64 w-32 overflow-y-auto rounded-lg border border-white/10 bg-[#14232d] p-1 shadow-2xl"
            role="listbox"
            aria-label="Departure time options"
          >
            {timeOptions.map((time) => (
              <button
                key={time}
                ref={time === timeValue ? selectedTimeRef : undefined}
                type="button"
                role="option"
                aria-selected={time === timeValue}
                className={`w-full rounded px-3 py-2 text-left text-xs transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400 ${
                  time === timeValue
                    ? "bg-emerald-400 font-semibold text-slate-950"
                    : "text-slate-200 hover:bg-slate-700"
                }`}
                onClick={() => handleTimeSelect(time)}
              >
                {formatTimeLabel(time)}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
