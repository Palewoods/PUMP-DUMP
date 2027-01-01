using UnityEngine;
using UnityEngine.Rendering;

namespace PumpDump
{
    /// The player: feeds actions into Movement.Step every tick, and places the camera and
    /// the zombie's body every frame.
    public class Player : MonoBehaviour
    {
        const float SpeedView = 14, DashView = 12;
        const float KillHeight = -2000, SlideDrop = 28, DyingDrop = 40, WallLean = 8, Ease = 12;
        /// The third-person camera, from the eyes: over the right shoulder, so the body isn't on the crosshair.
        static readonly Vector3 Behind = new(30, 16, -130);

        MovementState state;
        Vector3 previous, start;
        /// Where you last stood, looked at a few times a second.
        Vector3 footing;
        int stood;
        float yaw, pitch;
        bool thirdPerson;
        public bool SeesSelf => thirdPerson;
        /// Camera easing: hidden steps, lean, widening, slide, dash; and how hard it's shaken and kicked.
        float step, roll, wide, drop, dash, shake, kick;
        /// How far over you still are from coming through a doorway that was, in degrees.
        float tilt;
        /// How fast you were going up last tick.
        float falling;
        /// Steps taken: a foot comes down at each whole one. What you hold dips with them, see Held.
        public float Steps { get; private set; }
        bool wasDashing, wasSlamming;
        MovementTuning tuning;
        Camera view;
        Actor body;
        Renderer skin;

        public MovementState State => state;
        public Vector3 EyePosition => state.position + Vector3.up * (Kit.I.movement.eyeHeight - drop);
        /// Where shots come from and go: the camera, without the shaking.
        public Transform Eye { get; private set; }
        public float Yaw => yaw;
        public float Stamina => Mathf.Min(state.stamina, Kit.I.movement.dashCharges);
        /// 1 in a dash, fading after.
        public float Rush { get; private set; }

        public static Player Create()
        {
            var player = new GameObject("Player").AddComponent<Player>();
            player.Eye = new GameObject("Eye").transform;
            player.view = Camera.main;
            player.view.transform.SetParent(player.Eye, false);
            player.view.transform.localPosition = Vector3.zero;
            player.view.nearClipPlane = 1;
            player.view.farClipPlane = 20000;
            Held.Create(player.view);
            player.tuning = Instantiate(Kit.I.movement);
            player.body = Instantiate(Kit.I.zombie).AddComponent<Actor>();
            player.skin = player.body.GetComponentInChildren<Renderer>();
            return player;
        }

        /// Standing still at a level's start.
        public void Place(Vector3 at, float turn = 0, float tilt = 0)
        {
            start = at;
            state = MovementState.At(at);
            previous = at;
            yaw = turn;
            pitch = tilt;
            step = roll = wide = drop = dash = shake = kick = Rush = this.tilt = 0;
        }

        /// Where falling out of the world, or asking to, puts you.
        public Vector3 Home { set => start = value; }

        /// How far what you're standing on leans, in degrees: only your eyes feel it.
        public float Sway { get; set; }

        /// Turns your head towards something, whatever your hands want: `pull` is how hard, 0..1.
        public void Gaze(Vector3 at, float pull)
        {
            var to = at - Eye.position;
            yaw = Mathf.LerpAngle(yaw * Mathf.Rad2Deg, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, pull) * Mathf.Deg2Rad;
            pitch = Mathf.Lerp(pitch, Mathf.Atan2(to.y, Movement.Flat(to).magnitude), pull);
        }

        /// Added straight to your velocity.
        public void Shove(Vector3 push) => state.velocity += push;
        /// What you're standing on has moved, and turned by so many degrees.
        public void Carry(Vector3 by, float turn)
        {
            state.position += by;
            previous += by;
            yaw += turn * Mathf.Deg2Rad;
        }
        public void Shake(float amount) => shake = Mathf.Max(shake, amount);
        public void Kick(float amount) => kick = Mathf.Clamp(kick + amount, -2, 2);
        /// A kill gives a dash back.
        public void Refill() => state.stamina = Mathf.Min(Stamina + 1, Kit.I.movement.dashCharges);

        /// Held where you are: nothing of the last step left over for your eyes to slide along.
        public void Still()
        {
            previous = state.position;
            state.velocity = Vector3.zero;
        }

