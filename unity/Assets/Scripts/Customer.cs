using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The Loyal Customer. He's been on hold since 1961, on his knees at the counter, and he's next. Then you walk into the cord.
    /// What he's trying to do is worked out in Tick; where that puts his arms, legs and sword is worked out in Animate, where
    /// nothing goes straight from one pose to the next: it's all pulled, and it all has weight.
    public class Customer : Target
    {
        public enum Part { Holding, Cut, Rising, Fighting, Dying, Dead }
        public enum Move { Walk, Cleave, Stuck, Sweep, Rush, Stall }

        public const float Full = 2200, Big = 1.45f, Long = 2.1f;
        const float Near = 175, Pace = 140, Dash = 660, Winded = 1.7f;
        const float CleaveHurt = 32, SweepHurt = 22, RushHurt = 24, ToothHurt = 7;
        /// How high you have to be for the low one to go under you.
        public const float Over = 32;
        /// When each lands, counted from the start of it; both are quicker once he's lost his temper.
        const float Hauled = 0.8f, Drawn = 0.7f, Braced = 0.65f, Pulls = 2.1f;
        const float StepTime = 0.3f;

        /// Where he kneels, where his telephone is, and where the number is.
        public static readonly Vector3 Kneels = V(Levels.HallEnd + 175, 0, Levels.HallMiddle);
        static readonly Vector3 Phone = V(Levels.HallEnd + 32, 47, Levels.HallMiddle - 14), Board = V(Levels.HallEnd + 17.6f, 253.5f, Levels.HallMiddle);
        /// The way each fist was modelled: along the forearm, and the way what's in it points.
        static readonly Vector3[] Along = { new(0.57f, 0.28f, 0.78f), new(-0.57f, 0.28f, 0.78f) };
        /// Where his hands go on the sword, and its cord, in its own space.
        static readonly Vector3 Hilt = new(0, 0, -2.4f), Pommel = new(0, 0, -6.5f), Pull = new(-1.95f, -0.1f, 3.3f);

        public Part Now { get; private set; }
        public Move Doing { get; private set; }
        public float Hush { get; private set; }
        public float Share => health / Full;
        public (string name, float share)? Bar => Now == Part.Fighting ? ("THE LOYAL CUSTOMER", Share) : null;
        public override bool Alive => Now < Part.Dying;
        public override Vector3 Feet => state.position;
        /// How far each arm's having to go, as a share of how long it is.
        public float Stretch(int i) => (wrists[i] - rig["Arm" + Side(i)].position).magnitude / Reach;

        static string Side(int i) => i == 0 ? "L" : "R";
        static Player You => Game.I.Player;
        bool Cross => Share < 0.5f;

        float health = Full, t, wait = 1, yaw = -90, flash;
        int count, spoken;
        /// `dug`: the sword's in the floor, rather than a wall.
        bool hit, shut, began, dug;
        MovementState state;
        MovementTuning tuning;
        Vector3 previous, way, dropped;
        Found left;

        Rig rig;
        Transform sword, shutter, telephone;
        readonly GameObject[] chain = new GameObject[3], numbers = new GameObject[2];
        LineRenderer cord, string_;
        AudioSource hold, engine;
        AudioClip idling, cutting;
        Light candles;
        Material[] paint;

        // Him, all of it in his own space: how he leans, how low he is, his sword, and his left hand when it isn't on that.
        Pull lean, low, grip, free;
        Swing blade;
        float topple, revs, ran;
        readonly Vector3[] wrists = new Vector3[2], feet = new Vector3[2], from = new Vector3[2];
        readonly float[] step = { 1, 1 }, turned = new float[2];
        float Reach => ((rig.Rest("ForeL") - rig.Rest("ArmL")).magnitude + (rig.Rest("HandL") - rig.Rest("ForeL")).magnitude) * Big;

        public static Customer Begin(Transform root)
        {
            var one = new GameObject("Customer").AddComponent<Customer>();
            one.transform.SetParent(root.Find("Town"), false);
            one.Set();
            // You've been. He hasn't got up.
            if (Game.I && Game.I.Taken.Contains(Kneels)) one.Lie();
            return one;
        }

        void Set()
        {
            half = new(34, 46, 34);
            state = MovementState.At(Kneels + Vector3.up);
            previous = state.position;
            tuning = Instantiate(Kit.I.movement);
            (tuning.walkSpeed, tuning.sprintSpeed, tuning.groundAccel, tuning.groundFriction, tuning.jumpHeight, tuning.airJumps, tuning.dashCharges, tuning.wallJumps) = (Pace, Pace, 1400, 1800, 0, 0, 0, 0);
            tuning.wallRunMinSpeed = float.PositiveInfinity;
            tuning.maxSpeed = 1200;

            var body = Instantiate(Kit.I.Prop("Customer"), transform).transform;
            body.localScale *= Big;
            rig = new Rig(body);
            var skin = body.GetComponentInChildren<SkinnedMeshRenderer>();
            paint = Application.isPlaying ? skin.materials : skin.sharedMaterials;
            sword = new GameObject("Sword").transform;
            sword.SetParent(transform, false);
            sword.localScale = Vector3.one * Long;
            foreach (var look in Instantiate(Kit.I.Prop("ComplaintHis"), sword).GetComponentsInChildren<Renderer>())
                if (look.name.StartsWith("Chain")) chain[look.name[5] - '0'] = look.gameObject;

            LineRenderer Line(float wide, int points)
            {
                var line = new GameObject("Line").AddComponent<LineRenderer>();
                line.transform.SetParent(transform, false);
                (line.sharedMaterial, line.widthMultiplier, line.positionCount) = (Kit.I.black, wide, points);
                return line;
            }
            (cord, string_) = (Line(1.1f, 14), Line(0.5f, 2));
            string_.enabled = false;
            telephone = Instantiate(Kit.I.Prop("PhoneBase"), transform).transform;
            telephone.SetPositionAndRotation(Phone, Quaternion.Euler(0, 90, 0) * telephone.rotation);
            for (var i = 0; i < 2; i++)
            {
                numbers[i] = Paint.Sign(i == 0 ? "39,999" : "40,000", "Head", new Color(1, 0.35f, 0.08f));
                numbers[i].transform.SetParent(transform, false);
                numbers[i].transform.SetPositionAndRotation(Board, Quaternion.LookRotation(Vector3.left));
                numbers[i].transform.localScale = Vector3.one * 15;
                numbers[i].SetActive(i == 0);
            }

            shutter = new GameObject("Metal") { layer = World.Layer }.transform;
            shutter.SetParent(transform, false);
            shutter.gameObject.AddComponent<BoxCollider>().size = new(8, Levels.HallDoor.y, Levels.HallDoor.x);
            for (var k = 0; k < 8; k++)
            {
                var slat = GameObject.CreatePrimitive(PrimitiveType.Cube);
                DestroyImmediate(slat.GetComponent<Collider>());
                slat.transform.SetParent(shutter, false);
                slat.transform.localScale = new(k % 2 == 0 ? 5 : 3, Levels.HallDoor.y / 8, Levels.HallDoor.x);
                slat.transform.localPosition = new(0, Levels.HallDoor.y * ((k + 0.5f) / 8 - 0.5f), 0);
                slat.GetComponent<Renderer>().sharedMaterial = Kit.I.Picture("Corrugated");
            }

            candles = new GameObject("Candles").AddComponent<Light>();
            candles.transform.SetParent(transform, false);
            (candles.color, candles.range) = (new(1, 0.62f, 0.26f), 420);
            hold = Speaker("Muzak", Phone);
            engine = Speaker("SawIdle", Kneels);
            (idling, cutting) = (engine.clip, Clip("SawRun"));

            (low.at, blade.at) = (new(0, Kneeling, 0), Quaternion.identity);
            for (var i = 0; i < 2; i++) feet[i] = Home(i);
            Animate(0);
            // He's been there a while: everything's come to rest.
            for (var k = 0; k < 240; k++) Animate(1 / 60f);
        }

        static AudioClip Clip(string name) => System.Array.Find(Kit.I.sounds, s => s.name == name);

        AudioSource Speaker(string name, Vector3 at)
        {
            var source = new GameObject(name).AddComponent<AudioSource>();
            source.transform.SetParent(transform, false);
            source.transform.position = at;
            (source.clip, source.loop, source.playOnAwake, source.spatialBlend, source.rolloffMode, source.minDistance, source.maxDistance, source.dopplerLevel) = (Clip(name), true, false, 0.9f, AudioRolloffMode.Linear, 160, 1500, 0);
            return source;
        }

        /// Dead, before you got here.
        void Lie()
        {
            (Now, health, topple) = (Part.Dead, 0, 1);
            Cord(false);
            Next();
            sword.gameObject.SetActive(false);
            for (var k = 0; k < 240; k++) Animate(1 / 60f);
        }

        /// Dev: straight to the fight, or to the end of it.
        public void Skip(bool end)
        {
            Cord(false);
            Next();
            You.Place(Kneels + Vector3.right * 330 + Vector3.up, -Mathf.PI / 2);
            Go(Part.Fighting);
            yaw = 90;
            if (end) Damage(Full, Vector3.left, Wound.Shot);
        }

        void Go(Part part) => (Now, t, spoken) = (part, 0, 0);
        void Go(Move move) => (Doing, t, hit, began) = (move, 0, false, false);

        /// Something said once, `at` seconds into whatever's going on.
        void Say(int which, float at, string words)
        {
            if (spoken != which || t < at) return;
            spoken++;
            Hunter.Shout(words, true);
        }

        void Next()
        {
            numbers[0].SetActive(false);
            numbers[1].SetActive(true);
        }

        /// Out of the wall, telephone and all.
        void Cord(bool heard = true)
        {
            cord.enabled = false;
            hold.Stop();
            if (heard)
            {
                Sfx.At("Click", Phone);
                Sfx.At("Clank", Phone, 0.5f);
                Fx.I.Throw(telephone.GetComponentInChildren<MeshFilter>().transform, Phone + Vector3.right * 20, new(170, 160, -60), 30);
            }
            telephone.gameObject.SetActive(false);
        }

        public override void Damage(float amount, Vector3 direction, Wound wound)
        {
            if (!Alive) return;
            if (Now == Part.Holding) Hang();
            amount *= Now != Part.Fighting ? 0.25f : Doing == Move.Stuck ? Winded : Doing == Move.Stall ? 1.3f : 1;
            health -= amount;
            flash = 1;
            lean.going += Quaternion.Euler(0, -yaw, 0) * new Vector3(direction.z, 0, -direction.x) * Mathf.Min(amount, 90);
            var at = Middle - direction * 34 + Random.insideUnitSphere * 18;
            Fx.I.Dust(at, -direction, true);
            if (Random.value < 0.3f) Fx.I.Blood(at, direction, 5);
            if (Random.value < 0.2f) Sfx.At("Clank", Middle, 0.4f);
            if (health > 0) return;
            health = 0;
            Go(Part.Dying);
            Sfx.At("SawStall", Middle);
            Hunter.Shout("OH", true);
        }

        /// You've cut him off.
        void Hang()
        {
            Go(Part.Cut);
            Cord();
            lean.going += new Vector3(90, 0, 40);
            Game.I.Player.Shake(0.4f);
        }

        // ---- what he's trying to do ----

        public void Tick(float dt)
        {
            t += dt;
            var you = You.State.position;
            var to = Movement.Flat(you - state.position);
            var inside = you.x < Levels.CourtEnd - 60;
            Hush = Mathf.MoveTowards(Hush, Now <= Part.Rising && inside ? 1 : 0, dt * 0.8f);
            shut = Alive && Now > Part.Holding && (shut || (inside && t > 1));
            var wish = Vector2.zero;
            void Face(Vector3 where, float quick) { if (where.sqrMagnitude > 1) yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(where.x, where.z) * Mathf.Rad2Deg, quick * dt); }
            switch (Now)
            {
                case Part.Holding:
                    if (!hold.isPlaying && (inside || to.magnitude < 1500)) hold.Play();
                    if (inside && spoken < 2)
                    {
                        if (spoken == 0) t = 0;
                        Say(0, 0, "THANK YOU FOR HOLDING. YOU ARE NUMBER... ONE... IN THE QUEUE");
                        Say(1, 3.2f, "PRAISE BE");
                    }
                    if (inside && to.magnitude < Near) Hang();
                    break;
                case Part.Cut:
                    if (!began && t > 0.5f)
                    {
                        began = true;
                        Sfx.At("Dial", Phone);
                    }
                    if (numbers[0].activeSelf && t > 1.7f)
                    {
                        Next();
                        Sfx.At("Chime", Board);
                    }
                    Say(0, 1, "HELLO?");
                    if (t > 3.1f) Go(Part.Rising);
                    break;
                case Part.Rising:
                    Say(0, 0.5f, "I WAS NEXT");
                    if (t > 0.6f) Face(to, 130);
                    if (t < 1.7f) break;
                    Go(Part.Fighting);
                    Go(Move.Stall);
                    break;
                case Part.Fighting:
                    Fight(dt, to, you.y - state.position.y, Face, ref wish);
                    break;
                case Part.Dying:
                    Say(0, 1.5f, "WOULD YOU... TAKE... A SHORT SURVEY");
                    if (t > 1.9f && !left)
                    {
                        // The sword's yours.
                        dropped = Movement.Flat(state.position) + Quaternion.Euler(0, yaw, 0) * new Vector3(62, 0, 20);
                        dropped.z = Mathf.Clamp(dropped.z, -Levels.HallMiddle - 330, -Levels.HallMiddle + 330);
                        left = Found.Put(WeaponKind.Knife, dropped, "Complaint");
                        began = true;
                        sword.gameObject.SetActive(false);
                        Sfx.At("Clank", state.position);
                    }
                    if (topple < 1) break;
                    You.Shake(0.8f);
                    Sfx.At("Thud", state.position);
                    Sfx.At("Clobber", state.position, 0.6f);
                    for (var i = 0; i < 12; i++) Fx.I.Smoke(state.position + Quaternion.Euler(0, yaw, 0) * new Vector3(Random.Range(-40, 40f), 6, Random.Range(0, 110f)), 50);
                    Go(Part.Dead);
                    break;
                case Part.Dead:
                    if (!began || left) break;
                    began = false;
                    Game.I.Taken.Add(Kneels);
                    // One secret, wherever he happened to drop it.
                    Game.I.Secrets.RemoveWhere(s => s.at == dropped);
                    Game.I.Secrets.Add((Game.I.LevelIndex, Kneels));
                    break;
            }
            if (Now is Part.Holding or Part.Dead) return;
            previous = state.position;
            state = Movement.Step(state, new MoveInput { wish = wish, yaw = yaw * Mathf.Deg2Rad }, tuning, dt);
            state.position.x = Mathf.Min(state.position.x, Levels.CourtEnd - 80); // he never leaves
        }

        delegate void Facing(Vector3 where, float quick);

        void Fight(float dt, Vector3 to, float up, Facing face, ref Vector2 wish)
        {
            var quick = Cross ? 0.72f : 1;
            var front = Quaternion.Euler(0, yaw, 0);
            var at = Quaternion.Inverse(front) * to;
            void Strike(float hurt, Vector3 push)
            {
                hit = true;
                Game.I.HurtPlayer(hurt, "CUSTOMER LOYALTY");
                You.Shove(front * push);
                Sfx.At("Chop", You.State.position);
            }
            void Teeth(int many, float wide)
            {
                var tip = state.position + front * new Vector3(0, 26, 96);
                var aim = You.State.position + Vector3.up * 34 - tip;
                for (var i = 0; i < many; i++) Slug.Fire(tip, Quaternion.Euler(0, wide * (i / (many - 1f) - 0.5f), 0) * aim.normalized, ToothHurt);
            }
            switch (Doing)
            {
                case Move.Walk:
                    face(to, 170);
                    if (to.magnitude > 120) wish = Vector2.up;
                    if (t < wait) break;
                    // Every so often it conks out on him.
                    if (++count % (Cross ? 6 : 4) == 0) Go(Move.Stall);
                    else if (to.magnitude > 330) Go(count % 2 == 0 ? Move.Cleave : Move.Rush);
                    else Go(count % 2 == 0 ? Move.Sweep : Move.Cleave);
                    if (count % 3 == 1) Hunter.Shout(Complaints[count / 3 % Complaints.Length]);
                    break;
                case Move.Cleave:
                    if (t < Hauled * quick - 0.15f)
                    {
                        face(to, 260);
                        wish = Vector2.up * (to.magnitude > 90 ? 0.6f : 0);
                        break;
                    }
                    if (!began && t > Hauled * quick - 0.1f)
                    {
                        began = true;
                        Sfx.At("Heave", Middle);
                    }
                    if (t < Hauled * quick + 0.13f) break;
                    if (at.z is > -20 and < 150 && Mathf.Abs(at.x) < 38 && up < 110 && You.State.dash == null) Strike(CleaveHurt, new(0, 330, 420));
                    var floor = state.position + front * Vector3.forward * 104;
                    for (var i = 0; i < 6; i++) Fx.I.Dust(floor + Random.insideUnitSphere * 12, Vector3.up, true);
                    You.Shake(0.7f);
                    Sfx.At("Clobber", floor);
                    Sfx.At("Boom", floor, 0.35f);
                    // And some of its teeth come off.
                    if (to.magnitude > 190) Teeth(Cross ? 7 : 5, 34);
                    dug = true;
                    Go(Move.Stuck);
                    break;
                case Move.Stuck:
                    if (Random.value < 0.35f) Fx.I.Dust(state.position + front * new Vector3(Random.Range(-6, 6f), dug ? 2 : 54, 104), Vector3.up + Random.insideUnitSphere, true);
                    if (t < (Cross ? 0.95f : 1.5f)) break;
                    wait = Cross ? 0.25f : 0.6f;
                    Go(Move.Walk);
                    break;
                case Move.Sweep:
                    if (t < Drawn * quick - 0.12f) face(to, 300);
                    if (t < Drawn * quick) { wish = Vector2.up * (to.magnitude > 90 ? 0.8f : 0); break; }
                    if (!began)
                    {
                        began = true;
                        Sfx.At("Heave", Middle);
                        if (Cross && to.magnitude > 200) Teeth(9, 70);
                    }
                    if (!hit && t > Drawn * quick + 0.08f && t < Drawn * quick + 0.32f && to.magnitude < 138 && at.z > -30 && up < Over && You.State.dash == null) Strike(SweepHurt, new(-420, 260, 120));
                    if (t < Drawn * quick + 0.6f) break;
                    wait = Cross ? 0.3f : 0.8f;
                    Go(Move.Walk);
                    break;
                case Move.Rush:
                    if (t < Braced * quick)
                    {
                        face(to, 420);
                        way = front * Vector3.forward;
                        break;
                    }
                    if (!began)
                    {
                        began = true;
                        Sfx.At("Whoosh", Middle);
                        Hunter.Shout("COMING THROUGH. I HAVE A RECEIPT");
                    }
                    var gone = state.position;
                    state.velocity = way * Dash + Vector3.up * state.velocity.y;
                    if (!hit && at.z is > -10 and < 112 && Mathf.Abs(at.x) < 40 && up < 100 && You.State.dash == null) Strike(RushHurt, new(0, 380, 640));
                    var into = World.CastRay(gone + Vector3.up * 40, way * 112, out var wall);
                    if (!into && t < Braced * quick + 1.3f) break;
                    state.velocity = Vector3.zero;
                    wait = 0.7f;
                    if (into)
                    {
                        You.Shake(0.7f);
                        Sfx.At("Clobber", Middle);
                        for (var i = 0; i < 6; i++) Fx.I.Dust(wall.point + Random.insideUnitSphere * 10, wall.normal, true);
                    }
                    dug = false;
                    Go(into ? Move.Stuck : Move.Walk);
                    break;
                case Move.Stall:
                    for (var k = 0; k < 3; k++)
                        if (t >= Pulled(k) && t - dt < Pulled(k)) Sfx.At(k < 2 ? "SawStall" : "SawStart", Middle);
                    face(to, 60);
                    if (count > 0 && !began) Hunter.Shout(count % 8 == 0 ? "IT'S STILL UNDER WARRANTY" : "COME ON. COME ON", true);
                    began = true;
                    if (t < Pulls) break;
                    wait = 0.3f;
                    Go(Move.Walk);
                    break;
            }
        }

        static readonly string[] Complaints = { "I'D LIKE TO SPEAK TO A MANAGER", "I HAVE BEEN VERY PATIENT", "THIS CALL MAY BE RECORDED", "I AM GIVING YOU ONE STAR", "I KNOW THE FOUNDER PERSONALLY", "NINETEEN YEARS I HELD" };

        /// When he yanks it, each of the three times.
        static float Pulled(int k) => 0.55f + 0.5f * k;

        // ---- where that puts him ----

        /// Hips to the floor, and how much lower they are on one knee.
        const float Kneeling = -15 * Big;

        void LateUpdate()
        {
            if (Game.I && !Game.I.Playing)
            {
                if (hold.isPlaying) hold.volume = 0;
                engine.volume = 0;
                return;
            }
            var dt = Time.deltaTime;
            hold.volume = 0.8f * Settings.Loudness("Muzak");
            transform.position = Vector3.zero;
            for (var left_ = Mathf.Min(dt, 0.1f); left_ > 0; left_ -= 1 / 90f) Animate(Mathf.Min(left_, 1 / 90f));
            // It runs whenever he isn't trying to start it.
            var on = Now == Part.Fighting && (Doing != Move.Stall || t > Pulled(2) + 0.35f);
            var hard = on && Doing is Move.Cleave or Move.Stuck or Move.Sweep or Move.Rush;
            revs = Mathf.MoveTowards(revs, !on ? 0 : hard ? 1 : 0.35f, dt * 3);
            var clip = hard ? cutting : idling;
            if (on && (!engine.isPlaying || engine.clip != clip)) { engine.clip = clip; engine.Play(); }
            if (!on && engine.isPlaying) engine.Stop();
            engine.transform.position = sword.position;
            engine.volume = 0.7f * Settings.Loudness("SawRun");
            ran += dt * revs * 40;
            for (var i = 0; i < 3; i++) chain[i].SetActive(i == (int)ran % 3);
            if (hard && Random.value < dt * 14) Fx.I.Smoke(sword.TransformPoint(new(0, 2.6f, 9)), 12);
            candles.intensity = Fx.Bright((Now == Part.Dead ? 0 : 0.3f) * (0.9f + 0.1f * Mathf.PerlinNoise1D(Time.time * 7)));
            shutter.position = Vector3.MoveTowards(shutter.position == Vector3.zero ? Hatch(false) : shutter.position, Hatch(shut), dt * 420);
            flash = Mathf.MoveTowards(flash, 0, dt * 9);
            foreach (var m in paint) if (!m.name.Contains("glow_")) m.SetColor("_EmissionColor", Color.white * (flash * 0.4f));
        }

        static Vector3 Hatch(bool down) => V(Levels.CourtEnd - Thick / 2, Levels.HallDoor.y * (down ? 0.5f : 1.52f), Levels.HallMiddle);

        /// Where a foot belongs, for how he's standing.
        Vector3 Home(int i)
        {
            var s = i == 0 ? -1 : 1;
            var knelt = Mathf.Clamp01(low.at.y / Kneeling);
            var stood = new Vector3(s * 8, 0, s * -4);
            var knee = i == 0 ? new Vector3(-6, 0, -17) : new Vector3(8, 0, 13);
            var flat = new Vector3(s * 8, 0, -8);
            return Movement.Flat(state.position) + Quaternion.Euler(0, yaw, 0) * (Vector3.Lerp(Vector3.Lerp(stood, knee, knelt), flat, topple) * Big) + Vector3.up * state.position.y;
        }

        /// For a test: him doing that, by himself, for as long as it's asked to go on.
        public void Try(Part part, Move move)
        {
            Go(move);
            Go(part);
            dug = true;
        }

        public void Try(float dt)
        {
            t += dt;
            Animate(dt);
        }

        public Vector3 Sword => grip.at;

        void Animate(float dt)
        {
            Vector3 want, points, over = Vector3.up, bend, hand = default;
            float quick = 7, deep = 0;
            var both = false;
            var front = Quaternion.Euler(0, yaw, 0);
            var t = Now == Part.Fighting ? this.t : 0;
            var hurry = Cross ? 0.72f : 1;
            var sway = Mathf.Sin(Time.time * 1.6f);
            // Coming at you: up and across him, his other arm out in front.
            (want, points, bend) = (new Vector3(25, 50 + sway, 25), new Vector3(-0.35f, 0.8f, 0.5f), new Vector3(8, -8, 0));
            hand = new(-29, 52 - sway, 26);
            switch (Now)
            {
                case Part.Holding or Part.Cut: // stood on its point in front of him
                    (want, points, bend, deep, both, over) = (new Vector3(3, 71, 27), new Vector3(0, -1, 0.04f), new Vector3(20 + sway, 0, 0), Kneeling, true, Vector3.back);
                    if (Now == Part.Cut) bend = new(this.t > 1 ? 2 : 24, 0, this.t > 1 ? -9 : 0);
                    break;
                case Part.Rising:
                    quick = 4;
                    if (this.t < 0.5f) (want, points, bend, deep, both, over) = (new Vector3(3, 74, 25), new Vector3(0, -1, 0.04f), new Vector3(28, 0, 0), Kneeling * 0.8f, true, Vector3.back);
                    break;
                case Part.Dying:
                    quick = 4;
                    (want, points, bend, deep, both, over) = (new Vector3(3, 71, 27), new Vector3(0, -1, 0.04f), new Vector3(this.t < 1.5f ? 10 : 34, 0, 0), Kneeling, this.t < 1.9f, Vector3.back);
                    hand = new(-24, 30, 24);
                    if (this.t > 1.9f) want = new(24, 28, 24);
                    if (this.t > 2.8f) topple = Mathf.Min(1, topple + dt * (0.4f + 2.6f * topple));
                    break;
                case Part.Dead:
                    (want, points, bend, deep, hand) = (new Vector3(30, 66, 6), Vector3.up, new Vector3(4, 0, 0), Kneeling, new Vector3(-30, 74, 5));
                    break;
                case Part.Fighting:
                    switch (Doing)
                    {
                        case Move.Cleave when t < Hauled * hurry:
                            (want, points, bend, both, quick) = (new Vector3(6, 101, 6), new Vector3(0.05f, 0.75f, -0.66f), new Vector3(-17, 10, 0), true, 8);
                            break;
                        case Move.Cleave or Move.Stuck when Doing == Move.Cleave || dug:
                            (want, points, bend, both, quick) = (new Vector3(1, 37, 46), new Vector3(0, -0.55f, 0.83f), new Vector3(42, 0, 0), true, 21);
                            deep = -8 * Big;
                            // Hauling at it.
                            if (Doing == Move.Stuck) (want, bend) = (want + new Vector3(0, 2 * Mathf.Sin(t * 13), -2.5f * Mathf.Max(0, Mathf.Sin(t * 6.5f))), bend + new Vector3(-9 * Mathf.Max(0, Mathf.Sin(t * 6.5f)), 4 * Mathf.Sin(t * 13), 0));
                            break;
                        case Move.Sweep when t < Drawn * hurry:
                            (want, points, bend, quick, over) = (new Vector3(39, 46, 6), new Vector3(0.95f, 0.05f, -0.3f), new Vector3(9, 40, 6), 8, Vector3.up);
                            deep = -4 * Big;
                            break;
                        case Move.Sweep:
                            (want, points, bend, quick) = (t < Drawn * hurry + 0.12f ? new Vector3(14, 27, 46) : new Vector3(-20, 34, 42), t < Drawn * hurry + 0.1f ? new Vector3(0.1f, -0.12f, 1) : new Vector3(-0.8f, 0, 0.6f), new Vector3(19, -40, -6), 17);
                            hand = new(-40, 50, -2);
                            deep = -5 * Big;
                            break;
                        case Move.Rush or Move.Stuck:
                            var back = Doing == Move.Rush && t < Braced * hurry;
                            (want, points, bend, quick) = (new Vector3(16, 52, back ? 14 : 40), new Vector3(-0.06f, 0.03f, 1), new Vector3(back ? 6 : 26, 14, 0), 11);
                            if (Doing == Move.Stuck) bend += new Vector3(-9 * Mathf.Max(0, Mathf.Sin(t * 6.5f)), 4 * Mathf.Sin(t * 13), 0);
                            hand = new(-24, 62, 30);
                            deep = -4 * Big;
                            break;
                        case Move.Stall:
                            (want, points, bend, over) = (new Vector3(8, 47, 29), new Vector3(0.1f, 0.4f, 0.9f), new Vector3(17, 6, 0), new Vector3(-0.35f, 0.9f, -0.2f));
                            break;
                    }
                    break;
            }

            lean.To(bend, quick * 0.9f, 0.7f, dt);
            low.To(new(0, deep, 0), Now == Part.Rising ? 3.4f : 6, 0.85f, dt);
            grip.To(want, quick, 0.75f, dt);
            blade.To(Quaternion.LookRotation(points, over), quick * 1.1f, 0.72f, dt);

            var at = Game.I && Alive ? Vector3.Lerp(previous, state.position, Game.Blend) : state.position;
            Feet_(dt, at);
            // On to whichever foot's on the ground, and down between the two.
            var across = Quaternion.Inverse(front) * ((feet[0] + feet[1]) / 2 - at);
            var stepping = Mathf.Max(Mathf.Sin(Mathf.PI * Mathf.Clamp01(step[0])), Mathf.Sin(Mathf.PI * Mathf.Clamp01(step[1])));
            var side = step[0] < 1 ? 1 : step[1] < 1 ? -1 : 0;
            var fallen = Mathf.SmoothStep(0, 1, topple) * topple;
            var tip = front * Quaternion.Euler(82 * fallen, 0, 0);
            Quaternion Bent(float share) => tip * Quaternion.Euler(lean.at * share + new Vector3(0, 0, -side * 3 * stepping * share));
            rig.body.SetPositionAndRotation(at + Vector3.up * (9 * Big * fallen), front);
            var hips = rig.Rest("Hips") * Big + low.at + new Vector3(across.x * 0.35f + side * 2.4f * stepping, -1.5f * stepping - 0.8f, Mathf.Clamp(across.z * 0.5f, -12, 12));
            rig["Hips"].position = rig.body.position + tip * hips;
            rig.Turn("Hips", Bent(0.25f));
            rig.Turn("Spine", Bent(0.6f));
            rig.Turn("Chest", Bent(1));
            var look = tip * Quaternion.Euler(lean.at * 0.45f + (Now is Part.Holding ? new Vector3(14, 0, 0) : default));
            if (Now is Part.Rising or Part.Fighting && Game.I)
            {
                var eyes = Quaternion.Inverse(front) * (You.Eye.position - rig["Head"].position);
                look = front * Quaternion.Euler(Mathf.Clamp(-Mathf.Atan2(eyes.y, new Vector2(eyes.x, eyes.z).magnitude) * Mathf.Rad2Deg, -20, 25), Mathf.Clamp(Mathf.Atan2(eyes.x, eyes.z) * Mathf.Rad2Deg, -55, 55), 0);
            }
            rig.Turn("Head", look);
            for (var i = 0; i < 2; i++)
            {
                var (n, s) = (Side(i), i == 0 ? -1 : 1);
                var knelt = i == 0 ? Mathf.Clamp01(low.at.y / Kneeling) : 0;
                var lift = Mathf.Sin(Mathf.PI * Mathf.Clamp01(step[i]));
                var toe = Quaternion.Euler(Mathf.Lerp(58 * knelt, 84, topple) + 14 * lift, turned[i] + s * 7, 0);
                var ankle = feet[i] + Vector3.up * (rig.Rest("Foot" + n).y * Big + 9 * lift + 3 * Big * knelt);
                rig.Reach("Thigh" + n, "Shin" + n, "Foot" + n, ankle, front * new Vector3(s * 0.25f, Mathf.Lerp(0, -0.4f, knelt), 1), toe);
            }
            Arms(at, tip, front, hand, both);
        }

        /// One at a time, planted until he's gone too far past it. At a run they just go round.
        void Feet_(float dt, Vector3 at)
        {
            var going = Movement.Flat(state.velocity);
            if (Now == Part.Fighting && Doing == Move.Rush && going.magnitude > 300)
            {
                for (var i = 0; i < 2; i++)
                {
                    var a = (t * 2.1f + i * 0.5f) * 2 * Mathf.PI;
                    feet[i] = Home(i) + going.normalized * (36 * Mathf.Cos(a)) + Vector3.up * (16 * Mathf.Max(0, Mathf.Sin(a)));
                    (step[i], turned[i]) = (1, yaw);
                    if (Mathf.Sin(a) < 0 && Mathf.Sin(a - dt * 13.2f) >= 0) Land(i, 0.5f);
                }
                return;
            }
            for (var i = 0; i < 2; i++)
            {
                var home = Home(i) + going * (StepTime * 0.6f);
                if (step[i] < 1)
                {
                    step[i] = Mathf.Min(1, step[i] + dt / StepTime);
                    feet[i] = Vector3.Lerp(from[i], home, Mathf.SmoothStep(0, 1, step[i]));
                    turned[i] = Mathf.LerpAngle(turned[i], yaw, step[i]);
                    if (step[i] == 1 && Now != Part.Dead) Land(i, 0.35f);
                }
                else if (topple > 0) feet[i] = Vector3.Lerp(feet[i], home, 1 - Mathf.Exp(-6 * dt));
                else if (step[1 - i] >= 1 && (Movement.Flat(feet[i] - home).magnitude > 24 || Mathf.Abs(Mathf.DeltaAngle(turned[i], yaw)) > 26)) (step[i], from[i]) = (0, feet[i]);
            }
        }

        void Land(int i, float loud)
        {
            if (!Game.I || Now < Part.Rising) return;
            Sfx.At("Thud", feet[i], loud);
            Fx.I.Smoke(feet[i] + Vector3.up * 3, 16);
            You.Shake(0.22f * Mathf.Clamp01(1 - (You.State.position - feet[i]).magnitude / 420));
        }

        void Arms(Vector3 at, Quaternion tip, Quaternion front, Vector3 hand, bool both)
        {
            var hold_ = rig.body.position + tip * grip.at;
            var shiver = revs * 0.5f * new Vector3(Mathf.Sin(Time.time * 171), Mathf.Sin(Time.time * 143), 0);
            sword.rotation = tip * blade.at;
            sword.position = hold_ + shiver - sword.rotation * Hilt * Long;
            var points = sword.rotation * Vector3.forward;
            // Nothing's further off than he can get hold of it: if it would be, it comes to him.
            for (var k = 0; k < 4; k++)
            {
                sword.position -= Beyond(1, sword.TransformPoint(Hilt), points, front, out _);
                if (both) sword.position -= Beyond(0, sword.TransformPoint(Pommel), points, front, out _);
            }
            string_.enabled = false;
            for (var i = 0; i < 2; i++)
            {
                var (n, s) = (Side(i), i == 0 ? -1 : 1);
                var thumb = points;
                var there = sword.TransformPoint(i == 0 ? Pommel : Hilt);
                if (i == 0 && both) free.at = Quaternion.Inverse(tip) * (there - rig.body.position);
                else if (i == 0)
                {
                    free.To(hand, 8, 0.8f, 1 / 90f);
                    there = rig.body.position + tip * free.at;
                    thumb = tip * new Vector3(0.35f, 1, 0.1f).normalized;
                    if (Now == Part.Fighting && Doing == Move.Stall) (there, thumb) = Yank(there, thumb, front);
                    for (var k = 0; k < 3; k++) there -= Beyond(0, there, thumb, front, out _);
                    if (string_.enabled) string_.SetPosition(1, there);
                }
                Beyond(i, there, thumb, front, out var along);
                var rest = Vector3.ProjectOnPlane(Vector3.up, Along[i]).normalized;
                wrists[i] = there - along * (4.5f * Big);
                var turn = Quaternion.LookRotation(along, thumb) * Quaternion.Inverse(Quaternion.LookRotation(Along[i].normalized, rest));
                rig.Reach("Arm" + n, "Fore" + n, "Hand" + n, wrists[i], tip * new Vector3(s * 0.9f, -1, -0.25f), turn);
                // The plate goes some of the way with the arm under it.
                var chest = tip * Quaternion.Euler(lean.at);
                var was = chest * (rig.Rest("Fore" + n) - rig.Rest("Arm" + n));
                var now = rig["Fore" + n].position - rig["Arm" + n].position;
                rig.Turn("Pad" + n, Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(was, now), 0.38f) * chest);
            }
            candles.transform.position = rig["Chest"].position + tip * new Vector3(-6, 24, -26);
            if (!cord.enabled) return;
            Vector3 a = rig["Chest"].position + tip * new Vector3(-11, 6, 14), b = Phone + new Vector3(4, 2, 0);
            for (var i = 0; i < 14; i++)
            {
                var k = i / 13f;
                var p = Vector3.Lerp(a, b, k) + Vector3.down * (34 * Mathf.Sin(k * Mathf.PI));
                cord.SetPosition(i, new(p.x, Mathf.Max(p.y, 1), p.z));
            }
        }

        /// How much too far off a thing is for that hand, and which way the forearm comes in at it: square to what it's holding, or
        /// as near as it'll go.
        Vector3 Beyond(int i, Vector3 there, Vector3 thumb, Quaternion front, out Vector3 along)
        {
            along = (there - rig["Fore" + Side(i)].position).normalized + 0.8f * (Quaternion.FromToRotation(front * Vector3.up, thumb) * (front * Vector3.forward));
            along = Vector3.ProjectOnPlane(along, thumb).normalized;
            var arm = there - along * (4.5f * Big) - rig["Arm" + Side(i)].position;
            return arm.normalized * Mathf.Max(0, arm.magnitude - 0.99f * Reach);
        }

        /// His left hand goes to the cord, and rips it; three times.
        (Vector3, Vector3) Yank(Vector3 rest, Vector3 thumb, Quaternion front)
        {
            var knob = sword.TransformPoint(Pull);
            var off = Vector3.ProjectOnPlane(front * new Vector3(-0.9f, 0.55f, -0.35f), sword.up).normalized;
            float to = Mathf.SmoothStep(0, 1, (t - 0.15f) / 0.3f) * (1 - Mathf.SmoothStep(0, 1, (t - Pulled(2) - 0.25f) / 0.3f)), out_ = 0;
            for (var k = 0; k < 3; k++) if (t > Pulled(k)) out_ = Mathf.Clamp01((t - Pulled(k)) / 0.09f) * (1 - Mathf.SmoothStep(0, 1, (t - Pulled(k) - 0.14f) / 0.24f));
            var there = Vector3.Lerp(rest, knob + off * (20 * out_), to);
            if (to > 0.9f)
            {
                string_.enabled = out_ > 0.05f;
                string_.SetPosition(0, knob);
                string_.SetPosition(1, there);
            }
            return (there, Vector3.Slerp(thumb, sword.forward, to));
        }
    }
}
