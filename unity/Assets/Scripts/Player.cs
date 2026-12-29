using UnityEngine;
using UnityEngine.Rendering;

namespace PumpDump
{
    /// The player: feeds actions into Movement.Step every tick, and places the camera, the grappling
    /// rope and the zombie's body every frame.
    public class Player : MonoBehaviour
    {
        const float SpeedView = 14, DashView = 12;
        const float KillHeight = -2000, SlideDrop = 28, WallLean = 8, Ease = 12;
        /// The third-person camera, from the eyes: over the right shoulder, so the body isn't on the crosshair.
        static readonly Vector3 Behind = new(30, 16, -130);
        static readonly Vector3 RopeHand = new(-6, -6, 10);

        MovementState state;
        Vector3 previous, start;
        float yaw, pitch;
        bool thirdPerson;
        public bool SeesSelf => thirdPerson;
        /// Camera easing: hidden steps, lean, widening, slide, dash; and how hard it's shaken and kicked.
        float step, roll, wide, drop, dash, shake, kick;
        /// Since the last footstep, and how fast you were going up last tick.
        float walked, falling;
        bool wasOut, wasHooked, wasDashing, wasSlamming;
        MovementTuning tuning;
        Camera view;
        Actor body;
        Renderer skin;
        LineRenderer rope;
        Transform hook;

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
            player.rope = new GameObject("Rope").AddComponent<LineRenderer>();
            player.rope.sharedMaterial = Kit.I.rope;
            player.rope.widthMultiplier = 1.4f;
            player.hook = Instantiate(Kit.I.bits.transform.Find("Hook"));
            player.hook.localScale *= 1.6f;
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
            step = roll = wide = drop = dash = shake = kick = Rush = 0;
        }

        /// How far what you're standing on leans, in degrees: only your eyes feel it.
        public float Sway { get; set; }

        /// Added straight to your velocity.
        public void Shove(Vector3 push) => state.velocity += push;
        public void Shake(float amount) => shake = Mathf.Max(shake, amount);
        public void Kick(float amount) => kick = Mathf.Clamp(kick + amount, -2, 2);
        /// A kill gives a dash back.
        public void Refill() => state.stamina = Mathf.Min(Stamina + 1, Kit.I.movement.dashCharges);

        public void Tick(float dt)
        {
            Quicken(Game.I.Boosts.speed);
            var input = new MoveInput
            {
                wish = GameInput.Move(), yaw = yaw, pitch = pitch,
                jump = GameInput.Pressed(Act.Jump), dash = GameInput.Pressed(Act.Dash), slam = GameInput.Pressed(Act.Slide),
                grapple = GameInput.Held(Act.Grapple), hang = GameInput.Held(Act.Hang), slide = GameInput.Held(Act.Slide),
            };
            var grounded = state.onGround;
            previous = state.position;
            state = Movement.Step(state, input, tuning, dt);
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
            if (GameInput.Pressed(Act.Restart) || state.position.y < KillHeight) Place(start);
            if (GameInput.Pressed(Act.View)) thirdPerson = !thirdPerson;

            bool isOut = state.grapple != null, hooked = state.grapple is { attached: true }, dashing = state.dash != null, slamming = state.slam != null;
            var pace = Movement.Flat(state.velocity).magnitude;
            if (!grounded && state.onGround && falling < -260 && state.slam == null && !wasSlamming) Sfx.Play("Land", Mathf.Clamp(-falling / 900, 0.4f, 1));
            falling = state.velocity.y;
            // Feet: on the floor or along a wall, but not while sliding.
            if (state.wall != null || (state.onGround && !state.sliding)) walked += pace * dt;
            if (walked > 165)
            {
                walked = 0;
                Sfx.Play("Step", state.wall != null ? 0.9f : 0.65f, 0.12f);
            }
            if ((isOut && !wasOut) || (dashing && !wasDashing)) Sfx.Play("Whoosh");
            if (hooked && !wasHooked) Sfx.Play("Clank");
            if (wasSlamming && !slamming)
            {
                Sfx.Play("Thud");
                Shake(0.8f);
                for (var i = 0; i < 10; i++) Fx.I.Smoke(state.position + Quaternion.Euler(0, i * 36, 0) * Vector3.forward * 34, 40);
            }
            (wasOut, wasHooked, wasDashing, wasSlamming) = (isOut, hooked, dashing, slamming);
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
            var turn = GameInput.Look(Time.deltaTime);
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
            roll += (lean - roll) * ease;
            var speed = Movement.Flat(state.velocity).magnitude;
            var fast = Mathf.Sqrt(Mathf.Clamp01((speed - tuning.walkSpeed) / (tuning.maxSpeed - tuning.walkSpeed)));
            wide += (fast * SpeedView - wide) * ease;
            drop += ((state.sliding ? SlideDrop : 0) - drop) * ease;
            dash = state.dash != null ? 1 : dash * Mathf.Exp(-7 * dt);
            Rush = state.dash != null ? 1 : Rush * Mathf.Exp(-6 * dt);
            shake = Mathf.MoveTowards(shake, 0, dt * 2.4f);
            kick *= Mathf.Exp(-11 * dt);

            var feet = Vector3.Lerp(previous, state.position, Game.Blend);
            Eye.SetPositionAndRotation(feet + Vector3.up * (tuning.eyeHeight + step - drop), Quaternion.Euler(-pitch * Mathf.Rad2Deg, yaw * Mathf.Rad2Deg, roll + Sway));
            var ritual = Game.I.Ritual;
            skin.enabled = !ritual;
            if (ritual) Eye.SetPositionAndRotation(ritual.At, ritual.Turn);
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

            rope.enabled = state.grapple != null;
            hook.gameObject.SetActive(rope.enabled);
            if (state.grapple is not { } grapple) return;
            var tip = grapple.Tip(Eye.position);
            var hand = Eye.TransformPoint(RopeHand);
            rope.SetPosition(0, hand);
            rope.SetPosition(1, tip);
            if ((tip - hand).sqrMagnitude > 1) hook.SetPositionAndRotation(tip, Quaternion.LookRotation(tip - hand));
        }
    }
}