        public void Tick(float dt)
        {
            Quicken(Game.I.Boosts.speed);
            var input = Game.I.Dying ? new MoveInput { yaw = yaw, pitch = pitch } : new MoveInput
            {
                wish = GameInput.Move(), yaw = yaw, pitch = pitch,
                jump = GameInput.Pressed(Act.Jump), dash = GameInput.Pressed(Act.Dash), slam = GameInput.Pressed(Act.Slide),
                hang = GameInput.Held(Act.Hang) && !Game.I.Both, slide = GameInput.Held(Act.Slide),
            };
            var grounded = state.onGround;
            previous = state.position;
            state = Movement.Step(state, input, tuning, dt);
            if (Portal.All.Count > 0) Pass();
            // A step moves the feet all at once: move the camera's start too, and ease the rest out.
            if (grounded && state.onGround)
            {
                var snap = state.position.y - previous.y - state.velocity.y * dt;
                if (Mathf.Abs(snap) > 1)
                {
                    previous.y += snap;
                    step = Mathf.Clamp(step - snap, -2 * tuning.stepHeight, 2 * tuning.stepHeight);
                }
            }
            if (state.onGround && stood++ % 20 == 0) footing = state.position;
            if (GameInput.Pressed(Act.Restart) || state.position.y < KillHeight) Place(start);
            else if (Lost()) state = MovementState.At(previous = footing);
            if (GameInput.Pressed(Act.View)) thirdPerson = !thirdPerson;

            bool dashing = state.dash != null, slamming = state.slam != null;
            if (!grounded && state.onGround && falling < -260 && state.slam == null && !wasSlamming) Sfx.Play("Land", Mathf.Clamp(-falling / 900, 0.4f, 1));
            falling = state.velocity.y;
            if (dashing && !wasDashing) Sfx.Play("Whoosh");
            if (wasSlamming && !slamming)
            {
                Sfx.Play("Thud");
                Shake(0.8f);
                for (var i = 0; i < 10; i++) Fx.I.Smoke(state.position + Quaternion.Euler(0, i * 36, 0) * Vector3.forward * 34, 40);
            }
            (wasDashing, wasSlamming) = (dashing, slamming);
        }

        /// Out of the world: well below where you stood, with nothing under you and no doorway down there either.
        bool Lost() => !state.onGround && state.position.y < footing.y - 300 && !World.CastRay(state.position, Vector3.down * 20000, out _) && !Portal.On(EyePosition, Vector3.down * 20000, out _);

        /// Through a doorway, if your eyes went through one: out of the other, looking the same way as far as that can tell. The
        /// floor may well be somewhere else. You come down on it.
        void Pass()
        {
            var up = Vector3.up * (tuning.eyeHeight + step - drop);
            var eye = previous + up;
            if (Portal.On(eye, state.position - previous, out _) is not { } portal) return;
            Through(portal.Turn, portal.Beyond, portal.Growth);
            portal.used?.Invoke();
        }

        /// All at once somewhere else, and turned by so much. You go on the way you were going.
        public void Through(Quaternion turn, System.Func<Vector3, Vector3> beyond, float growth = 1)
        {
            var up = Vector3.up * (tuning.eyeHeight + step - drop);
            var eye = previous + up;
            var facing = turn * Quaternion.Euler(-pitch * Mathf.Rad2Deg, yaw * Mathf.Rad2Deg, tilt);
            var ahead = facing * Vector3.forward;
            var flat = Movement.Flat(ahead);
            if (flat.magnitude > 0.02f) yaw = Mathf.Repeat(Mathf.Atan2(flat.x, flat.z), 2 * Mathf.PI);
            pitch = Mathf.Clamp(Mathf.Asin(Mathf.Clamp(ahead.y, -1, 1)), -Mathf.PI / 2 + 0.01f, Mathf.PI / 2 - 0.01f);
            tilt = Vector3.SignedAngle(Quaternion.Euler(-pitch * Mathf.Rad2Deg, yaw * Mathf.Rad2Deg, 0) * Vector3.up, facing * Vector3.up, ahead);

            Vector3 was = beyond(eye), now = beyond(state.position + up);
            var feet = now - up;
            // Your feet go where there's a floor for them, and your eyes catch up.
            var reach = tuning.eyeHeight * Mathf.Max(growth, 1) + 8;
            if (World.CastRay(now, Vector3.down * reach, out var floor))
            {
                var on = now.y - floor.fraction * reach + 0.2f;
                if (on > feet.y || growth > 1.01f)
                {
                    step += feet.y - on;
                    feet.y = on;
                }
            }
            previous = feet - (now - was);
            state.velocity = turn * state.velocity;
            if (state.slam != null) state.slam = state.slam + feet.y - state.position.y;
            if (state.dash is { } dashed)
            {
                dashed.dir = Movement.Flat(turn * dashed.dir).normalized;
                state.dash = dashed.dir == Vector3.zero ? null : dashed;
            }
            (state.wall, state.lastWall) = (null, null);
            state.position = feet;
        }

