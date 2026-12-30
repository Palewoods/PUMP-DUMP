using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The top: Tom Morrow at a desk, somebody in the way, and a helicopter with one seat left.
    public static partial class Levels
    {
        public const float Suite = 760, DenFrom = -520, DenTo = -2020, Terrace = -3300;
        /// The sockets he plugs himself into, by the wall, and where Tom Morrow stands.
        public static Vector3[] Sockets => new[] { V(-Suite + 10, 40, -1100), V(Suite - 10, 40, -1500) };
        public static Vector3 MorrowAt => V(0, 0, -1690);

        static Floor Penthouse => new()
        {
            name = "7  T. MORROW", words = "TOP FLOOR. I SUPPOSE YOU'D BETTER COME UP. WIPE YOUR FEET. WIPE EVERYTHING",
            along = 44000, end = -9000, kind = typeof(TopFloor), build = BuildPenthouse, music = "Rooftops",
            stops = new[] { V(0, 1, -440), V(0, 1, DenTo - 60) }, hearts = new[] { V(-640, 0, -2375) },
            mood = new Mood
            {
                fog = new(0.05f, 0.05f, 0.085f), top = new(0.012f, 0.014f, 0.035f), cloud = new(0.08f, 0.07f, 0.1f), sun = new(0.5f, 0.6f, 0.95f), sunPower = 0.7f, sunWay = V(-0.4f, -0.8f, 0.5f), stars = 0.6f,
                sky = new(0.4f, 0.4f, 0.5f), ground = new(0.16f, 0.14f, 0.14f), lamp = new(1, 0.76f, 0.46f), lampPower = 6.5f, lampRange = 1100, near = 900, far = 7500, hands = new(1, 0.9f, 0.78f), wet = 0.3f,
            },
        };

        static void BuildPenthouse(LevelBuilder b)
        {
            var brass = new Color(0.62f, 0.42f, 0.13f);
            var red = new Color(0.55f, 0.06f, 0.05f);
            b.Room(-150, 150, 0, 160, -Tower.Deep - Thick, DenFrom + 16, Surface.Carpet, Surface.Veneer, Surface.Ceiling, new Way('n', 0), new Way('f', 0, 160, 140));
            b.Model("LiftFrame", V(0, 0, -Tower.Deep - Thick));
            b.Strip(V(0, 160, -260));
            foreach (var s in new[] { -1, 1 })
            {
                b.Model("PosterMan", V(s * 149, 84, -270), -90 * s);
                b.Thing("OfficePlant", V(s * 122, 0, -470), new(24, 50, 24));
            }

            // The office: the far wall's all glass, and gone.
            const float High = 340;
            b.Box(V(-Suite - 16, -16, DenFrom + 16), V(Suite + 16, 0, DenTo), Surface.Marble, Surface.Marble, false);
            b.Box(V(-Suite - 16, High, DenFrom + 16), V(Suite + 16, High + 16, DenTo), Surface.Ceiling, Surface.Roof, false);
            b.Wall('n', -Suite - 16, Suite + 16, DenFrom, 0, High, Surface.Veneer, new Way('n', 0, 160, 140));
            b.Wall('w', DenTo, DenFrom, -Suite, 0, High, Surface.Veneer);
            b.Wall('e', DenTo, DenFrom, Suite, 0, High, Surface.Veneer);
            for (var x = -Suite; x <= Suite + 1; x += Suite / 2) b.Box(V(x - 14, 0, DenTo + 14), V(x + 14, High, DenTo - 14), Surface.Slabs, Surface.Slabs);
            b.Box(V(-Suite, High - 46, DenTo + 10), V(Suite, High, DenTo - 10), Surface.Slabs, Surface.Slabs, false);
            foreach (var x in new[] { -400, 400 })
                foreach (var z in new[] { -860, -1500 }) b.Box(V(x - 42, 0, z + 42), V(x + 42, High, z - 42), Surface.Slabs, Surface.Marble);
            b.Trim(V(-240, 0.2f, -900), V(240, 1.4f, -1720), Surface.Carpet, Surface.Carpet);
            foreach (var z in new[] { -800, -1300, -1800 })
            {
                b.Model("Chandelier", V(0, High, z));
                b.Light(V(0, High - 170, z));
                foreach (var s in new[] { -1, 1 }) b.Light(V(s * 560, 230, z));
            }
            b.Light(V(0, 190, -1560));
            b.Thing("Reception", V(0, 0, -1760), new(320, 46, 60));
            b.Thing("OfficeChair", V(70, 0, -1850), new(20, 24, 20));
            foreach (var s in new[] { -1, 1 })
            {
                for (var k = 0; k < 2; k++) b.Thing("Shelf", V(s * (Suite - 21), 0, -680 - 250 * k), new(240, 84, 38), -s * 90);
                b.Thing("Bench", V(s * 520, 0, -1180), new(130, 26, 30), -s * 90);
                b.Thing("OfficePlant", V(s * 700, 0, -1960), new(24, 50, 24));
                b.Model("PosterHeart", V(s * (Suite - 1), 130, -1300), -90 * s, 1.3f);
            }
            foreach (var at in Sockets) b.Trim(at + new Vector3(-6, -16, 26), at + new Vector3(6, 16, -26), Surface.Hazard, Surface.Hazard);
            b.Words("TOM MORROW", V(0, 236, DenFrom), Vector3.forward, 40, brass);

            // Outside: a terrace with a rail, a ring to land in, and the city a long way down. The roof's not for climbing on.
            b.Solid(V(-Suite - 16, High + 16, DenTo + 14), V(Suite + 16, 900, DenTo - 14));
            b.Box(V(-Suite - 16, -40, DenTo), V(Suite + 16, 0, Terrace), Surface.Concrete, Surface.Paving, false);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * Suite, 0, DenTo), V(s * (Suite + 16), 44, Terrace), Surface.Slabs, Surface.Marble, false);
                b.Solid(V(s * (Suite + 16), 0, DenTo), V(s * (Suite + 60), 900, Terrace));
                b.Thing("Vent", V(s * 640, 0, -2300), new(60, 50, 60));
            }
            for (var k = 0; k < 28; k++)
            {
                var a = k * Mathf.PI * 2 / 28;
                b.Slab(V(230 * Mathf.Cos(a), 0.4f, -2760 + 230 * Mathf.Sin(a)), new(44, 0.8f, 14), Quaternion.LookRotation(V(Mathf.Cos(a), 0, Mathf.Sin(a))), Surface.White, Surface.White);
            }
            b.Trim(V(-14, 0, -2660), V(14, 0.9f, -2860), Surface.White, Surface.White);
            // The edge you leave by.
            b.Trim(V(-Suite, 0, Terrace + 40), V(Suite, 1, Terrace), Surface.Hazard, Surface.Hazard);
            var random = new System.Random(77);
            for (var k = 0; k < 46; k++)
            {
                float x = -5200 + 10400 * (float)random.NextDouble(), z = -3900 - 5200 * (float)random.NextDouble(), half = 180 + 160 * (float)random.NextDouble();
                if (Mathf.Abs(x) < 900 && z > -5600) continue;
                var top = -300 - 1500 * (float)random.NextDouble();
                b.Trim(V(x - half, -4200, z + half), V(x + half, top, z - half), Surface.Concrete, Surface.Roof);
                b.Windows(V(x - half, 0, z + half), V(x + half, 0, z + half), Vector3.back, top - 1250, top - 60, k);
            }
            // What you go through, and what's under it.
            Below(b, red);
        }

        /// The roof next door: a skylight, and a room with no light on.
        static void Below(LevelBuilder b, Color red)
        {
            var at = V(0, -2100, -4700);
            b.Slab(at + new Vector3(0, -10, 0), new(2200, 20, 2200), Quaternion.identity, Surface.Roof, Surface.Roof);
            b.Slab(at + new Vector3(0, -900, 0), new(2200, 1760, 2200), Quaternion.identity, Surface.Concrete, Surface.Roof);
            for (var k = -2; k <= 2; k++)
            {
                b.Slab(at + new Vector3(90 * k, 14, 0), new(8, 20, 420), Quaternion.identity, Surface.Plates, Surface.Plates);
                b.Slab(at + new Vector3(0, 14, 100 * k), new(420, 20, 8), Quaternion.identity, Surface.Plates, Surface.Plates);
            }
            b.Model("Vent", at + new Vector3(500, 0, 200));
            b.Model("WaterTower", at + new Vector3(-700, 0, -500));
            b.Words("DEMO ENDS HERE", at + new Vector3(0, 30, -330), Vector3.up, 60, red);
        }
    }

    public class TopFloor : Storey
    {
        enum Part { Coming, Waiting, Dive, Fight, Plugged, Beaten, Chase, Hanging, Falling, Over }
        /// When things happen: how long the dive takes, how long he lies there, and the helicopter's exit.
        const float DiveTime = 0.62f, Down = 3.4f, Leaves = 26, HangTime = 7.6f, FallTime = 2.7f;

        Part part = Part.Coming;
        float t;
        Transform tom, chopper, rotor, tail, hands, boot;
        Thrasher alex;
        Bait bait;
        AudioSource blades;
        Vector3 from, hang;
        Quaternion hangTurn;
        bool said, kicked;

        /// Tom Morrow, as far as your gun's concerned.
        class Bait : Target
        {
            public TopFloor floor;
            public override bool Alive => floor && floor.part == Part.Waiting;
            public override Vector3 Feet => floor.tom.position;
            public override void Damage(float amount, Vector3 direction, Wound wound) => floor.Shot();
        }

        public override (string, float)? Bar => part is Part.Fight or Part.Plugged ? ("ALEX THRASHER", alex.Share) : null;
        public override bool Done => false;

        public override void Prepare()
        {
            tom = Instantiate(Kit.I.morrow, transform).transform;
            tom.SetPositionAndRotation(At(0, 0, 0) + Levels.MorrowAt, Quaternion.Euler(0, 180, 0));
            tom.gameObject.AddComponent<Actor>();
            bait = new GameObject("Bait").AddComponent<Bait>();
            bait.transform.SetParent(transform, false);
            (bait.floor, bait.half) = (this, new(20, 37, 20));
            alex = Thrasher.Put(this, At(620, 0, -1700));
            alex.gameObject.SetActive(false);
            chopper = Instantiate(Kit.I.Prop("Chopper"), transform).transform;
            rotor = new GameObject("Rotor").transform;
            rotor.SetParent(chopper, false);
            Instantiate(Kit.I.Prop("Rotor"), rotor);
            tail = new GameObject("Tail").transform;
            tail.SetParent(chopper, false);
            var little = Instantiate(Kit.I.Prop("Rotor"), tail).transform;
            little.localScale *= 0.2f;
            Hover(new Vector3(0, 1600, -5200));
            // A light on in the back, and one on the step.
            foreach (var (where, range, power) in new[] { (new Vector3(6, 26, 14), 150f, 0.35f), (new Vector3(120, -70, -30), 340f, 0.9f) })
            {
                var glow = new GameObject("Glow").AddComponent<Light>();
                glow.transform.SetParent(chopper, false);
                glow.transform.localPosition = where;
                (glow.color, glow.range, glow.intensity) = (new(1, 0.8f, 0.55f), range, Fx.Bright(power));
            }
            blades = chopper.gameObject.AddComponent<AudioSource>();
            (blades.clip, blades.loop, blades.volume, blades.spatialBlend) = (System.Array.Find(Kit.I.sounds, s => s.name == "Blades"), true, 0, 0);
            // The right one, and the same again the other way round, holding on to a skid.
            hands = new GameObject("Hands").transform;
            hands.SetParent(transform, false);
            foreach (var s in new[] { -1, 1 })
            {
                var hand = Instantiate(Kit.I.Prop("GripHand"), hands).transform;
                hand.localPosition = Vector3.forward * (s * 8);
                hand.localScale = new(1, 1, s);
            }
            hands.gameObject.SetActive(false);
            boot = Instantiate(Kit.I.Prop("Kick"), transform).transform;
            boot.gameObject.SetActive(false);
        }

        /// Where the helicopter's drawn: its skids are 78 under its middle.
        void Hover(Vector3 at, float yaw = 180, float nose = 0, float bank = 0)
        {
            chopper.SetPositionAndRotation(At(at.x, at.y, at.z), Quaternion.Euler(nose, yaw, bank));
            rotor.localPosition = new(0, 88, 0);
            tail.localPosition = new(12, 62, -262);
        }

        public override void Enter(Vector3 at)
        {
            if (at.z - plan.along < -Levels.DenTo) return;
            // He's been dealt with.
            alex.Finish();
            Chase();
        }

        void Shot()
        {
            if (part != Part.Waiting) return;
            (part, t) = (Part.Dive, 0);
            alex.gameObject.SetActive(true);
            from = tom.position + new Vector3(400, 6, -70);
            Time.timeScale = 0.32f;
            Sfx.Play("Whoosh", 1);
            Hunter.Shout("SIIIIIIR!", true);
        }

        public override void Tick(float dt)
        {
            Prompt = null;
            t += dt;
            var you = You.State.position;
            var z = you.z - plan.along;
            if (part is Part.Chase or Part.Hanging) Fly();
            switch (part)
            {
                case Part.Coming:
                    if (z < 560) break;
                    (part, t) = (Part.Waiting, 0);
                    Hunter.Shout("AH. THE RETURN. DO YOU KNOW WHAT YOU'VE COST ME IN POSTAGE?", true);
                    break;
                case Part.Waiting:
                    if (t > 4.5f && !said)
                    {
                        said = true;
                        Hunter.Shout("WELL, GO ON. IT'S WHAT YOU CAME FOR", true);
                    }
                    if (t > 5) Prompt = "SHOOT TOM MORROW";
                    // Or walk up and do it by hand.
                    break;
                case Part.Dive:
                {
                    var k = Mathf.Clamp01(t / DiveTime);
                    var mid = Vector3.Lerp(tom.position, you, 0.16f);
                    alex.Pose(Vector3.Lerp(from, mid - Vector3.right * 40, k) + Vector3.up * (54 * Mathf.Sin(k * Mathf.PI)), -90, 74 * Mathf.Sin(Mathf.Sqrt(k) * Mathf.PI));
                    if (k < 1) break;
                    Time.timeScale = 1;
                    alex.Take();
                    You.Shake(1);
                    Sfx.Play("Clobber");
                    Sfx.Play("Clank");
                    Hunter.Shout("GOT IT, SIR. RIGHT IN THE WARRANTY", true);
                    (part, t) = (Part.Fight, 0);
                    break;
                }
                case Part.Fight or Part.Plugged:
                    // Tom Morrow remembers another appointment.
                    if (tom.gameObject.activeSelf)
                    {
                        // Round the end of his desk.
                        var out_ = tom.position.x < 240 ? At(250, 0, -1690) : At(350, 0, -2500);
                        var way = Movement.Flat(out_ - tom.position);
                        var body = tom.GetComponent<Actor>();
                        body.speed = t > 1.2f ? 330 : 0;
                        if (t > 1.2f)
                        {
                            tom.SetPositionAndRotation(tom.position + way.normalized * (330 * dt), Quaternion.LookRotation(way));
                            if (way.magnitude < 40 && tom.position.x > 300) tom.gameObject.SetActive(false);
                        }
                    }
                    alex.Tick(dt);
                    part = alex.Plugged ? Part.Plugged : Part.Fight;
                    if (alex.Plugged) Prompt = "HE'S CHARGING. SHOOT THE PLUG";
                    if (alex.Alive) break;
                    (part, t) = (Part.Beaten, 0);
                    You.Refill();
                    Game.I.Health.Heal(Game.I.Health.max * 0.5f);
                    Hunter.Shout("PLEASE... RATE... YOUR... EXPERIENCE", true);
                    break;
                case Part.Beaten:
                    alex.Lie(t);
                    if (t > Down) Chase();
                    break;
                case Part.Chase:
                {
                    var skid = chopper.position + Vector3.down * 78;
                    Prompt = t < Leaves ? $"HE'S LEAVING. JUMP FOR THE HELICOPTER. {Mathf.CeilToInt(Leaves - t)}" : "JUMP";
                    var to = skid - (you + Vector3.up * 66);
                    if (Mathf.Abs(to.x) < 190 && Mathf.Abs(to.z) < 190 && Mathf.Abs(to.y) < 105 && !You.State.onGround) Grab();
                    // It's not going without you: it's a demo.
                    else if (you.y < -260) You.Place(At(0, 1, Levels.Terrace + 260));
                    break;
                }
                case Part.Hanging: Hang(dt); break;
                case Part.Falling: Fall(); break;
            }
        }

        void Chase()
        {
            (part, t) = (Part.Chase, 0);
            // Stood in its door, looking down at you.
            tom.gameObject.SetActive(true);
            tom.GetComponent<Actor>().speed = 0;
            tom.SetParent(chopper, false);
            tom.localPosition = new(16, -33, 14);
            tom.localRotation = Quaternion.Euler(0, 90, 0);
            tom.localScale = Vector3.one * 0.9f;
            if (blades.clip) blades.Play();
            Hunter.Shout("MY RIDE'S HERE. DO LOCK UP", true);
            Sfx.Play("Tannoy", 0.6f);
        }

        void Fly()
        {
            blades.volume = 0.75f * Settings.Loudness("Blades") * Mathf.Clamp01(t * 0.5f + (part == Part.Hanging ? 1 : 0));
            if (part != Part.Chase) return;
            // Down past the edge, and then away by inches.
            var in_ = Mathf.SmoothStep(0, 1, t / 4);
            var off = Mathf.Clamp01((t - 9) / (Leaves - 9));
            var at = Vector3.Lerp(new(700, 900, -5400), new(0, 196 + 34 * off, Levels.Terrace - 60 - 90 * off), in_);
            Hover(at + new Vector3(9 * Mathf.Sin(Time.time * 0.9f), 6 * Mathf.Sin(Time.time * 1.6f), 0), 90 + 60 * (1 - in_), 0, 3 * Mathf.Sin(Time.time * 1.1f) + 14 * (1 - in_));
        }

        void Grab()
        {
            (part, t, kicked) = (Part.Hanging, 0, false);
            Sfx.Play("Clank");
            Sfx.Play("Thud");
            You.Shake(0.6f);
            Prompt = null;
            hands.gameObject.SetActive(true);
            hang = chopper.position;
            Hunter.Shout("OH, FOR PITY'S SAKE", true);
        }

        /// Hanging off a skid by your fingers, and Tom Morrow's boot.
        void Hang(float dt)
        {
            var up = Mathf.SmoothStep(0, 1, t / HangTime);
            var at = hang + new Vector3(60 * up, 520 * up, 1250 * up * up);
            chopper.SetPositionAndRotation(at, Quaternion.Euler(0, 90, 0) * Quaternion.Euler(10 * up, 0, 5 * Mathf.Sin(t * 1.3f)));
            var swing = Mathf.Sin(t * 1.9f);
            // The near skid runs along its side; you're under it, looking up at the door.
            var bar = chopper.TransformPoint(new(46, -78, 14));
            var eye = bar + new Vector3(4 * swing, -27, -21);
            var look = Quaternion.LookRotation(chopper.TransformPoint(new(18, -6, 14)) - eye);
            var (kick, side) = (0f, -8f);
            foreach (var when in new[] { 3.1f, 4.6f, 6.6f })
            {
                var k = (t - when) / 0.5f;
                if (k is > -1 and < 1) (kick, side) = (1 - Mathf.Abs(k), when > 6 ? 8 : -8);
                if (t >= when && t - dt < when)
                {
                    Sfx.Play("Clobber");
                    You.Shake(1.2f);
                    Game.I.Health.flash = 0.7f;
                    if (when < 4) Hunter.Shout("THIS IS A PRIVATE AIRCRAFT", true);
                    else if (when < 6) Hunter.Shout("I'LL SEE YOU TOMORROW", true);
                }
            }
            Eyes = (eye, look * Quaternion.Euler(-4 * kick, 3 * swing, 5 * swing));
            hands.SetPositionAndRotation(bar, chopper.rotation);
            boot.gameObject.SetActive(kick > 0.02f);
            // Down past the edge of the door, on to your fingers.
            boot.SetPositionAndRotation(bar + Vector3.up * Mathf.Lerp(56, -1, Mathf.SmoothStep(0, 1, kick)) + chopper.right * Mathf.Lerp(-10, 5, kick) + chopper.forward * side, chopper.rotation);
            // One hand goes, then the other.
            if (t > 4.6f && hands.childCount > 1) hands.GetChild(0).localPosition = Vector3.down * Mathf.Min(90, (t - 4.6f) * 220);
            if (t < HangTime - 0.9f) return;
            (part, t) = (Part.Falling, 0);
            from = eye;
            hangTurn = look;
            hands.gameObject.SetActive(false);
            boot.gameObject.SetActive(false);
            Sfx.Play("Whoosh");
        }

        void Fall()
        {
            var end = At(0, -2100, -4700);
            var k = Mathf.Clamp01(t / FallTime);
            var at = Vector3.Lerp(from, end, k);
            at.y = Mathf.Lerp(from.y, end.y, k * k);
            // On your back, watching him go; then over, to see what's coming.
            var over = Mathf.SmoothStep(0, 1, (k - 0.35f) / 0.3f);
            var down = Quaternion.LookRotation(Vector3.down + 0.05f * Vector3.forward, Vector3.forward);
            Eyes = (at, Quaternion.Slerp(hangTurn, down, over) * Quaternion.Euler(0, 0, 40 * Mathf.Sin(t * 2.2f)));
            blades.volume *= 0.985f;
            chopper.position += new Vector3(30, 130, 420) * Time.fixedDeltaTime;
            if (k < 1) return;
            if (!kicked)
            {
                kicked = true;
                Game.I.Dark = 1;
                Sfx.Play("Boom");
                Sfx.Play("Clobber");
                Sfx.Play("Clank");
                Sfx.Play("Thud");
                blades.Stop();
            }
            if (t < FallTime + 2.4f) return;
            part = Part.Over;
            Game.I.Clear();
        }

        void Update()
        {
            if (!rotor) return;
            rotor.Rotate(0, 1500 * Time.deltaTime, 0, Space.Self);
            tail.localRotation = Quaternion.Euler(0, 0, 90) * Quaternion.Euler(0, Time.time * 2100 % 360, 0);
        }

        void OnDisable()
        {
            if (Time.timeScale > 0) Time.timeScale = 1;
        }
    }

    /// Alex Thrasher, head of security: the best body money can buy, on finance, and the same bloke as ever on top of it.
    public class Thrasher : Target
    {
        const float Full = 3400, Walk = 250, Big = 1.42f, Charge = 980, ChargeHurt = 30, StompHurt = 24, StompReach = 235, BulletHurt = 7, Refill = 95;

        enum Move { Walk, Aim, Charge, Stuck, Fire, Leap, Plug, Dead }
        Move doing = Move.Walk;
        Storey floor;
        Actor body;
        MovementState state;
        Vector3 previous, way, socket;
        MovementTuning tuning;
        float health = Full, t, wait = 1.2f, yaw = 180, dive, flash;
        int count, plugs, fired;
        bool hit;
        Cord cord;
        LineRenderer lead;
        Light red;

        public float Share => health / Full;
        public bool Plugged => doing == Move.Plug && t > 0.1f && cord.on;
        public override bool Alive => health > 0;
        public override Vector3 Feet => state.position;

        /// The plug in the wall.
        class Cord : Target
        {
            public Thrasher of;
            public bool on;
            public override bool Alive => on;
            public override Vector3 Feet => transform.position - Vector3.up * half.y;
            public override void Damage(float amount, Vector3 direction, Wound wound) => of.Unplug();
        }

        public static Thrasher Put(Storey floor, Vector3 at)
        {
            var one = new GameObject("Thrasher").AddComponent<Thrasher>();
            one.transform.SetParent(floor.transform, false);
            one.floor = floor;
            one.half = new(36, 54, 36);
            one.body = Instantiate(Kit.I.thrasher, one.transform).AddComponent<Actor>();
            one.body.transform.localScale *= Big;
            (one.body.crouch, one.body.spread) = (0.7f, 7);
            one.state = MovementState.At(at);
            one.previous = at;
            var tuning = one.tuning = Instantiate(Kit.I.movement);
            (tuning.walkSpeed, tuning.sprintSpeed, tuning.groundAccel, tuning.groundFriction, tuning.jumpHeight, tuning.airJumps, tuning.dashCharges, tuning.wallJumps) = (Walk, Walk, 3200, 3200, 150, 0, 0, 0);
            tuning.wallRunMinSpeed = float.PositiveInfinity;
            tuning.maxSpeed = 1600;
            one.cord = new GameObject("Cord").AddComponent<Cord>();
            one.cord.transform.SetParent(floor.transform, false);
            (one.cord.of, one.cord.half) = (one, new(24, 24, 24));
            one.lead = new GameObject("Lead").AddComponent<LineRenderer>();
            one.lead.transform.SetParent(floor.transform, false);
            one.lead.sharedMaterial = Kit.I.black;
            one.lead.widthMultiplier = 4;
            one.lead.positionCount = 9;
            one.lead.enabled = false;
            one.red = new GameObject("Eye").AddComponent<Light>();
            one.red.transform.SetParent(one.transform, false);
            one.red.transform.localPosition = new(0, 92, 30);
            (one.red.color, one.red.range, one.red.intensity) = (new(1, 0.15f, 0.08f), 420, 0);
            return one;
        }

        /// Thrown somewhere, for a scene, and how far over he is.
        public void Pose(Vector3 at, float turn, float over)
        {
            state.position = previous = at;
            (yaw, dive) = (turn, over);
            body.grounded = false;
        }

        /// Took one for the firm.
        public void Take()
        {
            state = MovementState.At(new(state.position.x, floor.At(0, 1, 0).y, state.position.z));
            previous = state.position;
            dive = 0;
            Fx.I.Blood(Middle, Vector3.forward, 20);
            for (var i = 0; i < 4; i++) Fx.I.Dust(Middle + Random.insideUnitSphere * 20, Vector3.back, true);
            body.flinch = 1;
        }

        public void Finish()
        {
            health = 0;
            doing = Move.Dead;
            gameObject.SetActive(false);
        }

        public override void Damage(float amount, Vector3 direction, Wound wound)
        {
            if (!Alive) return;
            // Winded, he hasn't got a hand free to stop it with.
            amount *= doing == Move.Stuck ? 1.7f : 1;
            health -= amount;
            flash = 1;
            body.flinch = Mathf.Min(body.flinch + amount / 220, 0.7f);
            if (Random.value < 0.5f) Fx.I.Dust(Middle - direction * 34 + Random.insideUnitSphere * 18, -direction, true);
            else Fx.I.Blood(Middle - direction * 20, direction, 8);
            if (Random.value < 0.2f) Sfx.At("Clank", Middle, 0.4f);
            if (health > 0) return;
            doing = Move.Dead;
            t = 0;
            Unplug();
            red.intensity = 0;
            body.dead = 0;
            Fx.I.Explosion(Middle, 170);
            Sfx.At("Boom", Middle, 0.8f);
            You.Shake(1.2f);
        }

        static Player You => Game.I.Player;

        public void Unplug()
        {
            if (!cord.on) return;
            cord.on = false;
            lead.enabled = false;
            Fx.I.Explosion(cord.transform.position, 70);
            Sfx.At("Clank", cord.transform.position);
            if (!Alive) return;
            Hunter.Shout("I WAS ON FOUR PERCENT!", true);
            (doing, t) = (Move.Stuck, 0);
        }

        public void Lie(float seconds)
        {
            body.dead = seconds;
            if (Random.value < 0.12f) Fx.I.Smoke(Middle - Vector3.up * 30 + Random.insideUnitSphere * 30, 40);
        }

        public void Tick(float dt)
        {
            if (!Alive) return;
            t += dt;
            var you = You.State.position;
            var to = Movement.Flat(you - state.position);
            var wish = Vector2.zero;
            var jump = false;
            var cross = Share < 0.5f;
            void Face(Vector3 where, float quick) { if (where.sqrMagnitude > 1) yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(where.x, where.z) * Mathf.Rad2Deg, quick * dt); }
            switch (doing)
            {
                case Move.Walk:
                    Face(to, 240);
                    if (to.magnitude > 260) wish = Vector2.up;
                    // Nearly flat, twice in his life.
                    if (plugs < 2 && Share < (plugs == 0 ? 0.55f : 0.25f) && state.onGround)
                    {
                        socket = floor.At(0, 0, 0) + Levels.Sockets[plugs++];
                        (doing, t) = (Move.Plug, 0);
                        cord.transform.position = socket;
                        Hunter.Shout(plugs == 1 ? "HOLD ON. LOW BATTERY" : "THESE THINGS NEVER HOLD A CHARGE", true);
                        break;
                    }
                    if (t < wait) break;
                    t = 0;
                    (hit, fired) = (false, 0);
                    doing = (count++ % 3) switch { 0 => Move.Aim, 1 => Move.Fire, _ => Move.Leap };
                    if (doing == Move.Leap && to.magnitude > 1100) doing = Move.Aim;
                    if (doing == Move.Aim) Hunter.Shout(new[] { "SHOULDER FIRST. LIKE THE BROCHURE", "FULL POWER. WELL, ECO MODE", "COMING THROUGH" }[count / 3 % 3]);
                    break;
                case Move.Aim: // back a step, for a run-up
                    Face(to, 420);
                    wish = Vector2.down * 0.35f;
                    if (t < (cross ? 0.6f : 0.85f)) break;
                    way = Movement.Facing(yaw * Mathf.Deg2Rad);
                    (doing, t) = (Move.Charge, 0);
                    Sfx.At("Whoosh", Middle);
                    break;
                case Move.Charge:
                {
                    var gone = state.position;
                    state.velocity = way * (Charge * (cross ? 1.2f : 1)) + Vector3.up * state.velocity.y;
                    if ((int)(t * 12) != (int)((t - dt) * 12)) Fx.I.Smoke(state.position, 40);
                    if (!hit && to.magnitude < 72 && you.y - state.position.y < 90 && You.State.dash == null)
                    {
                        hit = true;
                        Game.I.HurtPlayer(ChargeHurt, "CLOSE PROTECTION");
                        You.Shove(way * 700 + Vector3.up * 380);
                    }
                    var into = World.CastRay(gone + Vector3.up * 40, way * 70, out _);
                    if (!into && t < 1.15f && !OffEdge(gone + way * 80)) break;
                    if (into)
                    {
                        You.Shake(0.7f);
                        Sfx.At("Clobber", Middle);
                        Sfx.At("Boom", Middle, 0.4f);
                        Hunter.Shout("THAT'S COMING OUT OF MY DEPOSIT");
                    }
                    state.velocity = Vector3.zero;
                    (doing, t) = (into ? Move.Stuck : Move.Walk, 0);
                    wait = 0.8f;
                    break;
                }
                case Move.Stuck:
                    body.flinch = Mathf.Max(body.flinch, 0.35f + 0.2f * Mathf.Sin(t * 14));
                    if (t < 1.9f) break;
                    (doing, t, wait) = (Move.Walk, 0, 0.4f);
                    break;
                case Move.Fire: // the arm
                {
                    Face(to, 200);
                    red.intensity = Fx.Bright(1.4f * Mathf.Clamp01(t / 0.6f));
                    var many = cross ? 26 : 16;
                    if (t < 0.6f || t < 0.6f + fired * 0.07f) break;
                    fired++;
                    var muzzle = state.position + Quaternion.Euler(0, yaw, 0) * (new Vector3(14.5f, 46, 27) * Big);
                    var aim = you + Vector3.up * 36 + You.State.velocity * (0.35f * to.magnitude / Slug.Speed) - muzzle;
                    Slug.Fire(muzzle, (aim.normalized + Random.insideUnitSphere * 0.09f).normalized, BulletHurt);
                    Fx.I.Flash(muzzle, new Color(1, 0.6f, 0.25f), 420, 0.06f, 1.4f);
                    Sfx.At("Rifle", muzzle, 0.6f);
                    body.kick = 0.3f;
                    if (fired < many) break;
                    red.intensity = 0;
                    Hunter.Shout("SHE JUST NEEDS TO COOL DOWN");
                    (doing, t, wait) = (Move.Walk, 0, cross ? 0.5f : 1);
                    break;
                }
                case Move.Leap:
                    if (fired == 0)
                    {
                        Face(to, 500);
                        if (t < 0.45f) break;
                        fired = 1;
                        t = 0;
                        jump = true;
                        // As far as you are, in as long as he's up.
                        var up = 2 * Mathf.Sqrt(2 * tuning.jumpHeight / tuning.gravity);
                        way = Vector3.ClampMagnitude(to, 900) / up;
                        break;
                    }
                    if (t < 0.12f || !state.onGround)
                    {
                        state.velocity = new(way.x, state.velocity.y, way.z);
                        break;
                    }
                    state.velocity = Vector3.zero;
                    You.Shake(1);
                    Sfx.At("Boom", Middle, 0.7f);
                    Sfx.At("Thud", Middle);
                    for (var i = 0; i < 20; i++) Fx.I.Smoke(state.position + Quaternion.Euler(0, 18 * i, 0) * Vector3.forward * StompReach * 0.8f, 70);
                    if (to.magnitude < StompReach && you.y - state.position.y < 45 && You.State.dash == null)
                    {
                        Game.I.HurtPlayer(StompHurt, "TEAM BUILDING EXERCISE");
                        You.Shove(to.normalized * 420 + Vector3.up * 420);
                    }
                    (doing, t, wait) = (Move.Walk, 0, cross ? 0.5f : 1.1f);
                    break;
                case Move.Plug:
                {
                    var there = Movement.Flat(socket - state.position);
                    if (!cord.on)
                    {
                        Face(there, 400);
                        wish = Vector2.up;
                        state.velocity += there.normalized * (900 * dt);
                        if (there.magnitude > 170 && t < 7) break;
                        cord.on = lead.enabled = true;
                        t = 0.2f;
                        Sfx.At("Click", socket);
                        break;
                    }
                    Face(to, 200);
                    health = Mathf.Min(health + Refill * dt, Full * 0.8f);
                    if (Random.value < 0.2f) Fx.I.Dust(socket, Movement.Flat(-there).normalized, true);
                    red.intensity = Fx.Bright(0.8f + 0.8f * Mathf.Sin(t * 12));
                    if (t < 9) break;
                    Unplug();
                    break;
                }
            }
            if (doing != Move.Fire && doing != Move.Plug) red.intensity = doing == Move.Aim ? Fx.Bright(1.6f) : 0;
            previous = state.position;
            state = Movement.Step(state, new MoveInput { wish = wish, yaw = yaw * Mathf.Deg2Rad, jump = jump }, tuning, dt);
            if (state.position.y < floor.At(0, -200, 0).y) state = MovementState.At(floor.At(0, 1, -1300));
        }

        bool OffEdge(Vector3 at) => !World.CastRay(at + Vector3.up * 20, Vector3.down * 80, out _);

        void LateUpdate()
        {
            var dt = Time.deltaTime;
            transform.SetPositionAndRotation(Vector3.Lerp(previous, state.position, Game.Blend), Quaternion.Euler(dive, yaw, 0));
            var speed = Movement.Flat(state.velocity).magnitude;
            body.speed = !Alive ? 0 : doing == Move.Charge ? 420 : speed / Big;
            body.grounded = state.onGround || !Alive || doing == Move.Walk;
            body.aim = doing == Move.Aim || doing == Move.Charge ? -14 : 0;
            flash = Mathf.MoveTowards(flash, 0, dt * 9);
            body.kick = Mathf.MoveTowards(body.kick, 0, dt * 6);
            body.flinch = Mathf.MoveTowards(body.flinch, 0, dt * 3);
            body.brace = Mathf.Lerp(body.brace, doing == Move.Aim ? 1 : 0, 1 - Mathf.Exp(-9 * dt));
            body.Flash(flash * 0.5f);
            if (!lead.enabled) return;
            var back = transform.TransformPoint(new(0, 84, -26));
            for (var i = 0; i < 9; i++) lead.SetPosition(i, Vector3.Lerp(back, socket, i / 8f) + Vector3.down * (34 * Mathf.Sin(i / 8f * Mathf.PI)));
        }
    }
}
