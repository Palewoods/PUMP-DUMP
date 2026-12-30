using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Human Resources: what the firm does with the people it lets go. There's a hole in the middle of the floor, and it's in it.
    public static partial class Levels
    {
        /// The pit's half width, the hall's, and its middle.
        public const float Pit = 380, Atrium = 900, PitAt = -1500;

        static Floor HumanResources => new()
        {
            name = "3  HUMAN RESOURCES", words = "THIRD FLOOR. NOBODY'S EVER REALLY LET GO. WE JUST MOVE THEM AROUND",
            along = 12000, end = PitAt - Atrium - Thick - Tower.Deep, kind = typeof(Giant), build = BuildResources, music = "Foundry",
            staff = new (int, Vector3)[] { (19, V(-820, 0, PitAt - 820)), (19, V(820, 0, PitAt - 820)), (20, V(-820, 0, PitAt + 820)), (20, V(820, 0, PitAt + 820)) },
            stops = new[] { V(0, 1, -380) },
            mood = Dim(new(0.075f, 0.035f, 0.03f), new(0.62f, 0.5f, 0.46f), new(1, 0.68f, 0.44f), 13, 1900),
        };

        static void BuildResources(LevelBuilder b)
        {
            var ink = new Color(0.06f, 0.05f, 0.05f);
            var red = new Color(0.5f, 0.05f, 0.04f);
            const float near = PitAt + Atrium, far = PitAt - Atrium, High = 1100;
            // The waiting area.
            b.Room(-200, 200, 0, 150, -Tower.Deep - Thick, near + 16, Surface.Carpet, Surface.Veneer, Surface.Ceiling, new Way('n', 0), new Way('f', 0));
            b.Model("LiftFrame", V(0, 0, -Tower.Deep - Thick));
            foreach (var s in new[] { -1, 1 }) b.Thing("Bench", V(s * 176, 0, -330), new(130, 26, 30), -s * 90);
            b.Thing("OfficePlant", V(-170, 0, -540), new(24, 50, 24));
            b.Thing("Cooler", V(170, 0, -540), new(16, 58, 16), -90);
            b.Strip(V(0, 150, -330));
            b.Words("EXIT INTERVIEWS\nTHIS WAY", V(-200, 90, -200), Vector3.right, 13, ink);
            b.Words("IT REMEMBERS YOUR NAME.\nIT REMEMBERS EVERYBODY'S", V(200, 90, -460), Vector3.left, 9, red);

            // The hall, and the hole in it.
            b.Ground(V(-Atrium, 0, near), V(Atrium, -40, far), Surface.Concrete, Surface.Tiles, (V(-Pit, 0, PitAt + Pit), V(Pit, -40, PitAt - Pit)));
            foreach (var (side, from, to, face) in new[] { ('n', -Atrium - 16, Atrium + 16, near), ('f', -Atrium - 16, Atrium + 16, far), ('w', far, near, -Atrium), ('e', far, near, Atrium) })
            {
                b.Wall(side, from, to, face, 0, High, Surface.Slabs, side is 'n' or 'f' ? new[] { new Way(side, 0) } : System.Array.Empty<Way>());
                // And down.
                var (a, c, at) = side is 'n' or 'f' ? (-Pit, Pit, side == 'n' ? PitAt + Pit : PitAt - Pit) : (PitAt - Pit, PitAt + Pit, side == 'w' ? -Pit : Pit);
                b.Wall(side, a - 16, c + 16, at, -900, 860, Surface.Brick);
            }
            b.Box(V(-Pit, -916, PitAt + Pit), V(Pit, -900, PitAt - Pit), Surface.Carpet, Surface.Carpet, false);
            foreach (var s in new[] { -1, 1 })
            {
                b.Trim(V(s * Pit, 0, PitAt + Pit + 26), V(s * (Pit + 26), 1.2f, PitAt - Pit - 26), Surface.Hazard, Surface.Hazard);
                b.Trim(V(-Pit, 0, PitAt + s * Pit), V(Pit, 1.2f, PitAt + s * (Pit + 26)), Surface.Hazard, Surface.Hazard);
                foreach (var e in new[] { -1, 1 })
                {
                    // Something to get behind, and somebody's floor above.
                    b.Box(V(s * 610 - 45, 0, PitAt + e * 610 + 45), V(s * 610 + 45, High, PitAt + e * 610 - 45), Surface.Slabs, Surface.Slabs);
                    b.Light(V(s * 760, 330, PitAt + e * 760));
                    b.Light(V(s * 520, 330, PitAt + e * 200));
                }
                b.Trim(V(s * Atrium, 420, near), V(s * (Atrium - 90), 440, far), Surface.Slabs, Surface.Carpet);
                b.Trim(V(s * Atrium, 760, near), V(s * (Atrium - 90), 780, far), Surface.Slabs, Surface.Carpet);
                for (var k = 0; k < 4; k++)
                {
                    b.Thing("Cabinet", V(s * (Atrium - 16), 0, PitAt - 420 - 21 * k), new(20, 54, 28), -s * 90);
                    b.Thing("Cabinet", V(s * (Atrium - 16), 0, PitAt + 480 - 21 * k), new(20, 54, 28), -s * 90);
                }
                b.Words(s < 0 ? "WE'RE A FAMILY" : "PEOPLE ARE OUR BIGGEST ASSET", V(s * Atrium, 250, PitAt), Vector3.left * s, 40, red);
            }
            b.Light(V(0, -300, PitAt));
            b.Model("LiftFrame", V(0, 0, near), 180);
            b.Model("LiftFrame", V(0, 0, far), 180);
        }
    }

    /// The fight: it leans out over the floor and puts its hands down on you. Hit its hands when they're down, and its face whenever
    /// you can see it.
    public class Giant : Storey
    {
        const float Full = 5200, Rise = 4.2f, SlamWarn = 1.05f, SlamDown = 1.5f, SlamReach = 135, SlamHurt = 30, SweepWarn = 1.1f, SweepTime = 1.5f, SweepHurt = 24;
        /// How far its shoulders are out from its middle, and how long each half of an arm is.
        const float Shoulder = 215, Half = 470;

        enum Act_ { Away, Rising, Idle, Slam, Sweep, Memo, Dying, Dead }
        Act_ doing = Act_.Away;
        float health = Full, t, wait, turn, flinch;
        int phase, count, side;
        Transform root, body, head;
        readonly Transform[] upper = new Transform[2], fore = new Transform[2], hand = new Transform[2];
        readonly Vector3[] want = new Vector3[2], at = new Vector3[2];
        readonly float[] flat = new float[2];
        Vector3 aim;
        float sweepFrom, sweepTo;
        bool struck, thrown;
        Bit face;
        readonly Bit[] palms = new Bit[2];
        Light eyes;
        Transform shade;

        /// A part of it that can be shot.
        class Bit : Target
        {
            public Giant of;
            public Transform on;
            public Vector3 off;
            public float counts = 1;
            public override bool Alive => of && of.doing is not (Act_.Away or Act_.Dying or Act_.Dead) && on.position.y > -150;
            public override Vector3 Feet => on.TransformPoint(off) - Vector3.up * half.y;
            public override void Damage(float amount, Vector3 direction, Wound wound) => of.Hurt(amount * counts, Middle - direction * half.x, direction);
        }

        public override (string, float)? Bar => doing is Act_.Away or Act_.Dead ? null : ("HUMAN RESOURCES", health / Full);
        public override bool Done => doing == Act_.Dead;

        Vector3 Pit => At(0, 0, Levels.PitAt);

        public override void Prepare()
        {
            root = new GameObject("Body").transform;
            root.SetParent(transform, false);
            root.position = Pit + Vector3.down * 900;
            Transform Part(string name, Transform on)
            {
                var part = new GameObject(name).transform;
                part.SetParent(on, false);
                Instantiate(Kit.I.Prop(name), part);
                return part;
            }
            body = Part("GiantBody", root);
            head = Part("GiantHead", root);
            for (var i = 0; i < 2; i++)
            {
                (upper[i], fore[i], hand[i]) = (Part("GiantUpper", root), Part("GiantFore", root), Part("GiantHand", root));
                if (i == 0) hand[i].localScale = new(-1, 1, 1);
                palms[i] = Make(hand[i], new(0, 30, 90), new(75, 60, 95), 0.5f);
            }
            face = Make(head, new(0, 70, 30), new(88, 105, 88), 1);
            eyes = new GameObject("Eyes").AddComponent<Light>();
            eyes.transform.SetParent(head, false);
            eyes.transform.localPosition = new(0, 90, 160);
            (eyes.color, eyes.range, eyes.intensity) = (new(1, 0.8f, 0.6f), 900, Fx.Bright(1.1f));
            // Where a hand's about to be.
            var dark = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Destroy(dark.GetComponent<Collider>());
            shade = dark.transform;
            shade.SetParent(transform, false);
            shade.rotation = Quaternion.Euler(90, 0, 0);
            var r = dark.GetComponent<Renderer>();
            r.sharedMaterial = Kit.I.pulse;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            dark.SetActive(false);
        }

        Bit Make(Transform on, Vector3 off, Vector3 half, float counts)
        {
            var bit = new GameObject("Bit").AddComponent<Bit>();
            bit.transform.SetParent(transform, false);
            (bit.of, bit.on, bit.off, bit.half, bit.counts) = (this, on, off, half, counts);
            return bit;
        }

        public override void Enter(Vector3 at_) { }

        void Hurt(float amount, Vector3 where, Vector3 way)
        {
            health -= amount;
            flinch = Mathf.Min(flinch + amount / 260, 1);
            Fx.I.Blood(where, way, 20);
            if (health > 0) return;
            doing = Act_.Dying;
            t = 0;
            shade.gameObject.SetActive(false);
            You.Refill();
            Sfx.Play("Death", 1, 0.3f);
            foreach (var hunter in staff) hunter.Leave();
        }

        /// Straight ahead of its chest is where you are.
        Vector3 Way => Quaternion.Euler(0, turn, 0) * Vector3.forward;
        Vector3 Side => Quaternion.Euler(0, turn, 0) * Vector3.right;
        /// Of the ring, which way from its middle.
        Vector3 Out(float angle) => new(Mathf.Sin(angle), 0, Mathf.Cos(angle));

        public override void Tick(float dt)
        {
            Prompt = null;
            var you = You.State.position;
            var z = you.z - plan.along;
            if (you.y < -240 && z > 700)
            {
                // It isn't a way out either.
                Game.I.HurtPlayer(18, "CONSTRUCTIVE DISMISSAL");
                var off = Movement.Flat(you - Pit).normalized;
                off = off == Vector3.zero ? Vector3.back : off;
                var lands = Pit + off * (Levels.Pit * 1.62f) + Vector3.up;
                You.Through(Quaternion.identity, p => p + lands - you);
                Sfx.Play("Whoosh");
            }
            t += dt;
            flinch = Mathf.MoveTowards(flinch, 0, dt * 2);
            if (doing == Act_.Away)
            {
                if (z < 720) return;
                (doing, t) = (Act_.Rising, 0);
                Sfx.Play("Groan", 1);
                Hunter.Shout("HAVE A SEAT. WE HAVE SOME QUESTIONS ABOUT YOUR DEPARTURE", true);
            }
            var to = Movement.Flat(you - Pit);
            var goal = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg;
            if (doing is not (Act_.Sweep or Act_.Dying or Act_.Dead)) turn = Mathf.MoveTowardsAngle(turn, goal, dt * (45 + 20 * phase));
            // Resting, either side of it.
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                want[i] = Pit + Way * 330 + Side * (s * 330) + Vector3.up * (70 + 14 * Mathf.Sin(t * 1.4f + i * 2));
                flat[i] = Mathf.MoveTowards(flat[i], 0, dt * 2);
            }
            switch (doing)
            {
                case Act_.Rising:
                    if ((int)(t * 2) != (int)((t - dt) * 2)) You.Shake(0.4f);
                    if (t < Rise) break;
                    (doing, wait, t) = (Act_.Idle, 1.4f, 0);
                    Sfx.Play("Thunder", 0.8f);
                    break;
                case Act_.Idle:
                    if (phase < 2 && health < Full * (phase == 0 ? 0.66f : 0.33f))
                    {
                        for (var i = 2 * phase; i < 2 * phase + 2; i++) staff[i].Rouse(true);
                        phase++;
                        Hunter.Shout(phase == 1 ? "WE'RE BRINGING IN CONSULTANTS" : "THIS IS YOUR FINAL WRITTEN WARNING", true);
                        You.Shake(0.8f);
                        Sfx.Play("Groan");
                    }
                    if (t < wait) break;
                    t = 0;
                    count++;
                    (struck, thrown) = (false, false);
                    side = Vector3.Dot(to, Side) > 0 ? 1 : 0;
                    doing = (count % 4) switch { 0 => Act_.Memo, 2 => Act_.Sweep, _ => Act_.Slam };
                    if (doing == Act_.Sweep)
                    {
                        var mid = goal * Mathf.Deg2Rad;
                        var s = side == 0 ? -1 : 1;
                        (sweepFrom, sweepTo) = (mid + s * 1.25f, mid - s * 1.25f);
                        Hunter.Shout("SWEEPING CHANGES");
                    }
                    if (doing != Act_.Memo) Sfx.At("Groan", hand[side].position, 0.6f);
                    break;
                case Act_.Slam: Slam(dt, you); break;
                case Act_.Sweep: Sweep(dt, you); break;
                case Act_.Memo: Memo(dt); break;
                case Act_.Dying:
                    if ((int)(t * 5) != (int)((t - dt) * 5)) Fx.I.Blood(head.position + Random.insideUnitSphere * 120, Vector3.up, 40);
                    if (t < 4.5f) break;
                    doing = Act_.Dead;
                    root.gameObject.SetActive(false);
                    You.Shake(1.4f);
                    Sfx.Play("Boom");
                    Hunter.Shout("POSITION FILLED", true);
                    break;
            }
        }

        void Rest(float seconds)
        {
            shade.gameObject.SetActive(false);
            (doing, t, wait) = (Act_.Idle, 0, seconds * (1 - 0.22f * phase));
        }

        void Mark(Vector3 spot, float size, float share)
        {
            shade.gameObject.SetActive(true);
            shade.position = spot + Vector3.up * 2.5f;
            shade.localScale = Vector3.one * size * 2 * Mathf.Lerp(1.5f, 1, share);
        }

        void Slam(float dt, Vector3 you)
        {
            var warn = SlamWarn * (1 - 0.14f * phase);
            if (t < warn)
            {
                // Over you until the last moment, and then it's too late for it to change its mind.
                if (t < warn - 0.42f) aim = Reach(you + You.State.velocity * 0.22f);
                want[side] = aim + Vector3.up * (330 + 60 * Mathf.Sin(t * 5));
                flat[side] = 1;
                Mark(aim, SlamReach, t / warn);
                return;
            }
            want[side] = aim + Vector3.up * 10;
            flat[side] = 1;
            shade.gameObject.SetActive(false);
            if (!struck && t > warn + 0.13f)
            {
                struck = true;
                Boom(aim);
                if (Movement.Flat(you - aim).magnitude < SlamReach && you.y < 95 && You.State.dash == null) Hit(SlamHurt, Movement.Flat(you - aim).normalized * 500 + Vector3.up * 340, "PERFORMANCE MANAGED");
            }
            if (t < warn + SlamDown * (1 - 0.15f * phase)) return;
            // Again with the other one, once it's cross.
            if (phase > 0 && !thrown)
            {
                (thrown, struck, t, side) = (true, false, 0, 1 - side);
                return;
            }
            Rest(0.9f);
        }

        /// Somewhere on the floor, and not down its own hole.
        Vector3 Reach(Vector3 spot)
        {
            var off = Movement.Flat(spot - Pit);
            var most = Mathf.Max(Mathf.Abs(off.x), Mathf.Abs(off.z), 1);
            off *= Mathf.Clamp(most, Levels.Pit + 90, Levels.Atrium - 90) / most;
            return Pit + Vector3.ClampMagnitude(off, 860);
        }

        void Sweep(float dt, Vector3 you)
        {
            var out_ = Mathf.Clamp(Movement.Flat(you - Pit).magnitude, 520, 760);
            if (t < SweepWarn)
            {
                aim.x = Mathf.Lerp(aim.x < 500 ? out_ : aim.x, out_, dt * 4);
                want[side] = Pit + Out(sweepFrom) * 640 + Vector3.up * (120 - 90 * t / SweepWarn);
                Prompt = "JUMP";
                return;
            }
            var k = (t - SweepWarn) / (SweepTime * (1 - 0.12f * phase));
            var angle = Mathf.Lerp(sweepFrom, sweepTo, Mathf.SmoothStep(0, 1, k));
            want[side] = at[side] = Pit + Out(angle) * 640 + Vector3.up * 24;
            if ((int)(t * 14) != (int)((t - dt) * 14)) Fx.I.Smoke(at[side] + Random.insideUnitSphere * 70, 70);
            // All of the arm, from its elbow out, a yard high.
            var off = Movement.Flat(you - Pit);
            var gap = Mathf.Abs(Mathf.DeltaAngle(Mathf.Atan2(off.x, off.z) * Mathf.Rad2Deg, angle * Mathf.Rad2Deg)) * Mathf.Deg2Rad * off.magnitude;
            if (!struck && gap < 66 && you.y < 62 && you.y > -60 && You.State.dash == null)
            {
                struck = true;
                Hit(SweepHurt, Out(angle + Mathf.Sign(sweepTo - sweepFrom) * 1.4f) * 700 + Vector3.up * 420, "SWEPT UNDER THE CARPET");
            }
            if (k >= 1) Rest(1);
        }

        /// It brings up what it's been told in confidence.
        void Memo(float dt)
        {
            const float Warn = 0.9f, Every = 0.24f;
            var many = 5 + 2 * phase;
            if (t < Warn) return;
            var before = Mathf.FloorToInt((t - dt - Warn) / Every);
            var now = Mathf.FloorToInt((t - Warn) / Every);
            if (now != before && now < many)
            {
                var mouth = head.TransformPoint(new(0, 6, 92));
                var way = (You.State.position + Vector3.up * 36 + You.State.velocity * 0.25f - mouth).normalized;
                for (var i = -3; i <= 3; i++) Slug.Fire(mouth, Quaternion.AngleAxis(i * (now % 2 == 0 ? 7 : 9), Vector3.up) * way, 9);
                Fx.I.Blood(mouth, way, 26);
                Sfx.At("Squelch", mouth);
            }
            if (t > Warn + many * Every + 0.3f) Rest(1.2f);
        }

        void Hit(float amount, Vector3 push, string cause)
        {
            Game.I.HurtPlayer(amount, cause);
            You.Shove(push);
            You.Shake(1);
        }

        void Boom(Vector3 spot)
        {
            You.Shake(0.8f);
            Sfx.At("Boom", spot, 0.8f);
            Sfx.At("Thud", spot);
            for (var i = 0; i < 16; i++) Fx.I.Smoke(spot + Quaternion.Euler(0, i * 22.5f, 0) * Vector3.forward * 95 + Vector3.up * 8, 80);
        }

        void LateUpdate()
        {
            if (!root || doing == Act_.Dead) return;
            var dt = Time.deltaTime;
            var up = doing switch { Act_.Away => 0, Act_.Rising => Mathf.SmoothStep(0, 1, t / Rise), Act_.Dying => 1 - Mathf.SmoothStep(0, 1, (t - 1.4f) / 3), _ => 1 };
            var breath = Mathf.Sin(Time.time * 1.7f);
            root.position = Pit + Vector3.down * Mathf.Lerp(1000, 330, up) + Vector3.up * (6 * breath);
            root.rotation = Quaternion.Euler(0, turn, 0);
            var lean = doing == Act_.Memo ? 14 : 5;
            body.localRotation = Quaternion.Slerp(body.localRotation, Quaternion.Euler(lean + 2 * breath - 8 * flinch, 0, (side == 0 ? 3 : -3) * (doing is Act_.Slam or Act_.Sweep ? 1 : 0)), 1 - Mathf.Exp(-4 * dt));
            // Its neck comes out of the top of that, and it never takes its eyes off you.
            head.position = body.TransformPoint(new(0, 560, 70));
            var look = You.EyePosition - head.TransformPoint(new(0, 80, 0));
            var stare = Quaternion.LookRotation(look) * Quaternion.Euler(doing == Act_.Dying ? -50 * Mathf.Clamp01(t) : doing == Act_.Memo ? 10 * Mathf.Sin(Time.time * 30) - 12 : 0, 0, 12 * Mathf.Sin(Time.time * 0.6f) + 20 * flinch);
            head.rotation = Quaternion.Slerp(head.rotation, stare, 1 - Mathf.Exp(-5 * dt));
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                var goal = doing is Act_.Away or Act_.Rising && up < 0.55f || doing == Act_.Dying ? Pit + Way * 250 + Side * (s * 300) + Vector3.up * Mathf.Lerp(-900, 90, up) : want[i];
                at[i] = Vector3.Lerp(at[i] == Vector3.zero ? goal : at[i], goal, 1 - Mathf.Exp(-(flat[i] > 0.5f && goal.y < 60 ? 26 : 7) * dt));
                var from = body.TransformPoint(new(s * Shoulder, 430, 10));
                // Two bones and an elbow, which goes up and out.
                var reach = at[i] - from;
                var far = Mathf.Min(reach.magnitude, Half * 1.98f);
                var dir = reach.normalized;
                var bend = Mathf.Sqrt(Mathf.Max(0, Half * Half - far * far / 4));
                var pole = Vector3.ProjectOnPlane(Vector3.up * 1.4f + Side * s - Way * 0.4f, dir).normalized;
                Vector3 elbow = from + dir * (far / 2) + pole * bend, wrist = from + dir * far;
                upper[i].SetPositionAndRotation(from, Quaternion.LookRotation(elbow - from, pole));
                fore[i].SetPositionAndRotation(elbow, Quaternion.LookRotation(wrist - elbow, pole));
                var ahead = Movement.Flat(wrist - elbow).normalized;
                hand[i].SetPositionAndRotation(wrist, Quaternion.LookRotation(ahead == Vector3.zero ? Way : ahead));
            }
        }
    }
}