        /// The heart rate makes every way of moving faster.
        void Quicken(float by)
        {
            var t = Kit.I.movement;
            tuning.walkSpeed = t.walkSpeed * by;
            tuning.sprintSpeed = t.sprintSpeed * by;
            tuning.slideSpeed = t.slideSpeed * by;
            tuning.wallRunSpeed = t.wallRunSpeed * by;
            tuning.dashSpeed = t.dashSpeed * by;
            tuning.dashExitSpeed = t.dashExitSpeed * by;
            tuning.maxSpeed = t.maxSpeed * by;
        }

        void Update()
        {
            if (!Game.I.Playing) return;
            var turn = GameInput.Look(Time.unscaledDeltaTime);
            yaw = Mathf.Repeat(yaw + turn.x, 2 * Mathf.PI);
            pitch = Mathf.Clamp(pitch + turn.y, -Mathf.PI / 2 + 0.01f, Mathf.PI / 2 - 0.01f);
        }

        void LateUpdate()
        {
            var dt = Time.deltaTime;
            var ease = 1 - Mathf.Exp(-Ease * dt);
            step -= step * ease;
            var right = new Vector3(Mathf.Cos(yaw), 0, -Mathf.Sin(yaw));
            var lean = state.wall is { kind: WallKind.Run } wall ? -Vector3.Dot(wall.plane.normal, right) * WallLean * Mathf.Clamp01(3 * (1 - wall.time / tuning.wallRunMaxTime)) : 0; // upright again as you slip
            if (Game.I.Dying) lean = 14; // down, and going over
            roll += (lean - roll) * ease;
            tilt *= Mathf.Exp(-4.5f * dt);
            var speed = Movement.Flat(state.velocity).magnitude;
            // Feet: on the floor or along a wall, but not while sliding.
            if (Game.I.Playing && (state.wall != null || (state.onGround && !state.sliding)))
            {
                var before = Mathf.Floor(Steps);
                Steps += Actor.Cadence(speed) * dt;
                if (Mathf.Floor(Steps) > before) Sfx.Play("Step", state.wall != null ? 0.9f : 0.65f, 0.12f);
            }
            var fast = Mathf.Sqrt(Mathf.Clamp01((speed - tuning.walkSpeed) / (tuning.maxSpeed - tuning.walkSpeed)));
            wide += (fast * SpeedView - wide) * ease;
            drop += ((Game.I.Dying ? DyingDrop : state.sliding ? SlideDrop : 0) - drop) * ease;
            dash = state.dash != null ? 1 : dash * Mathf.Exp(-7 * dt);
            Rush = state.dash != null ? 1 : Rush * Mathf.Exp(-6 * dt);
            shake = Mathf.MoveTowards(shake, 0, dt * 2.4f);
            kick *= Mathf.Exp(-11 * dt);

            var feet = Vector3.Lerp(previous, state.position, Game.Blend);
            Eye.SetPositionAndRotation(feet + Vector3.up * (tuning.eyeHeight + step - drop), Quaternion.Euler(-pitch * Mathf.Rad2Deg, yaw * Mathf.Rad2Deg, roll + Sway + tilt));
            var ritual = Game.I.Ritual;
            skin.enabled = !ritual;
            if (ritual) Eye.SetPositionAndRotation(ritual.At, ritual.Turn);
            else if (Game.I.Eyes is { } eyes) Eye.SetPositionAndRotation(eyes.at, eyes.turn);
            else if (thirdPerson)
            {
                // Pulled back behind the head, stopping short of walls.
                var back = Eye.rotation * Behind;
                Eye.position += back * (World.CastRay(Eye.position, back, out var hit) ? Mathf.Max(hit.fraction - 8 / back.magnitude, 0) : 1);
            }
            float t = Time.time * 23, much = shake * shake * 3.2f * Settings.Shake.Value;
            view.transform.localRotation = Quaternion.Euler((Mathf.PerlinNoise(t, 0) - 0.5f) * 2 * much - kick * 1.6f * Settings.Shake.Value, (Mathf.PerlinNoise(0, t) - 0.5f) * 2 * much, (Mathf.PerlinNoise(t, 9) - 0.5f) * 2 * much);
            view.fieldOfView = ritual ? Ritual.Lens : Settings.Lens + (wide + dash * DashView) * Settings.Stretch.Value;

            body.transform.SetPositionAndRotation(feet, Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0));
            body.speed = speed;
            body.grounded = state.onGround;
            body.sliding = state.sliding;
            body.aim = pitch * Mathf.Rad2Deg;
            body.kick = Mathf.Clamp01(kick);
            // Looking out of its eyes, all you see of it is its shadow.
            skin.shadowCastingMode = thirdPerson ? ShadowCastingMode.On : ShadowCastingMode.ShadowsOnly;
            Portal.Draw(view, skin);
        }
    }
}
