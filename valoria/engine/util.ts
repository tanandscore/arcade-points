// Shared helpers come from the site's existing (plain JavaScript) util file. They are re-exported here with loose types
// so the Valoria code type-checks no matter how that file is written.
import * as U from "@/syndicate/engine/util";
export const clamp: (v: number, a: number, b: number) => number = (U as any).clamp;
export const lerp: (a: number, b: number, t: number) => number = (U as any).lerp;
export const wrapPi: (a: number) => number = (U as any).wrapPi;
export const rng: (seed?: number) => any = (U as any).rng;
export const Bus: any = (U as any).Bus;
