"use client";
// Cinderline's own city: "Asian Themed Low Poly Night City Buildings" by 99.Miles (CC BY 4.0), public/cinderline/city/asiancity.glb.
// Only the tower meshes are kept (the pack's flares and sky props are skipped). Poly Haven cobblestone, rock and mud textures cover the ground.
import { makeCityPack } from "@/skyguard/cityart";

export const CIN = makeCityPack("/cinderline/city/asiancity.glb", { keep: /BACKGROUND_BUILDING/, norm: 1 / 40 });
export const CIN_TEX = { floor: "/cinderline/tex/cobblestone_floor_08.jpg", bump: "/cinderline/tex/rocky_terrain_02.jpg", road: "/cinderline/tex/rocky_terrain_02.jpg", ground: "/cinderline/tex/aerial_mud_1.jpg" };
export const CIN_ART = { SKY: CIN.SKY, SkyBuildings: CIN.SkyBuildings };
export const loadCinderCity = () => CIN.loadSkyBuildings();
