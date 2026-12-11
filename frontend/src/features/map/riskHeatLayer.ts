import L from "leaflet";

/**
 * A risk heatmap drawn on a single canvas.
 *
 * Each point is a soft disc in the exact colour of its risk level. Discs of the
 * same level overlap without changing colour, and higher levels are drawn last
 * so they stay on top. This avoids the problem of intensity heatmaps such as
 * leaflet.heat, where many overlapping Low points add up and render as
 * Moderate or High.
 */
export interface RiskHeatPoint {
  latitude: number;
  longitude: number;
  color: string;
  /** Draw order: higher ranks are painted over lower ranks. */
  rank: number;
  /** 0 to 1. Used to fade routes that are not selected. */
  weight: number;
}

export interface RiskHeatLayerOptions {
  /** Corridor half-width in miles. */
  radiusMiles: number;
  /** Final opacity of the whole heat surface. */
  opacity: number;
  minRadiusPx: number;
  maxRadiusPx: number;
  /** Leaflet pane that holds the canvas. */
  pane: string;
}

const DEFAULT_OPTIONS: RiskHeatLayerOptions = {
  radiusMiles: 12,
  opacity: 0.55,
  minRadiusPx: 10,
  maxRadiusPx: 70,
  pane: "overlayPane",
};

const METERS_PER_MILE = 1609.344;
const EARTH_CIRCUMFERENCE_METERS = 40075016.686;

function hexToRgb(hex: string): [number, number, number] {
  const value = Number.parseInt(hex.replace("#", ""), 16);
  return [(value >> 16) & 255, (value >> 8) & 255, value & 255];
}

function radiusInPixels(map: L.Map, options: RiskHeatLayerOptions): number {
  const latitude = map.getCenter().lat;
  const metersPerPixel =
    (EARTH_CIRCUMFERENCE_METERS * Math.cos((latitude * Math.PI) / 180)) /
    2 ** (map.getZoom() + 8);
  const radius = (options.radiusMiles * METERS_PER_MILE) / metersPerPixel;
  return Math.min(options.maxRadiusPx, Math.max(options.minRadiusPx, radius));
}

export function createRiskHeatLayer(
  points: RiskHeatPoint[],
  overrides: Partial<RiskHeatLayerOptions> = {},
): L.Layer {
  const options = { ...DEFAULT_OPTIONS, ...overrides };
  const ordered = [...points].sort((first, second) => first.rank - second.rank);
  const rgbCache = new Map<string, [number, number, number]>();

  let map: L.Map | null = null;
  let canvas: HTMLCanvasElement | null = null;
  let buffer: HTMLCanvasElement | null = null;
  let frame = 0;

  function draw() {
    frame = 0;
    if (!map || !canvas || !buffer) return;

    const size = map.getSize();
    const ratio = window.devicePixelRatio || 1;
    for (const target of [canvas, buffer]) {
      target.width = Math.round(size.x * ratio);
      target.height = Math.round(size.y * ratio);
    }
    canvas.style.width = `${size.x}px`;
    canvas.style.height = `${size.y}px`;
    L.DomUtil.setPosition(canvas, map.containerPointToLayerPoint([0, 0]));

    const context = canvas.getContext("2d");
    const bufferContext = buffer.getContext("2d");
    if (!context || !bufferContext) return;
    bufferContext.setTransform(ratio, 0, 0, ratio, 0, 0);

    const radius = radiusInPixels(map, options);
    for (const point of ordered) {
      const position = map.latLngToContainerPoint([point.latitude, point.longitude]);
      if (
        position.x < -radius ||
        position.y < -radius ||
        position.x > size.x + radius ||
        position.y > size.y + radius
      ) {
        continue;
      }

      let rgb = rgbCache.get(point.color);
      if (!rgb) {
        rgb = hexToRgb(point.color);
        rgbCache.set(point.color, rgb);
      }
      const [red, green, blue] = rgb;
      const gradient = bufferContext.createRadialGradient(
        position.x,
        position.y,
        0,
        position.x,
        position.y,
        radius,
      );
      gradient.addColorStop(0, `rgba(${red},${green},${blue},${point.weight})`);
      gradient.addColorStop(0.55, `rgba(${red},${green},${blue},${point.weight * 0.6})`);
      gradient.addColorStop(1, `rgba(${red},${green},${blue},0)`);
      bufferContext.fillStyle = gradient;
      bufferContext.beginPath();
      bufferContext.arc(position.x, position.y, radius, 0, Math.PI * 2);
      bufferContext.fill();
    }

    context.globalAlpha = options.opacity;
    context.drawImage(buffer, 0, 0);
  }

  function scheduleDraw() {
    if (!frame) frame = window.requestAnimationFrame(draw);
  }

  const Layer = L.Layer.extend({
    onAdd(this: L.Layer, targetMap: L.Map) {
      map = targetMap;
      canvas = L.DomUtil.create("canvas", "risk-heat-layer leaflet-zoom-hide");
      canvas.style.pointerEvents = "none";
      buffer = document.createElement("canvas");
      targetMap.getPane(options.pane)?.appendChild(canvas);
      targetMap.on("moveend zoomend resize viewreset", scheduleDraw);
      draw();
      return this;
    },
    onRemove(this: L.Layer, targetMap: L.Map) {
      targetMap.off("moveend zoomend resize viewreset", scheduleDraw);
      if (frame) window.cancelAnimationFrame(frame);
      frame = 0;
      canvas?.remove();
      canvas = null;
      buffer = null;
      map = null;
      return this;
    },
  });

  return new Layer();
}
