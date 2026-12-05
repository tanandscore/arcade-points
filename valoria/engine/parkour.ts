// ParkourAndStealthCore: the movement system of Shadow of Valoria (supplied by the project owner).
// Walk / sprint, auto-vault, wall climbing and roof mantling, ledge grab, falling, haystack landing and the Spire Dive.
//
// Small changes made so it fits this game (everything else is the original logic):
//  1. Ground and roof heights come from a baseY() callback (sea, quay) as well as from the boxes.
//  2. Step-up height raised from 0.35/0.45 to STEP_UP (0.7) so low curbs and the quay edge can be walked up.
//  3. No turning while climbing (otherwise pressing S rotated the player off the wall and dropped them).
//  4. Haystack auto-hide only happens after a real fall (impact speed above HAY_MIN_IMPACT), not when walking past a cart.
//  5. New optional input fields: crouch (slow, quiet walk), lockYaw (face a locked-on enemy while moving freely).
//  6. Jumping while climbing leaps back off the wall.
//  7. Optional diveTarget: steers the Spire Dive toward a hay cart so the landing is reachable.
//  8. step() also returns { hay } (the haystack box landed in) and { startedDive }.
import * as THREE from "three";

export interface WorldBox {
  min: THREE.Vector3;
  max: THREE.Vector3;
  climbable?: boolean;
  isHaystack?: boolean;
  isSyncPerch?: boolean;
  syncId?: string;
  ref?: any; // the game's own object this box was made from (e.g. a hay cart)
}

export type StanceState = "WALK" | "SPRINT" | "CLIMB" | "AIR" | "SPIRE_DIVE" | "HIDING" | "COMBAT";

export interface PkInput {
  fwd: number;
  right: number;
  sprint: boolean;
  jump: boolean;
  drop: boolean;
  crouch?: boolean;
  lockYaw?: number;
}

export interface PkResult {
  spireDiveLanded: boolean;
  hardFallDamage: number;
  hay: WorldBox | null;
  startedDive: boolean;
}

const STEP_UP = 0.7;
const HAY_MIN_IMPACT = -10;
const GRAVITY = 24.0;

export class ParkourAndStealthCore {
  public pos = new THREE.Vector3(0, 0, 140);
  public vel = new THREE.Vector3();
  public yaw = Math.PI;
  public state: StanceState = "WALK";
  public isBlendedInCrowd = false;
  public notoriety = 0; // 0..100
  public diveTarget: { x: number; z: number } | null = null;
  public baseY: (x: number, z: number) => number = () => 0;

