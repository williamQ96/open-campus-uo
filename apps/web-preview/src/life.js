// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import {
  createCampusProp,
  cycleCollider,
  roadVehicleCollider,
} from "./props.js";
import { actorGrid } from "./actor-grid.js";
import { population, trafficBudget, footTraffic } from "./foot-traffic.js";
import { overlaps, playerBody } from "./collision.js";
import {
  DENSITY_COUNTS,
  DENSITY_NAMES,
  densityIndex,
  createWalkMotion,
} from "./ambience.js";
import { npcProperties, seedNumber, randomSource } from "./npc-templates.js";
import { compileActivityPath, sampleActivityPath } from "./activity-paths.js";
import { walkPaths, ridingLoop } from "./npc-routes.js";
import { pedestrianMask, planPedestrianDetour } from "./pedestrian-detour.js";
const ALLOWED = {
  walk: ["pedestrian"],
  bicycle: ["pedestrian"],
  scooter: ["pedestrian"],
  car: ["driving"],
  squirrel: ["vegetation", "tree"],
};
export function createCampusLife({
  scene,
  activity,
  studentFactory,
  initialSpawns,
  minuteOfDay = () => undefined,
  mobile = false,
  camera,
  walkingView = () => false,
  squirrelFactory,
  ground = null,
  clearSegment = () => true,
  getPlayer = () => ({ x: 9999, y: 0, z: 9999 }),
}) {
  if (activity.version !== 2)
    throw new Error("Activity needs compiled semantic paths (version 2).");
  const group = new THREE.Group();
  group.name = "On-demand campus activity";
  scene.add(group);
  const allowed = pedestrianMask(activity.pedestrian_regions);
  const siteAllowed = pedestrianMask(activity.siteRegions);
  const paths = [
    ...walkPaths(
      activity.paths.filter((p) => !p.site),
      activity.pedestrian_regions ? allowed : null,
    ),
    ...walkPaths(
      activity.paths.filter((p) => p.site),
      siteAllowed,
    ),
  ];
  const entities = new Map(),
    parked = new Map(),
    pendingSpawns = new Map(),
    loops = new Map();
  let humanCount = 0;
  let level = 2,
    clock = 0,
    totalCreated = 0,
    totalDisposed = 0,
    instances = 0;
  const grid = actorGrid();
  const budget = trafficBudget(mobile);
  // IDs 0..19 remain reserved for the original full rigs at every density.
  const firstExtra = DENSITY_COUNTS.at(-1).walk;
  const kinds = ["prop", "walk", "bicycle", "scooter", "car", "squirrel"];
  let makeCrowd,
    preparation,
    crowd,
    schedule = [],
    minute,
    scale,
    targets;
  const extraPaths = paths.filter(
    (p) => p.site && p.surface === "pedestrian" && p.length >= 20,
  );
  const seed = activity.seed ?? 613;
  const people = new Set(["walk", "bicycle", "scooter"]);
  const regions = (p) =>
    p.site ? siteAllowed : activity.pedestrian_regions ? allowed : null;
  function routeOptions(kind, index, options) {
    const load = new Map();
    for (const e of entities.values()) {
      if (!e.path || !people.has(e.kind)) continue;
      load.set(e.path.id, (load.get(e.path.id) || 0) + 1);
    }
    const score = (p) => {
      if (kind === "walk" && index === 0 && p === options[0]) return -100;
      // Space additional walkers by usable metres instead of giving a
      // short entrance approach as many students as a long promenade.
      if (kind === "walk" && index >= firstExtra) {
        const tie = seedNumber(seed + ":" + index + ":" + p.id) / 4294967296;
        return (
          ((load.get(p.id) || 0) + 0.6 + 0.32 * tie) / Math.min(155, p.length)
        );
      }
      const min = kind === "walk" ? 20 : 45;
      return (
        (load.get(p.id) || 0) * (3 + 100 / p.length) +
        Math.max(0, min - p.length) * 0.35 +
        // New site paving can differ from the older habitat mask. Use
        // its measured centerlines first, keeping older paths for fallback.
        (p.site ? -12 : 0) +
        seedNumber(seed + ":" + kind + ":" + index + ":" + p.id) / 4294967296
      );
    };
    return options
      .map((p) => [score(p), p])
      .sort((a, b) => a[0] - b[0])
      .map(([, p]) => p);
  }
  let detoursStarted = 0,
    detoursCompleted = 0,
    detourWorldChecks = 0,
    lastWorldChecks = 0;
  function makeVisual(kind, p, id, extra) {
    if (extra) {
      crowd ??= makeCrowd(group, camera, mobile, studentFactory);
      return crowd.create(id, p);
    }
    if (kind === "walk") return studentFactory(p, { plantFeet: true });
    if (kind === "squirrel") return squirrelFactory(p);
    const root = createCampusProp(
      kind === "car" || kind === "prop" ? p.vehicle : kind,
      new THREE.Color(p.color).getHex(),
      p.rider,
    );
    root.scale.setScalar(p.scale || 1);
    return {
      root,
      dispose() {
        root.geometry.dispose();
        root.material.dispose();
        root.removeFromParent();
      },
    };
  }
  function shape(kind, p) {
    const s =
      kind === "car" || kind === "prop"
        ? roadVehicleCollider(p.vehicle)
        : kind === "squirrel"
          ? { radius: 0.17, height: 0.58, halfLength: 0.1 }
          : kind === "walk"
            ? {
                radius: 0.32 * (p.heightM / 1.78),
                height: p.heightM,
                halfLength: 0,
              }
            : cycleCollider(kind, p.rider);
    return Object.fromEntries(
      Object.entries(s).map(([k, v]) => [k, v * (p.scale || 1)]),
    );
  }
  function place(entity, body) {
    Object.assign(entity.body, body);
    entity.root.position.set(body.x, body.y, body.z);
    entity.root.rotation.y = body.yaw;
    grid.place(entity);
  }
  function spawn(kind, index) {
    const id = kind + "-" + index;
    if (entities.has(id) || !wanted(kind, index)) return;
    const extra = kind === "walk" && index >= firstExtra;
    const previous = parked.get(id);
    const entropy = seedNumber(`${seed}:${id}`),
      p = npcProperties(kind, entropy),
      rng = randomSource(entropy ^ 0xa5366b4d);
    let path, slot, choices;
    if (kind === "prop") {
      slot = activity.prop_slots[index];
      if (!slot) return;
    } else {
      const options = extra
        ? extraPaths
        : paths.filter((path) => ALLOWED[kind].includes(path.surface));
      if (!options.length || (kind === "squirrel" && !squirrelFactory)) return;
      const grass = options.filter((p) => p.surface === "vegetation"),
        trees = options.filter((p) => p.surface === "tree");
      const chosen =
        kind === "squirrel" && grass.length && trees.length
          ? index % 2
            ? trees
            : grass
          : options;
      if (people.has(kind)) {
        choices = previous
          ? [previous.path]
          : routeOptions(kind, index, chosen);
        path = choices[0];
      } else
        path =
          chosen[
            Math.floor(kind === "squirrel" ? index / 2 : index) % chosen.length
          ];
    }
    const body = { ...shape(kind, p), id, kind, x: 0, y: 0, z: 0, yaw: 0 },
      player = playerBody(getPlayer());
    let progress = 0,
      point,
      resume;
    const start = rng();
    const riding = !previous && (kind === "scooter" || kind === "bicycle");
    // Prefer a two-way ride on wider paving. Fall back to the original
    // centerlines only when none of the validated loops have an open slot.
    function* candidates() {
      if (riding)
        for (const option of choices) {
          if (!loops.has(option))
            loops.set(
              option,
              ridingLoop(option, regions(option), clearSegment),
            );
          if (loops.get(option)) yield loops.get(option);
        }
      yield* choices || [path];
    }
    for (const option of candidates()) {
      path = option;
      const period = (path?.length || 0) * (path?.loop ? 1 : 2);
      // A dormant traveller keeps its exact position unless another actor
      // has since taken the spot. In that case look either side on the
      // same validated path. Never sidestep a player standing on the slot.
      const fixed = slot || (previous && overlaps(previous.body, player, 0.1));
      for (let attempt = 0; attempt < (fixed ? 1 : 24); attempt++) {
        resume = attempt === 0 ? previous : null;
        progress = previous
          ? previous.progress +
            (attempt % 2 ? 1 : -1) * Math.ceil(attempt / 2) * 1.85
          : ((start + attempt * 0.381966) % 1) * period;
        if (progress < 0) progress += period * Math.ceil(-progress / period);
        point =
          resume?.body ??
          (slot
            ? {
                x: slot.east,
                z: -slot.north,
                y: slot.height,
                yaw: slot.yaw || 0,
              }
            : sampleActivityPath(path, progress));
        Object.assign(body, point);
        const margin = people.has(kind) && !previous ? 1.5 : 0.1;
        if (
          !overlaps(body, player, margin) &&
          !grid.blocker(body, null, margin) &&
          (!people.has(kind) ||
            clearSegment([body.x, -body.z], [body.x, -body.z]))
        )
          break;
        point = null;
      }
      if (point) break;
    }
    if (!point) {
      pendingSpawns.set(id, { kind, index, retry: clock + 0.75 });
      return;
    }
    pendingSpawns.delete(id);
    parked.delete(id);
    const visual = makeVisual(kind, p, id, extra),
      entity = {
        ...visual,
        id,
        index,
        kind,
        weight: 0,
        phase: 0,
        properties: p,
        path,
        slot,
        progress,
        body,
        gait: createWalkMotion(),
        moving: false,
        speed: 0,
        blockedSeconds: 0,
        retryAt: 0,
        detour: resume?.detour ?? null,
        movementMode: resume?.movementMode ?? "follow",
        phaseOffset: rng() * 7,
      };
    entity.root.userData.npcId = id;
    if (!extra) group.add(entity.root);
    entities.set(id, entity);
    place(entity, body);
    if (people.has(kind)) humanCount++;
    totalCreated++;
    instances++;
  }
  function wanted(kind, index) {
    if (kind === "walk" && index >= firstExtra)
      return index - firstExtra < targets.extra;
    return index < targets[kind === "prop" ? "props" : kind];
  }
  function retire(e) {
    if (people.has(e.kind))
      parked.set(e.id, {
        path: e.path,
        progress: e.progress,
        body: { ...e.body },
        detour: e.detour,
        movementMode: e.movementMode,
      });
    if (people.has(e.kind)) humanCount--;
    grid.remove(e);
    e.dispose?.();
    e.root.removeFromParent();
    entities.delete(e.id);
    totalDisposed++;
    instances--;
  }
  function refresh(immediate, initial) {
    minute = minuteOfDay();
    scale = makeCrowd && extraPaths.length ? budget.scale : 0;
    const next = population(level, minute, mobile, scale);
    if (
      !immediate &&
      targets &&
      Object.keys(next).every((k) => next[k] === targets[k])
    )
      return;
    targets = next;
    // Replacing the queue cancels stale work when preview time jumps.
    schedule = [];
    for (const [id, { kind, index }] of pendingSpawns)
      if (!wanted(kind, index)) pendingSpawns.delete(id);
    for (const e of entities.values())
      if (!wanted(e.kind, e.index)) {
        if (immediate) retire(e);
        else schedule.push({ remove: e });
      }
    function add(kind, index) {
      const id = kind + "-" + index;
      if (entities.has(id) || pendingSpawns.has(id)) return;
      if (initial) initial.push(() => spawn(kind, index));
      else if (immediate && !(kind === "walk" && index >= firstExtra))
        spawn(kind, index);
      else schedule.push({ kind, index });
    }
    for (const kind of kinds)
      for (
        let i = 0;
        i < (kind === "prop" ? targets.props : targets[kind]);
        i++
      )
        add(kind, i);
    for (let i = 0; i < targets.extra; i++) add("walk", firstExtra + i);
    if (!level) {
      crowd?.dispose();
      crowd = undefined;
    }
  }
  function setDensity(value, initial) {
    level = densityIndex(value);
    refresh(true, initial);
    if (crowd) crowd.render(entities, clock, walkingView());
  }
  function* prepareRoutes(factory, areas) {
    // Retain classified, uninterrupted older walks only where the current
    // scene still has clearance. Do not route a chord through a cut.
    for (const route of paths) {
      if (route.site || route.surface !== "pedestrian" || route.length < 20)
        continue;
      let clear = true;
      for (let j = 1; j < route.points.length; j++) {
        if (!clearSegment(route.points[j - 1], route.points[j])) {
          clear = false;
          break;
        }
        yield;
      }
      if (clear) extraPaths.push(route);
    }
    for (const area of areas) {
      const heights = new Map();
      for (const [i, line] of area.lines.entries()) {
        const length = line
          .slice(1)
          .reduce(
            (d, p, j) => d + Math.hypot(p[0] - line[j][0], p[1] - line[j][1]),
            0,
          );
        if (length < 16) continue;
        const points = [];
        for (const [j, p] of line.entries()) {
          if (j && !clearSegment(line[j - 1], p)) break;
          const [x, n] = p;
          const key = x + ":" + n;
          if (!heights.has(key)) heights.set(key, area.height(x, -n));
          const h = heights.get(key);
          if (!Number.isFinite(h)) break;
          points.push([x, n, h]);
          // The detailed paving raycast is the expensive operation here.
          yield;
        }
        if (points.length === line.length)
          extraPaths.push(
            compileActivityPath({
              id: area.id + "-grove-" + i,
              surface: "pedestrian",
              site: true,
              court: true,
              points_enu_m: points,
            }),
          );
      }
    }
    makeCrowd = factory;
    refresh(false);
  }
  function enableCrowd(factory, areas = []) {
    if (!makeCrowd && !preparation) preparation = prepareRoutes(factory, areas);
  }
  function updatePopulation(frameSeconds = 0) {
    if (preparation && level && footTraffic(minuteOfDay()) > 0) {
      const deadline = performance.now() + (mobile ? 0.72 : 1.25);
      do {
        if (preparation.next().done) {
          preparation = null;
          return;
        }
      } while (performance.now() < deadline);
    }
    if (makeCrowd && level && targets.extra) budget.sample(frameSeconds);
    if (
      minute !== minuteOfDay() ||
      scale !== (makeCrowd && extraPaths.length ? budget.scale : 0)
    )
      refresh(false);
    if (!schedule.length) return;
    const deadline = performance.now() + (mobile ? 0.75 : 1.3);
    for (let i = 0; i < (mobile ? 3 : 5) && schedule.length; i++) {
      const { remove, kind, index } = schedule.shift();
      if (remove) retire(remove);
      else spawn(kind, index);
      if (
        (!remove && (kind !== "walk" || index < firstExtra)) ||
        performance.now() >= deadline
      )
        break;
    }
  }
  function update(dt, frameSeconds = dt) {
    updatePopulation(frameSeconds);
    if (!entities.size && !pendingSpawns.size) {
      if (crowd) crowd.render(entities, clock, false);
      return;
    }
    for (const { kind, index, retry } of pendingSpawns.values()) {
      if (clock >= retry) {
        spawn(kind, index);
        break;
      }
    }

    let planningBudget = 1;
    lastWorldChecks = 0;
    const count = Math.max(1, Math.ceil(dt / 0.05)),
      step = dt / count;
    for (const e of entities.values()) {
      e.moving = false;
      e.distanceMoved = 0;
      e.climbRise = 0;
    }
    for (let j = 0; j < count; j++) {
      clock += step;
      const player = playerBody(getPlayer());
      for (const e of entities.values()) {
        if (!e.path) continue;
        if (
          e.kind === "squirrel" &&
          (clock + e.phaseOffset) %
            (e.properties.activeSeconds + e.properties.pauseSeconds) >
            e.properties.activeSeconds
        )
          continue;
        const rider = e.kind === "bicycle" || e.kind === "scooter";
        let targetSpeed = e.properties.speedMps;
        if (rider) {
          // Brake before a bend or a slower road user. Keep crawling until the
          // normal collision check takes over so a stationary rider can replan.
          if (e.detour) targetSpeed = 1.1;
          else {
            const ahead = sampleActivityPath(e.path, e.progress + 1.6);
            if (Math.cos(ahead.yaw - e.body.yaw) < 0.8) targetSpeed = 1.25;
            const probe = { ...e.body, ...ahead };
            if (overlaps(probe, player, 0.15) || grid.blocker(probe, e, 0.15))
              targetSpeed = 0.75;
          }
          e.speed += Math.max(
            -4 * step,
            Math.min(1.8 * step, targetSpeed - e.speed),
          );
        } else e.speed = targetSpeed;
        const next = e.progress + e.speed * step;
        let candidate;
        if (e.detour) {
          const target = e.detour.points[0],
            dx = target.x - e.body.x,
            dz = target.z - e.body.z,
            dist = Math.hypot(dx, dz),
            t = Math.min(1, (e.speed * step) / Math.max(0.001, dist));
          candidate = {
            ...e.body,
            x: e.body.x + dx * t,
            z: e.body.z + dz * t,
            y: e.body.y + (target.y - e.body.y) * t,
            yaw: Math.atan2(dx, dz),
          };
        } else candidate = { ...e.body, ...sampleActivityPath(e.path, next) };
        const playerBlocked = overlaps(candidate, player, 0.04);
        const blocker = playerBlocked ? null : grid.blocker(candidate, e, 0.06);
        if (playerBlocked || blocker) {
          e.speed = 0;
          e.blockedSeconds += step;
          e.movementMode = e.detour ? "detour-blocked" : "yield";
          // At a pinch point, let one walker retrace the same corridor.
          // Reflection changes direction at the current position, never the
          // player or destination. A stopped visitor always retains priority.
          if (
            blocker &&
            people.has(blocker.kind) &&
            !e.detour &&
            !e.path.loop &&
            e.kind === "walk" &&
            e.blockedSeconds > 1.45 &&
            e.progress % e.path.length > 1.8 &&
            (blocker.kind !== "walk" ||
              blocker.detour ||
              e.id > blocker.id ||
              e.blockedSeconds > 2.2)
          ) {
            const period = e.path.length * 2;
            e.progress = period - (e.progress % period);
            e.blockedSeconds = 0;
            e.movementMode = "turn-back";
            continue;
          }
          if (
            people.has(e.kind) &&
            !e.path.court &&
            (!blocker || !blocker.detour || e.detour) &&
            planningBudget &&
            e.blockedSeconds > 0.5 + (e.properties.seed % 5) * 0.06 &&
            clock >= e.retryAt
          ) {
            planningBudget--;
            e.retryAt = clock + 1.1;
            const detour = planPedestrianDetour({
              body: e.body,
              path: e.path,
              progress: e.progress,
              obstacles: [
                { ...player, clearance: 0.04 },
                ...[...entities.values()]
                  .filter(
                    (o) =>
                      o !== e &&
                      Math.abs(o.body.x - e.body.x) < 16 &&
                      Math.abs(o.body.z - e.body.z) < 16,
                  )
                  .map((o) => ({ ...o.body, clearance: 0.06 })),
              ],
              allowed: regions(e.path) || allowed,
              ground: ground || (() => e.body.y),
              clearSegment: (a, b) => {
                detourWorldChecks++;
                lastWorldChecks++;
                return clearSegment(a, b);
              },
            });
            if (detour) {
              e.detour = detour;
              e.blockedSeconds = 0;
              e.movementMode = "detour";
              detoursStarted++;
            }
          }
          continue;
        }
        e.blockedSeconds = 0;
        e.distanceMoved += Math.hypot(
          candidate.x - e.body.x,
          candidate.z - e.body.z,
          candidate.y - e.body.y,
        );
        if (e.path.surface === "tree") e.climbRise += candidate.y - e.body.y;
        if (e.detour) {
          e.movementMode = e.detour.points.length === 1 ? "rejoin" : "detour";
          const target = e.detour.points[0];
          if (
            Math.hypot(candidate.x - target.x, candidate.z - target.z) < 0.035
          ) {
            e.detour.points.shift();
            if (!e.detour.points.length) {
              e.progress = e.detour.progress;
              e.detour = null;
              e.movementMode = "follow";
              detoursCompleted++;
            }
          }
        } else {
          e.progress = next;
          e.movementMode = "follow";
        }
        place(e, candidate);
        e.moving = true;
      }
    }
    for (const e of entities.values()) {
      const gait = e.gait.update(dt, e.distanceMoved, {
        grounded: true,
        enabled: e.moving,
        running: e.properties.gait === "run",
      });
      if (e.outfit) {
        e.weight += (Number(e.moving) - e.weight) * (1 - Math.exp(-dt * 12));
        crowd.animate(e, clock, gait);
      } else
        e.animate?.(clock, e.moving, {
          ...gait,
          speed: e.properties.speedMps,
          distanceM: e.distanceMoved,
          climbRiseM: e.climbRise,
        });
    }
    if (crowd) crowd.render(entities, clock, walkingView());
  }
  function inspect(id) {
    const e = entities.get(id);
    return e
      ? {
          id,
          template: e.properties.template,
          seed: e.properties.seed,
          templateVersion: e.properties.templateVersion,
          properties: { ...e.properties },
          path: e.path
            ? {
                id: e.path.id,
                surface: e.path.surface,
                loop: !!e.path.loop,
                generated: !!e.path.site,
                progressM: +e.progress.toFixed(2),
              }
            : null,
          slot: e.slot?.id || null,
          position: { east: e.body.x, north: -e.body.z, height: e.body.y },
          movementMode: e.movementMode,
          state: e.moving ? e.properties.gait || "moving" : "paused",
        }
      : null;
  }
  setDensity(2, initialSpawns);
  return {
    get people() {
      return humanCount;
    },
    // Changing the clock may change the population while the dialog is
    // open. Keep trips, animation and the player paused as before.
    previewTime() {
      updatePopulation();
      if (crowd) crowd.render(entities, clock, walkingView());
    },
    get instanceCount() {
      return instances;
    },
    update,
    enableCrowd,
    setDensity,
    pickables: () =>
      [...entities.values()].map((e) => {
        if (e.outfit) e.root.updateMatrixWorld(true);
        return e.root;
      }),
    inspect,
    colliders: () => [...entities.values()].map((e) => ({ ...e.body })),
    blockedPlayer: (x, z, y) => Boolean(grid.blocker(playerBody({ x, z, y }))),
    state: () => ({
      density: DENSITY_NAMES[level],
      people: humanCount,
      crowd: {
        visible: 0,
        nearby: 0,
        draws: 0,
        ...crowd?.state(),
        enabled: !!makeCrowd,
        preparing: !!preparation,
        scale,
        target:
          targets.walk + targets.bicycle + targets.scooter + targets.extra,
        extra: [...entities.values()].filter((e) => e.outfit).length,
        queued: schedule.length,
        routes: extraPaths.length,
      },
      densityLevel: level,
      npcEnabled: level > 0,
      propsEnabled: level > 0,
      students: [...entities.values()].filter((e) => e.kind === "walk").length,
      bikes: [...entities.values()].filter((e) => e.kind === "bicycle").length,
      scooters: [...entities.values()].filter((e) => e.kind === "scooter")
        .length,
      cars: [...entities.values()].filter((e) => e.kind === "car").length,
      squirrels: [...entities.values()].filter((e) => e.kind === "squirrel")
        .length,
      props: [...entities.values()].filter((e) => e.kind === "prop").length,
      colliders: entities.size,
      allocatedInstances: instances,
      totalCreated,
      totalDisposed,
      preloadedActorPool: 0,
      pathWorldChecksPerFrame: lastWorldChecks,
      detourWorldChecks,
      detoursStarted,
      detoursCompleted,
      paths: paths.length,
      generatedPaths: paths.filter((p) => p.site).length,
      pendingSpawns: pendingSpawns.size,
      retainedTrips: parked.size,
      positions: [...entities.values()]
        .filter((e) => e.path)
        .map((e) => e.root.position.toArray()),
      entities: [...entities.keys()].map(inspect),
    }),
  };
}
