using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// One tick of player intent. Yaw 0 faces +Z and positive turns right; pitch positive looks up. Radians.
    public struct MoveInput
    {
        /// x = strafe right, y = forwards.
        public Vector2 wish;
        public float yaw, pitch;
        /// Pressed since the last tick.
        public bool jump, dash, slam;
        /// Held.
        public bool grapple, sprint, hang, slide;
    }

    public enum WallKind { Run, Hang }

    /// The flat face of a wall: every point p on it has dot(normal, p) == offset.
    public struct WallPlane
    {
        public Vector3 normal;
        public float offset;
        public bool SameAs(WallPlane o) => Vector3.Dot(normal, o.normal) > 0.95f && Mathf.Abs(offset - o.offset) < 8;
    }

    public struct WallContact
    {
        public WallKind kind;
        public WallPlane plane;
        public float time;
    }

    public struct Dash
    {
        public Vector3 dir;
        public float timeLeft, exitSpeed;
    }

    public struct SlamBounce
    {
        public float timeLeft, speed;
    }

    /// The grappling hook: flies out towards `anchor`, then pulls once it's there.
    public struct Grapple
    {
        public Vector3 anchor;
        /// It will hit something, rather than miss and reel back in.
        public bool hooked;
        public float reach;
        public bool attached;

        public Vector3 Tip(Vector3 eye) => attached ? anchor : eye + (anchor - eye).normalized * reach;
    }

    public struct MovementState
    {
        /// Bottom of the capsule.
        public Vector3 position;
        public Vector3 velocity;
        public bool onGround;
        public WallContact? wall;
        /// The wall last let go of. It can't be grabbed again until landing.
        public WallPlane? lastWall;
        public float coyote, jumpBuffer;
        public int airJumps, wallJumps;
        public bool sliding;
        public float slideCooldown;
        public Dash? dash;
        /// Dash charges; fractions build up between dashes.
        public float stamina;
        /// Ground-slamming: the height it started from.
        public float? slam;
        public SlamBounce? slamBounce;
        public Grapple? grapple;
        /// The grapple button has been let go since the last throw.
        public bool grappleArmed;

        public static MovementState At(Vector3 position) => new()
        {
            position = position,
            stamina = float.MaxValue, // trimmed to the tuning's charges on the first tick
            grappleArmed = true,
        };
    }

    /// Movement as a pure fixed-tick function of (state, input, world). "Collide and slide": sweep the
    /// capsule, stop short of what it hits, drop the velocity into it, sweep again with what's left.
    ///
    /// Each tick is one of, in this order: pulled by the grapple, dashing, slamming, on the ground,
    /// on a wall, in the air.
    public static class Movement
    {
        /// Gap kept between the capsule and every surface.
        const float Skin = 0.1f;
        /// How far below the feet to look for ground. Bigger than Skin.
        const float GroundProbe = 2;
        const int MaxBumps = 4;
        /// Moving away from the ground faster than this means we've left it.
        const float LiftoffSpeed = 1;
        /// An edge is only possible ground if its normal is at least this upward.
        const float EdgeMinNormalY = 0.1f;
        const float WallProbe = 6;
        /// About 20° either side of vertical.
        const float WallMaxNormalY = 0.35f;
        /// Stick away from the wall by more than this (cosine) lets go of it.
        const float WallLeaveDot = 0.6f;
        /// Jumping with the stick further from the wall than this kicks off; less is a hop along it.
        const float WallKickDot = 0.25f;
        /// Pull into the wall during a run, so runs follow bends. Never left in the velocity.
        const float WallStickSpeed = 30;

        static readonly List<Vector3> planes = new(MaxBumps);

        public static MovementState Step(in MovementState state, in MoveInput input, MovementTuning t, float dt)
        {
            if (!(dt > 0) || !IsFinite(input.wish.x + input.wish.y + input.yaw + input.pitch)) return state;

            var body = new Body { radius = t.capsuleRadius, height = Mathf.Max(t.capsuleHeight, 2 * t.capsuleRadius), minGroundY = t.MinGroundNormalY };
            var pos = body.PushOut(state.position);
            var vel = state.velocity;
            var wish = WishVelocity(input, t);

            // An early jump press is remembered for a moment.
            var buffered = Mathf.Max(state.jumpBuffer - dt, 0);
            var wantsJump = input.jump || buffered > 0;
            var jumpBuffer = input.jump ? t.jumpBufferTime : buffered;

            var stamina = Mathf.Min(state.stamina, t.dashCharges);
            if (state.dash == null) stamina = Mathf.Min(stamina + t.dashRecharge * dt, t.dashCharges);

            var ground = body.FindGround(pos, vel);
            var coyote = ground != null ? t.coyoteTime : Mathf.Max(state.coyote - dt, 0);

            // Being pulled by the grapple lifts you off the ground.
            var eye = pos + Vector3.up * t.eyeHeight;
            var grapple = UpdateGrapple(state, input, t, eye, dt, out var grappleArmed);
            var pulling = grapple is { attached: true };
            var hookedNow = pulling && state.grapple is not { attached: true };
            if (pulling) ground = null;

            // Ground slam. Landing one opens a window in which a jump bounces.
            var slam = state.slam;
            var slamBounce = state.slamBounce;
            if (slamBounce is { } old)
            {
                old.timeLeft -= dt;
                slamBounce = old.timeLeft > 0 ? old : null;
            }
            if (ground != null && slam is { } from)
            {
                slam = null;
                slamBounce = SlamBounceFrom(from - pos.y, t);
                vel = Vector3.zero;
            }
            if (input.slam && ground == null && !pulling && slam == null) slam = pos.y;

            var dash = state.dash;
            if (input.dash && dash == null && stamina >= 1 && slam == null && !pulling)
            {
                stamina -= 1;
                dash = new Dash
                {
                    dir = Direction(Flat(wish)) ?? Facing(input.yaw),
                    timeLeft = t.dashTime,
                    exitSpeed = Mathf.Max(Flat(vel).magnitude, t.dashExitSpeed),
                };
            }
            if (slam != null || pulling) dash = null;

            WallContact? wall = null;
            WallPlane? lastWall = null, touching = null;
            if (ground == null)
            {
                if (pulling || slam != null) lastWall = state.lastWall;
                else body.NextWall(state, input, t, pos, dt, out wall, out lastWall, out touching);
            }
            // Starting a run catches a fall and trims a jump, so you go along the wall, not up it.
            if (wall is { kind: WallKind.Run } && state.wall is not { kind: WallKind.Run })
                vel.y = Mathf.Clamp(vel.y, 0, t.wallRunRiseSpeed);
            var airJumps = ground != null || wall != null || hookedNow ? t.airJumps : state.airJumps;
            var wallJumps = ground != null ? t.WallJumpsPerAirtime : state.wallJumps;

            // Sliding. Before jumping, so a slide-hop that lands and jumps on one tick still boosts.
            var slideCooldown = Mathf.Max(state.slideCooldown - dt, 0);
            var flatSpeed = Flat(vel).magnitude;
            var sliding = ground != null && input.slide && flatSpeed >= (state.sliding ? t.slideMinSpeed : t.slideStartSpeed);
            if (sliding && !state.sliding)
            {
                var dir = Direction(Flat(vel)) ?? Direction(Flat(wish)) ?? Facing(input.yaw);
                var speed = Mathf.Max(flatSpeed, t.slideSpeed);
                if (dash is { } dashed)
                {
                    dash = null;
                    dir = dashed.dir;
                    speed = Mathf.Max(speed, t.dashSpeed);
                }
                if (slideCooldown <= 0)
                {
                    speed += t.slideBoost;
                    slideCooldown = t.slideBoostCooldown;
                }
                vel = WithFlat(vel, dir * Mathf.Min(speed, Mathf.Max(t.maxSpeed, flatSpeed)));
            }

            // Jumps, in order: off (or along) a wall you're on, off the ground, off a wall you're
            // touching, then a double jump. Jumping lets go of the grapple.
            if (wantsJump)
            {
                var jumped = false;
                if (pulling)
                {
                    grapple = null;
                    pulling = false;
                }
                if (wall is { } contact)
                {
                    if (wallJumps > 0)
                    {
                        if (t.wallJumps >= 0) wallJumps--;
                        jumped = true;
                        if (contact.kind == WallKind.Run && IsWallHop(wish, contact.plane.normal))
                        {
                            vel.y = t.WallHopSpeed;
                            contact.time = 0;
                            wall = contact;
                        }
                        else
                        {
                            vel = WallJump(vel, contact.plane.normal, t);
                            lastWall = contact.plane;
                            wall = null;
                        }
                    }
                    else
                    {
                        // Out of wall jumps: let go. The double jump below can still fire.
                        lastWall = contact.plane;
                        wall = null;
                    }
                }
                if (!jumped && wall == null)
                {
                    if (ground != null || coyote > 0)
                    {
                        vel.y = t.JumpSpeed;
                        if (slamBounce is { } bounce)
                        {
                            slamBounce = null;
                            vel.y = Mathf.Max(vel.y, bounce.speed);
                        }
                        // Dash jump: keeps most of the dash's speed.
                        if (dash is { } dashed)
                        {
                            dash = null;
                            vel = WithFlat(vel, dashed.dir * Mathf.Max(t.dashJumpSpeed, Flat(vel).magnitude));
                        }
                        ground = null;
                        sliding = false;
                        jumped = true;
                    }
                    else if (touching is { } plane && wallJumps > 0)
                    {
                        if (t.wallJumps >= 0) wallJumps--;
                        vel = WallJump(vel, plane.normal, t);
                        lastWall = plane;
                        dash = null;
                        jumped = true;
                    }
                    else if (airJumps > 0)
                    {
                        vel = AirJump(vel, wish, t);
                        airJumps--;
                        dash = null;
                        jumped = true;
                    }
                }
                if (jumped)
                {
                    jumpBuffer = 0;
                    coyote = 0;
                }
            }

            if (pulling && grapple is { } hook)
            {
                var towards = (hook.anchor - (pos + Vector3.up * t.eyeHeight)).normalized;
                vel = Vector3.MoveTowards(vel, towards * t.grapplePullSpeed, t.grapplePullAccel * dt);
                body.Slide(ref pos, ref vel, dt, false);
            }
            else if (dash is { } dashing)
            {
                var burst = dashing.dir * t.dashSpeed;
                if (ground is { } floor) burst = AlongGround(burst, floor);
                body.Slide(ref pos, ref burst, dt, ground != null);
                if (ground != null) body.SnapDown(ref pos, t.stepHeight);
                // How much of the dash got through (less if it ran into something).
                var free = Mathf.Min(Flat(burst).magnitude / t.dashSpeed, 1);
                dashing.timeLeft -= dt;
                if (dashing.timeLeft > 0)
                {
                    vel = burst;
                    dash = dashing;
                }
                else
                {
                    vel = Flat(dashing.dir) * (dashing.exitSpeed * free);
                    dash = null;
                }
            }
            else if (slam != null)
            {
                vel = Vector3.down * t.slamSpeed;
                body.Slide(ref pos, ref vel, dt, false);
            }
            else if (ground is { } floor)
            {
                var flat = sliding ? SlideMove(Flat(vel), wish, floor, t, dt) : GroundMove(Flat(vel), wish, t, dt);
                var intended = AlongGround(flat, floor);
                var start = pos;
                vel = intended;
                var hitWall = body.Slide(ref pos, ref vel, dt, true);
                // Blocked by something steep: maybe it's a step. Keep whichever try got further.
                if (hitWall)
                {
                    var stepPos = start;
                    var stepVel = intended;
                    if (body.StepUp(ref stepPos, ref stepVel, dt, t.stepHeight)
                        && Flat(stepPos - start).sqrMagnitude > Flat(pos - start).sqrMagnitude + 1e-3f)
                    {
                        pos = stepPos;
                        vel = stepVel;
                    }
                }
                // Stay glued to the ground down ramps and stairs.
                body.SnapDown(ref pos, t.stepHeight);
            }
            else if (wall is { } on)
            {
                var normal = on.plane.normal;
                if (on.kind == WallKind.Hang)
                {
                    var press = -normal * WallStickSpeed;
                    body.Slide(ref pos, ref press, dt, false);
                    vel = Vector3.zero;
                }
                else
                {
                    vel = WallRunVelocity(vel, wish, normal, t, dt);
                    // Half the gravity before the move and half after, like the air case below.
                    vel.y -= t.wallRunGravity * dt * 0.5f;
                    var top = Flat(vel).magnitude;
                    var run = vel - normal * WallStickSpeed;
                    body.Slide(ref pos, ref run, dt, false);
                    // Drop the stick. Contact normals are never perfectly flat, so clipping can add
                    // a sliver of speed; don't let it build up.
                    vel = WithFlat(run, Vector3.ClampMagnitude(Flat(Clip(run, normal)), top));
                    vel.y = Mathf.Max(vel.y - t.wallRunGravity * dt * 0.5f, -t.wallRunFallSpeed);
                }
            }
            else
            {
                vel = WithFlat(vel, AirSteer(Flat(vel), wish, t.airAccel * dt));
                // Split gravity puts every tick exactly on the parabola, whatever the tick rate.
                vel.y -= t.gravity * dt * 0.5f;
                body.Slide(ref pos, ref vel, dt, false);
                vel.y -= t.gravity * dt * 0.5f;
            }

            vel = WithFlat(vel, Vector3.ClampMagnitude(Flat(vel), t.maxSpeed));

            pos = body.PushOut(pos);
            var landed = body.FindGround(pos, vel);
            if (landed is { } under)
            {
                vel = AlongGround(Flat(vel), under);
                wall = null;
                lastWall = null;
                airJumps = t.airJumps;
                wallJumps = t.WallJumpsPerAirtime;
                if (slam is { } fell)
                {
                    slam = null;
                    slamBounce = SlamBounceFrom(fell - pos.y, t);
                    vel = Vector3.zero;
                }
            }
            return new MovementState
            {
                position = pos,
                velocity = vel,
                onGround = landed != null,
                wall = wall,
                lastWall = lastWall,
                coyote = coyote,
                jumpBuffer = jumpBuffer,
                airJumps = airJumps,
                wallJumps = wallJumps,
                sliding = sliding && landed != null,
                slideCooldown = slideCooldown,
                dash = dash,
                stamina = stamina,
                slam = slam,
                slamBounce = slamBounce,
                grapple = grapple,
                grappleArmed = grappleArmed,
            };
        }

        static Grapple? UpdateGrapple(in MovementState state, in MoveInput input, MovementTuning t, Vector3 eye, float dt, out bool armed)
        {
            armed = true;
            if (!input.grapple) return null;
            armed = state.grappleArmed;
            Grapple hook;
            if (state.grapple is { } flying) hook = flying;
            else if (armed)
            {
                armed = false;
                var reach = Aim(input.yaw, input.pitch) * t.grappleRange;
                var hooked = World.CastRay(eye, reach, out var hit);
                hook = new Grapple { anchor = eye + reach * (hooked ? hit.fraction : 1), hooked = hooked };
            }
            else return null;

            var distance = Vector3.Distance(hook.anchor, eye);
            if (hook.attached) return distance <= t.grappleReleaseDistance ? null : hook; // arrived: keep the momentum
            hook.reach += t.grappleHookSpeed * dt;
            if (hook.reach >= distance)
            {
                if (!hook.hooked) return null; // missed: it reels back in
                hook.attached = true;
            }
            return hook;
        }

        static SlamBounce SlamBounceFrom(float fallen, MovementTuning t) => new()
        {
            timeLeft = t.slamBounceTime,
            speed = MovementTuning.LaunchSpeed(t.gravity, Mathf.Min(Mathf.Max(fallen, 0) * t.slamBounceRatio, t.slamBounceMaxHeight)),
        };

        struct Body
        {
            public float radius, height, minGroundY;

            bool Cast(Vector3 feet, Vector3 motion, out Hit hit) => World.CastCapsule(radius, height, feet, motion, out hit);

            public Vector3 PushOut(Vector3 pos) => pos + World.PushOut(radius, height, pos, Skin);

            /// The walkable surface just below the feet, unless we're moving away from it.
            public Vector3? FindGround(Vector3 pos, Vector3 vel)
            {
                if (!Cast(pos, Vector3.down * GroundProbe, out var hit) || !GroundUnder(hit, out var normal, out _)) return null;
                return Vector3.Dot(vel, normal) <= LiftoffSpeed ? normal : null;
            }

            /// On an edge the capsule's contact normal tilts even though the surface is flat, so look
            /// straight down just past the contact, on the solid side, for the real one.
            bool GroundUnder(in Hit hit, out Vector3 normal, out float height)
            {
                normal = hit.normal;
                height = hit.point.y;
                if (hit.normal.y < EdgeMinNormalY) return false;
                var solidSide = -Flat(hit.normal).normalized;
                if (World.CastRay(hit.point + solidSide * 0.25f + Vector3.up, Vector3.down * 2, out var ray) && ray.normal.y >= minGroundY)
                {
                    normal = ray.normal;
                    height = ray.point.y;
                    return true;
                }
                return hit.normal.y >= minGroundY;
            }

            /// Move for `dt`, sliding along whatever's in the way. `grounded` treats surfaces too steep
            /// to stand on as vertical walls. Returns whether it hit one of those.
            public bool Slide(ref Vector3 pos, ref Vector3 vel, float dt, bool grounded)
            {
                var remaining = dt;
                var hitWall = false;
                planes.Clear();
                for (var bump = 0; bump < MaxBumps; bump++)
                {
                    var motion = vel * remaining;
                    var length = motion.magnitude;
                    if (length < 1e-4f) break;
                    if (!Cast(pos, motion, out var hit))
                    {
                        pos += motion;
                        break;
                    }
                    var dir = motion / length;
                    // Stop Skin short, measured along the normal. At a grazing angle that can mean not
                    // moving this bump: the next one slides along the surface.
                    var into = -Vector3.Dot(dir, hit.normal);
                    var travel = Mathf.Max(hit.fraction * length - (into > 1e-3f ? Skin / into : Skin), 0);
                    pos += dir * travel;
                    remaining *= 1 - travel / length;

                    var normal = hit.normal;
                    if (normal.y < minGroundY)
                    {
                        hitWall = true;
                        if (grounded) normal = Direction(Flat(normal)) ?? normal;
                    }
                    planes.Add(normal);
                    vel = ClipToPlanes(vel);
                    if (vel == Vector3.zero) break;
                }
                return hitWall;
            }

            /// Try the move from `stepHeight` higher, then drop back down.
            public bool StepUp(ref Vector3 pos, ref Vector3 vel, float dt, float stepHeight)
            {
                var floor = pos.y;
                var lift = Cast(pos, Vector3.up * stepHeight, out var above) ? Mathf.Max(above.fraction * stepHeight - Skin, 0) : stepHeight;
                if (lift < 1) return false;
                pos += Vector3.up * lift;
                vel = Flat(vel);
                Slide(ref pos, ref vel, dt, true);
                // Check the surface, not the feet: the lip of something taller would ratchet us up it.
                if (!Cast(pos, Vector3.down * (lift + Skin), out var hit) || !GroundUnder(hit, out _, out var top) || top > floor + stepHeight) return false;
                pos += Vector3.down * Mathf.Max(hit.fraction * (lift + Skin) - Skin, 0);
                return true;
            }

            public void SnapDown(ref Vector3 pos, float maxDrop)
            {
                if (Cast(pos, Vector3.down * maxDrop, out var hit) && GroundUnder(hit, out _, out _))
                    pos += Vector3.down * Mathf.Max(hit.fraction * maxDrop - Skin, 0);
            }

            /// The nearest wall beside the capsule, in eight directions plus towards the one we're on.
            WallPlane? FindWall(Vector3 pos, Vector3? hint)
            {
                WallPlane? best = null;
                var nearest = float.MaxValue;
                for (var k = hint == null ? 0 : -1; k < 8; k++)
                {
                    var angle = k * Mathf.PI / 4;
                    var dir = k < 0 ? -hint.Value : new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle));
                    if (!Cast(pos, dir * WallProbe, out var hit) || Mathf.Abs(hit.normal.y) > WallMaxNormalY) continue;
                    // It might only be a corner or a low lip: check with a ray from the body's middle,
                    // which also gives the face's own normal.
                    var towards = -Flat(hit.normal).normalized;
                    if (!World.CastRay(pos + Vector3.up * (height * 0.5f), towards * (radius + WallProbe + 1), out var ray)) continue;
                    if (Mathf.Abs(ray.normal.y) > WallMaxNormalY || Direction(Flat(ray.normal)) is not { } normal) continue;
                    if (hit.fraction >= nearest) continue;
                    nearest = hit.fraction;
                    best = new WallPlane { normal = normal, offset = Vector3.Dot(normal, ray.point) };
                }
                return best;
            }

            /// Keep, start, switch or let go of a wall-run or hang.
            public void NextWall(in MovementState state, in MoveInput input, MovementTuning t, Vector3 pos, float dt,
                out WallContact? contact, out WallPlane? lastWall, out WallPlane? touching)
            {
                touching = FindWall(pos, state.wall?.plane.normal);
                contact = null;
                lastWall = state.lastWall;
                var wish = WishVelocity(input, t).normalized;
                var canRun = touching is { } p
                    && AlongWall(state.velocity, p.normal).magnitude >= t.wallRunMinSpeed
                    && Vector3.Dot(wish, p.normal) <= WallLeaveDot;

                if (state.wall is { } current)
                {
                    if (touching is { } plane)
                    {
                        var time = current.time + dt;
                        if (current.kind == WallKind.Hang)
                        {
                            if (input.hang && time <= t.wallHangMaxTime) contact = new WallContact { kind = WallKind.Hang, plane = plane, time = time };
                        }
                        else if (input.hang) contact = new WallContact { kind = WallKind.Hang, plane = plane };
                        else if (time <= t.wallRunMaxTime && canRun) contact = new WallContact { kind = WallKind.Run, plane = plane, time = time };
                    }
                    if (contact == null) lastWall = current.plane;
                    return;
                }

                if (touching is not { } found || (state.lastWall is { } last && last.SameAs(found)) || !ClearOfGround(pos, t.wallMinHeight)) return;
                if (input.hang) contact = new WallContact { kind = WallKind.Hang, plane = found };
                else if (canRun) contact = new WallContact { kind = WallKind.Run, plane = found };
            }

            bool ClearOfGround(Vector3 pos, float distance) => !Cast(pos, Vector3.down * distance, out var hit) || !GroundUnder(hit, out _, out _);
        }

        static Vector3 WishVelocity(in MoveInput input, MovementTuning t)
        {
            var wish = Vector2.ClampMagnitude(input.wish, 1);
            var right = new Vector3(Mathf.Cos(input.yaw), 0, -Mathf.Sin(input.yaw));
            return (right * wish.x + Facing(input.yaw) * wish.y) * (input.sprint && wish.y > 0 ? t.sprintSpeed : t.walkSpeed);
        }

        /// Across the stick: always braked at groundAccel, so turning doesn't drift. Along it: up to the
        /// wished-for speed, with any extra carried-in speed bleeding off slowly.
        public static Vector3 GroundMove(Vector3 current, Vector3 wish, MovementTuning t, float dt)
        {
            if (wish == Vector3.zero) return Vector3.MoveTowards(current, Vector3.zero, t.groundFriction * dt);
            var dir = wish.normalized;
            var top = wish.magnitude;
            var along = Vector3.Dot(current, dir);
            var across = Vector3.MoveTowards(current - dir * along, Vector3.zero, t.groundAccel * dt);
            along = along > top ? Mathf.Max(along - t.overspeedDecel * dt, top) : Mathf.Min(along + t.groundAccel * dt, top);
            return dir * along + across;
        }

        /// Low friction, steering that never adds speed, and slopes that speed you up going down.
        static Vector3 SlideMove(Vector3 current, Vector3 wish, Vector3 normal, MovementTuning t, float dt)
        {
            var moved = Vector3.MoveTowards(current, Vector3.zero, t.slideFriction * dt);
            if (Direction(wish) is { } dir) moved = Vector3.ClampMagnitude(moved + dir * (t.slideSteer * dt), moved.magnitude);
            // Gravity along the slope is g·sinθ; its flat part is g·sinθ·cosθ, downhill.
            return moved + Flat(normal) * (normal.y * t.gravity * dt);
        }

        public static Vector3 AirJump(Vector3 vel, Vector3 wish, MovementTuning t)
        {
            var flat = Flat(vel);
            if (Direction(wish) is { } dir) flat = Vector3.Lerp(flat, dir * Mathf.Max(flat.magnitude, wish.magnitude), t.airJumpRedirect);
            return flat + Vector3.up * t.AirJumpSpeed;
        }

        static Vector3 WallRunVelocity(Vector3 vel, Vector3 wish, Vector3 normal, MovementTuning t, float dt)
        {
            var along = AlongWall(vel, normal);
            var dir = along.normalized;
            var speed = along.magnitude;
            var rate = t.wallRunAccel * dt;
            if (Vector3.Dot(wish, dir) <= 0) speed = Mathf.Max(speed - rate, 0);
            else if (speed < t.wallRunSpeed) speed = Mathf.Min(speed + rate, t.wallRunSpeed);
            return dir * speed + Vector3.up * vel.y;
        }

        static bool IsWallHop(Vector3 wish, Vector3 normal) => Direction(wish) is { } dir && Vector3.Dot(dir, normal) < WallKickDot;

        public static Vector3 WallJump(Vector3 vel, Vector3 normal, MovementTuning t) => AlongWall(vel, normal) + normal * t.wallJumpPush + Vector3.up * t.JumpSpeed;

        static Vector3 AlongWall(Vector3 v, Vector3 normal)
        {
            var flat = Flat(v);
            return flat - normal * Vector3.Dot(flat, normal);
        }

        /// Steers without ever going faster than the current or the wished-for speed.
        static Vector3 AirSteer(Vector3 current, Vector3 wish, float accel) =>
            wish == Vector3.zero ? current : Vector3.ClampMagnitude(current + wish.normalized * accel, Mathf.Max(current.magnitude, wish.magnitude));

        public static Vector3 Facing(float yaw) => new(Mathf.Sin(yaw), 0, Mathf.Cos(yaw));

        public static Vector3 Aim(float yaw, float pitch) => Facing(yaw) * Mathf.Cos(pitch) + Vector3.up * Mathf.Sin(pitch);

        public static Vector3 Flat(Vector3 v) => new(v.x, 0, v.z);

        static Vector3 WithFlat(Vector3 v, Vector3 flat) => new(flat.x, v.y, flat.z);

        static Vector3? Direction(Vector3 v) => v.sqrMagnitude > 1e-10f ? v.normalized : null;

        /// Tilt a flat velocity along a slope, keeping its horizontal part.
        static Vector3 AlongGround(Vector3 flat, Vector3 normal) => flat - Vector3.up * (Vector3.Dot(flat, normal) / normal.y);

        static Vector3 Clip(Vector3 v, Vector3 normal) => v - normal * Mathf.Min(Vector3.Dot(v, normal), 0);

        /// Slide along the surfaces hit this tick: one if it's enough, else the crease of two, else stop.
        static Vector3 ClipToPlanes(Vector3 vel)
        {
            for (var i = planes.Count - 1; i >= 0; i--)
            {
                var v = Clip(vel, planes[i]);
                if (!PushesInto(v, i, i)) return v;
            }
            for (var i = 0; i < planes.Count; i++)
            for (var j = i + 1; j < planes.Count; j++)
            {
                var crease = Vector3.Cross(planes[i], planes[j]).normalized;
                var v = crease * Vector3.Dot(vel, crease);
                if (!PushesInto(v, i, j)) return v;
            }
            return Vector3.zero;
        }

        static bool PushesInto(Vector3 v, int skipA, int skipB)
        {
            for (var k = 0; k < planes.Count; k++)
                if (k != skipA && k != skipB && Vector3.Dot(v, planes[k]) < -1e-3f)
                    return true;
            return false;
        }

        static bool IsFinite(float x) => !float.IsNaN(x) && !float.IsInfinity(x);
    }
}