  public step(
    dt: number,
    input: PkInput,
    camYaw: number,
    boxes: WorldBox[],
    crowdCenters: THREE.Vector3[]
  ): PkResult {
    let spireDiveLanded = false;
    let hardFallDamage = 0;
    let hayHit: WorldBox | null = null;
    let startedDive = false;
    const mag = Math.min(1, Math.hypot(input.fwd, input.right));

    // Exit hiding spot on movement input
    if (this.state === "HIDING") {
      if (mag > 0.15 || input.jump) {
        this.state = "WALK";
        this.pos.z += 1.2;
      } else {
        this.isBlendedInCrowd = true;
        return { spireDiveLanded, hardFallDamage, hay: hayHit, startedDive };
      }
    }

    const locked = input.lockYaw !== undefined;
    const moveYaw = mag > 0.05 ? camYaw + Math.atan2(input.right, input.fwd) : this.yaw;

    if (mag > 0.05 && this.state !== "CLIMB") {
      let delta = (locked ? input.lockYaw! : moveYaw) - this.yaw;
      while (delta > Math.PI) delta -= Math.PI * 2;
      while (delta < -Math.PI) delta += Math.PI * 2;
      this.yaw += delta * Math.min(1, 14 * dt);
    } else if (locked && this.state !== "CLIMB") {
      let delta = input.lockYaw! - this.yaw;
      while (delta > Math.PI) delta -= Math.PI * 2;
      while (delta < -Math.PI) delta += Math.PI * 2;
      this.yaw += delta * Math.min(1, 12 * dt);
    }

    // direction of travel: where the player is facing, or (when locked on) where the stick points
    const dirYaw = locked && mag > 0.05 ? moveYaw : this.yaw;
    const forward = new THREE.Vector3(Math.sin(dirYaw), 0, Math.cos(dirYaw));
    const facing = new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw));
    const probe = this.pos.clone().addScaledVector(forward, 0.72);
    const wall = this.findWall(probe, this.pos.y, boxes);

    // Vertical wall scaling & roof mantling
    if (this.state === "CLIMB") {
      if (!wall || input.drop) {
        this.state = "AIR";
      } else {
        this.vel.set(0, input.fwd > 0 ? 4.4 : input.fwd < 0 ? -4.4 : 0, 0);
        this.pos.y += this.vel.y * dt;
        if (this.pos.y >= wall.max.y - 0.35) {
          this.pos.y = wall.max.y;
          this.pos.addScaledVector(facing, 0.95);
          this.vel.set(0, 0, 0);
          this.state = "WALK";
        } else if (input.jump) {
          // leap backwards off the wall
          this.state = "AIR";
          this.vel.set(-facing.x * 4.6, 8.5, -facing.z * 4.6);
          this.yaw += Math.PI;
        } else if (input.fwd < 0 && this.pos.y <= this.getFloorY(this.pos.x, this.pos.y + 0.3, this.pos.z, boxes) + 0.02) {
          this.state = "WALK";
        }
        this.isBlendedInCrowd = false;
        return { spireDiveLanded, hardFallDamage, hay: hayHit, startedDive };
      }
    }

    // Grounded free-running & auto-vault
    if (this.state === "WALK" || this.state === "SPRINT") {
      this.state = input.sprint && mag > 0.2 && !input.crouch ? "SPRINT" : "WALK";
      const speed = this.state === "SPRINT" ? 9.5 : input.crouch ? 2.2 : 4.5;
      this.vel.x = forward.x * speed * mag;
      this.vel.z = forward.z * speed * mag;

      if (wall && input.sprint && mag > 0.2) {
        const h = wall.max.y - this.pos.y;
        if (h > 0.1 && h <= 1.45) {
          this.pos.y = wall.max.y + 0.05;
          this.pos.addScaledVector(forward, 0.85);
        } else if (h > 1.45 && wall.climbable !== false) {
          this.state = "CLIMB";
          this.yaw = Math.atan2(forward.x, forward.z);
          this.vel.set(0, 4.4, 0);
          this.isBlendedInCrowd = false;
          return { spireDiveLanded, hardFallDamage, hay: hayHit, startedDive };
        }
      }

      if (input.jump) {
        const onSync = boxes.some(
          (b) => b.isSyncPerch && Math.abs(this.pos.y - b.max.y) < 0.4 &&
          this.pos.x >= b.min.x - 0.6 && this.pos.x <= b.max.x + 0.6 &&
          this.pos.z >= b.min.z - 0.6 && this.pos.z <= b.max.z + 0.6
        );
        if (onSync && input.sprint) {
          this.state = "SPIRE_DIVE";
          startedDive = true;
          let hx = facing.x * 7.8, hz = facing.z * 7.8;
          if (this.diveTarget) {
            // steer so the fall ends on the hay cart: fall time from this height, then the speed that covers the distance
            const dx = this.diveTarget.x - this.pos.x, dz = this.diveTarget.z - this.pos.z, dist = Math.hypot(dx, dz) || 1;
            const vy0 = 4.5, drop = Math.max(0, this.pos.y - 1.0);
            const tFall = (vy0 + Math.sqrt(vy0 * vy0 + 2 * GRAVITY * drop)) / GRAVITY;
            const sp = Math.min(dist / Math.max(0.3, tFall), 18);
            hx = (dx / dist) * sp; hz = (dz / dist) * sp;
            this.yaw = Math.atan2(dx, dz);
          }
          this.vel.set(hx, 4.5, hz);
        } else {
          this.state = "AIR";
          this.vel.y = input.sprint ? 8.8 : 6.8;
        }
      }
    }

    // Horizontal collision & gravity
    const nx = this.pos.x + this.vel.x * dt;
    const nz = this.pos.z + this.vel.z * dt;
    if (!this.hitsWall(nx, this.pos.y, this.pos.z, boxes)) this.pos.x = nx;
    if (!this.hitsWall(this.pos.x, this.pos.y, nz, boxes)) this.pos.z = nz;

    const prevY = this.pos.y;
    this.vel.y += -GRAVITY * dt;
    this.pos.y += this.vel.y * dt;

    const floorY = this.getFloorY(this.pos.x, prevY, this.pos.z, boxes);
    if (this.pos.y <= floorY) {
      const impactVy = this.vel.y;
      this.pos.y = floorY;
      this.vel.y = 0;

      const hay = impactVy < HAY_MIN_IMPACT ? boxes.find(
        (b) => b.isHaystack &&
        this.pos.x >= b.min.x - 0.9 && this.pos.x <= b.max.x + 0.9 &&
        this.pos.z >= b.min.z - 0.9 && this.pos.z <= b.max.z + 0.9 &&
        Math.abs(this.pos.y - b.min.y) < 2.5
      ) : undefined;
      if (hay) {
        this.state = "HIDING";
        this.pos.set((hay.min.x + hay.max.x) * 0.5, hay.min.y + 0.3, (hay.min.z + hay.max.z) * 0.5);
        spireDiveLanded = true;
        hayHit = hay;
      } else {
        if (impactVy < -18.0 && this.state !== "SPIRE_DIVE") {
          hardFallDamage = Math.round(Math.abs(impactVy + 18.0) * 6);
        }
        this.state = input.sprint && mag > 0.2 && !input.crouch ? "SPRINT" : "WALK";
      }
    } else if (this.vel.y < -1.5 && this.state !== "SPIRE_DIVE") {
      const ledge = this.findWall(this.pos.clone().addScaledVector(forward, 0.65), this.pos.y, boxes);
      if (ledge && Math.abs(ledge.max.y - (this.pos.y + 1.5)) < 0.55) {
        this.pos.y = ledge.max.y - 1.5;
        this.vel.set(0, 0, 0);
        this.state = "CLIMB";
      } else {
        this.state = "AIR";
      }
    }

    // Social stealth crowd blending check (Low-profile walk near civilian group)
    this.isBlendedInCrowd =
      this.state === "HIDING" ||
      (this.state === "WALK" && crowdCenters.some((c) => c.distanceTo(this.pos) < 2.3));

    return { spireDiveLanded, hardFallDamage, hay: hayHit, startedDive };
  }

  private findWall(p: THREE.Vector3, y: number, boxes: WorldBox[]): WorldBox | null {
    return boxes.find((b) => !b.isHaystack && p.x >= b.min.x - 0.35 && p.x <= b.max.x + 0.35 && p.z >= b.min.z - 0.35 && p.z <= b.max.z + 0.35 && y >= b.min.y - 0.2 && y < b.max.y - 0.15) || null;
  }

  private hitsWall(x: number, y: number, z: number, boxes: WorldBox[]): boolean {
    return boxes.some((b) => !b.isHaystack && x + 0.38 > b.min.x && x - 0.38 < b.max.x && z + 0.38 > b.min.z && z - 0.38 < b.max.z && y + STEP_UP < b.max.y && y + 1.75 > b.min.y);
  }

  private getFloorY(x: number, prevY: number, z: number, boxes: WorldBox[]): number {
    let top = this.baseY(x, z);
    for (const b of boxes) {
      if (!b.isHaystack && x >= b.min.x - 0.3 && x <= b.max.x + 0.3 && z >= b.min.z - 0.3 && z <= b.max.z + 0.3 && prevY >= b.max.y - STEP_UP && b.max.y > top) {
        top = b.max.y;
      }
    }
    return top;
  }
}
