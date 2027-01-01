using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// What goes on in the yard. Nobody walks aboard, so you have yourself sent: the signalman's eye lets you at the points,
    /// the train takes your crate through the door to the quay, the driver's hand works the crane, and you get in.
    public class Dispatch : Errand
    {
        /// How near you have to be to work something.
        const float Near = 80;
        /// The train: how fast it gets, how quickly, and how hard it stops.
        const float Top = 430, Gathers = 105, Brakes = 150;
        /// From the middle of the engine to the middle of the wagon, half of each, and how far along the wagon your crate stands.
        const float Coupled = 782, EngineHalf = 270, WagonHalf = 500, Forward = 250, Bogie = 370, Wagon = 56, Tall = 128;
        /// The crane: how long the hand takes to come along and then down, where it's kept, and how high it travels.
        const float Comes = 15, Lowers = 5, Parked = 8230, High = 690, Rail = 940;
        /// The way out: into the crate, up, along, down, and a while in the dark.
        const float In = 1.3f, Up = 5, Across = 10, Down = 12.4f, Over = 15.5f;

        static readonly (float when, string words)[] Script =
        {
            (0.5f, "WHO'S ON THE CRANE?"), (4.2f, "ONE MORE. L. DAY. HE'S LATE"), (8.6f, "PUT HIM AT THE BOTTOM"), (12.8f, "THAT'S THE LOT. CAST OFF"),
        };
        /// What it says if you try it without.
        static readonly Clue Against = new() { title = "THE SIGNAL'S AGAINST IT", words = "THE POINTS WANT SETTING. SIGNAL BOX, UP ON THE FOOTBRIDGE" }, Unhanded = new() { title = "HANDS ONLY", words = "IT WANTS THE CRANE DRIVER'S. HE'S GONE FISHING, ACROSS THE BASIN" };
        /// What's kept to say the hand's got hold of your crate.
        static readonly Vector3 Hooked = Freight.Crate;

        static Vector3 Eye_ => Freight.Needs[0].at;
        static Vector3 Hand => Freight.Needs[1].at;
        static bool Has(Vector3 what) => Game.I.Taken.Contains(what);

        Transform engine, wagon, crate, lever, door, trolley, hand;
        readonly Transform[] cables = new Transform[4];
        AudioSource wheels;
        /// How far along the line the engine is, and how fast it's going.
        float far = Freight.Waits, speed;
        bool running, braking;
        /// Seconds since you pulled the lever, sent for the hand, and got in; under 0 until then.
        float pulled = -1, lifting = -1, leaving = -1;
        Vector3 from;
        Quaternion looked;

        public override bool Out => Has(Hooked);
        public override string Done => Game.I.Level.done;
        protected override Clue[] Clues => Freight.Clues;

        public override (string what, string how) Aim
        {
            get
            {
                const string post = "NOBODY WALKS ABOARD. HAVE YOURSELF SENT";
                if (!Has(Freight.Throttle))
                {
                    if (Has(Freight.Points)) return ("THE LINE'S CLEAR TO THE QUAY", "SEND THE TRAIN. IT'S IN RETURNS, EAST");
                    return (post, Has(Eye_) ? "THE SIGNAL BOX IS ON THE FOOTBRIDGE. SHOW IT THE EYE" : "SET THE POINTS. THE SIGNALMAN'S ON TOP OF THE STACKS, WEST");
                }
                if (running) return ("THERE GOES YOUR CRATE", "STAY WITH THE TRAIN");
                if (lifting >= 0) return ("IT'S COMING FOR YOUR CRATE", "STAY ALIVE TILL IT'S GOT IT, SO TO SPEAK");
                return ("GET YOUR CRATE LIFTED", Has(Hand) ? "THE CRANE WORKS FROM UP THE STEPS, BESIDE THE LINE" : "THE CRANE WANTS ITS DRIVER'S HAND. HE'S FISHING, WEST OF HERE");
            }
        }

        public override Vector3? Goal
        {
            get
            {
                if (Out) return Freight.Dock;
                if (!Has(Freight.Throttle)) return Has(Freight.Points) ? Freight.Throttle : Has(Eye_) ? Freight.Points : Eye_;
                if (running) return new Vector3(0, 0, 5750);
                return lifting >= 0 ? Freight.Dock : Has(Hand) ? Freight.Console : Hand;
            }
        }

        public static Errand Begin(Transform parent)
        {
            var it = new GameObject("Dispatch").AddComponent<Dispatch>();
            it.transform.SetParent(parent, false);
            it.ToldAt = Game.I.Clock;
            it.Build();
            return it;
        }

        static void Solid(Transform on, Vector3 middle, Vector3 size)
        {
            var box = new GameObject("Metal") { layer = World.Layer }.AddComponent<BoxCollider>();
            box.transform.SetParent(on, false);
            (box.center, box.size) = (middle, size);
        }

        Transform Made(string prop, Transform on, Vector3 at, float yaw)
        {
            var go = Instantiate(Kit.I.Prop(prop), on).transform;
            go.SetLocalPositionAndRotation(at, Quaternion.Euler(0, yaw, 0) * go.localRotation);
            return go;
        }

        void Build()
        {
            Transform Part(string name)
            {
                var part = new GameObject(name).transform;
                part.SetParent(transform, false);
                return part;
            }
            // The train, each piece of it about its own middle and going towards +z.
            engine = Part("Loco");
            Made("Loco", engine, new(0, 8, 0), -90);
            Solid(engine, new(0, 31, 0), new(118, 62, 540));
            Solid(engine, new(0, 107, 50), new(74, 90, 404));
            Solid(engine, new(0, 121, -204), new(120, 118, 104));
            var beam = new GameObject("Beam").AddComponent<Light>();
            beam.transform.SetParent(engine, false);
            beam.transform.SetLocalPositionAndRotation(new(0, 130, 274), Quaternion.Euler(5, 0, 0));
            (beam.type, beam.spotAngle, beam.color, beam.range, beam.intensity) = (LightType.Spot, 64, new(1, 0.85f, 0.6f), 1400, Fx.Bright(7));
            wagon = Part("Flatcar");
            Made("Flatcar", wagon, new(0, 8, 0), 90);
            Solid(wagon, new(0, Wagon / 2, 0), new(118, Wagon, 1000));
            // Open on the left, which is the dock's side when it gets there.
            crate = Part("Crate");
            Made("CrateOne", crate, Vector3.zero, 0);
            Solid(crate, new(0, Tall / 2, 0), new(84, Tall, 84));
            wheels = engine.gameObject.AddComponent<AudioSource>();
            (wheels.clip, wheels.loop, wheels.playOnAwake, wheels.spatialBlend, wheels.rolloffMode, wheels.minDistance, wheels.maxDistance, wheels.dopplerLevel) =
                (System.Array.Find(Kit.I.sounds, s => s.name == "Train"), true, false, 0.7f, AudioRolloffMode.Linear, 400, 4500, 0);

            lever = Part("Lever");
            Made("LeverRed", lever, Vector3.zero, 0);
            lever.SetPositionAndRotation(new(-670, 300, 2886), Quaternion.Euler(Has(Freight.Points) ? -24 : 20, 0, 0));

            // What's across the line.
            if (!Has(Freight.Throttle))
            {
                door = Part("Door");
                door.position = Freight.Door;
                var size = Freight.DoorSize;
                Gate.Slab(door, size.x, "Corrugated", 0, size.y, size.z);
                Gate.Slab(door, size.x, "Hazard", size.y * 0.3f, size.y * 0.3f + 20, size.z + 3);
                var sign = Paint.Sign("SHUT", "Head", new Color(0.75f, 0.68f, 0.55f));
                sign.transform.SetParent(door, false);
                sign.transform.localPosition = new(0, size.y * 0.6f, -size.z / 2 - 1.5f);
                sign.transform.localScale = Vector3.one * 46;
                var way = door.gameObject.AddComponent<NavMeshObstacle>();
                (way.carving, way.center, way.size) = (true, Vector3.up * size.y / 2, size + Vector3.forward * 20);
            }
            else far = Freight.Stops;

            trolley = Part("Trolley");
            Made("CraneTrolley", trolley, Vector3.zero, 90);
            hand = Part("Hand");
            Made("CraneHand", hand, Vector3.zero, 0);
            for (var i = 0; i < cables.Length; i++)
            {
                var cable = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(cable.GetComponent<Collider>());
                cable.transform.SetParent(transform, false);
                cable.GetComponent<Renderer>().material = new Material(Kit.I.Picture("Plates"));
                cables[i] = cable.transform;
            }
            Roll();
            if (Out) Lift(Freight.Crate.z, Lid);
            else Lift(Parked, High);
        }

        /// How high the top of your crate is, on its wagon.
        static float Lid => Freight.Crate.y + Tall;

        /// Everything on the line, for how far along it's got.
        void Roll()
        {
            static void Set(Transform piece, float at)
            {
                var (front, back) = (Freight.Along(at + Bogie * (piece.name == "Loco" ? 0.5f : 1)).at, Freight.Along(at - Bogie * (piece.name == "Loco" ? 0.5f : 1)).at);
                piece.SetPositionAndRotation((front + back) / 2, Quaternion.LookRotation(front - back));
            }
            Set(engine, far);
            Set(wagon, far - Coupled);
            if (leaving < 0) crate.SetPositionAndRotation(wagon.TransformPoint(0, Wagon, Forward), wagon.rotation * Quaternion.Euler(0, -90, 0));
        }

        /// The crane's hand, its middle this far along the quay and this high, and what it's hung by. It's turned the way your
        /// crate is, so there's no finger across the front.
        void Lift(float z, float y, float swing = 0)
        {
            trolley.position = new(0, Rail, z);
            hand.SetPositionAndRotation(new(Mathf.Sin(swing) * 20, y, z + Mathf.Cos(swing * 0.7f) * swing), crate.rotation);
            for (var i = 0; i < cables.Length; i++)
            {
                Vector3 top = new(i < 2 ? 40 : -40, Rail, z + (i % 2 == 0 ? -40 : 40)), low = hand.TransformPoint(new(i % 2 == 0 ? -28 : 28, 92, i < 2 ? -12 : 12));
                cables[i].SetPositionAndRotation((top + low) / 2, Quaternion.FromToRotation(Vector3.up, top - low));
                cables[i].localScale = new(3, (top - low).magnitude, 3);
            }
        }

        static void Tell(string words)
        {
            Sfx.Play("Tannoy");
            Hunter.Shout(words, true);
        }

        static bool At(Vector3 what, float near = Near)
        {
            var to = Game.I.Player.State.position - what;
            return Movement.Flat(to).magnitude < near && Mathf.Abs(to.y) < 60;
        }

        public override void Tick(float dt)
        {
            var game = Game.I;
            if (leaving >= 0) return;
            base.Tick(dt);
            if (!Has(Freight.Throttle) && Reading == null && Near_(Freight.Yours)) Hold(Freight.Yours, 0.3f);
            if (!Has(Freight.Points) && Has(Freight.Needs[0].gate) && At(Freight.Points, 60))
            {
                game.Taken.Add(Freight.Points);
                (ToldAt, pulled) = (game.Clock, 0);
                Sfx.At("Clank", lever.position);
                Sfx.Play("Groan", 0.5f);
                game.Save(Freight.Points + Vector3.up * 2);
                Tell("THE POINTS HAVE BEEN SET FOR THE QUAY. WHOEVER DID THAT, WELL DONE");
            }
            if (pulled is >= 0 and < 1)
            {
                pulled = Mathf.Min(pulled + dt * 2.5f, 1);
                lever.rotation = Quaternion.Euler(Mathf.Lerp(20, -24, pulled * pulled), 0, 0);
            }
            if (!Has(Freight.Throttle) && At(Freight.Throttle))
            {
                if (!Has(Freight.Points)) Hold(Against, 0.3f);
                else Send();
            }
            if (running) Run(dt);
            if (Has(Freight.Throttle) && !running && lifting < 0 && !Out && At(Freight.Console, 60))
            {
                if (!Has(Hand)) Hold(Unhanded, 0.3f);
                else
                {
                    (lifting, ToldAt) = (0, game.Clock);
                    Sfx.Play("Chime");
                    Sfx.At("Groan", trolley.position);
                    Tell("THE CRANE IS MOVING. WHO'S MOVING THE CRANE?");
                    for (var i = Freight.Last.from; i < Freight.Last.to; i++) if (game.Crowd[i].Dormant) game.Crowd[i].Rouse(true);
                }
            }
            if (lifting >= 0 && !Out) Fetch(dt);
        }

        static bool Near_(Clue clue)
        {
            var eye = Game.I.Player.Eye;
            return Vector3.Distance(clue.at, eye.position) < 125 && Vector3.Angle(eye.forward, clue.at - eye.position) < 30;
        }

        void Send()
        {
            var game = Game.I;
            game.Taken.Add(Freight.Throttle);
            (running, ToldAt) = (true, game.Clock);
            Sfx.At("Groan", engine.position + Vector3.up * 60);
            Sfx.Play("Clank");
            wheels.Play();
            game.Player.Shake(0.4f);
            Tell("RETURNS IS LEAVING. STAND CLEAR OF THE... STAND CLEAR");
        }

        /// The train's on its way: with you on it, in front of it, or after it.
        void Run(float dt)
        {
            var game = Game.I;
            var left = Freight.Stops - far;
            speed = Mathf.Min(speed + Gathers * dt, Top, Mathf.Sqrt(2 * Brakes * left) + 6);
            if (!braking && left < Top * Top / (2 * Brakes))
            {
                braking = true;
                Sfx.At("Brakes", engine.position);
            }
            wheels.volume = Mathf.Clamp01(speed / 260) * Settings.Loudness("Train");
            wheels.pitch = 0.6f + 0.4f * speed / Top;
            var you = game.Player.State.position;
            Transform under = null;
            foreach (var piece in new[] { engine, wagon })
            {
                var at = piece.InverseTransformPoint(you);
                if (Mathf.Abs(at.x) < 72 && Mathf.Abs(at.z) < (piece == engine ? EngineHalf : WagonHalf) + 8 && at.y > Wagon - 6 && (game.Player.State.onGround || at.y < 330)) under = piece;
            }
            var was = under ? under.InverseTransformPoint(you) : default;
            var faced = under ? under.eulerAngles.y : 0;
            far = Mathf.Min(far + speed * dt, Freight.Stops);
            Roll();
            if (under) game.Player.Carry(under.TransformPoint(was) - you, Mathf.DeltaAngle(faced, under.eulerAngles.y));
            else foreach (var piece in new[] { engine, wagon }) Aside(piece);
            Physics.SyncTransforms();
            foreach (var target in Target.All)
                if (target is Hunter { Dormant: false } && target.Alive && engine.InverseTransformPoint(target.Feet) is var it && Mathf.Abs(it.x) < 74 && it.z is > 120 and < 310 && it.y < 90) hit.Add(target);
            foreach (var target in hit) target.Damage(999, engine.forward, Wound.Blast);
            hit.Clear();
            if (Random.value < 0.35f) Fx.I.Smoke(engine.TransformPoint(0, 176, 190) + Random.insideUnitSphere * 8, 34);
            if (speed > 60 && Random.value < (braking ? 0.8f : 0.1f)) Fx.I.Dust(engine.TransformPoint(Random.value < 0.5f ? -50 : 50, 8, Random.Range(-200, 200)), Vector3.up, true);
            if (door && far + EngineHalf >= Freight.DoorAt - 6) Break();
            if (left > 1) return;
            (running, speed, ToldAt) = (false, 0, game.Clock);
            wheels.Stop();
            Sfx.At("Clank", wagon.position);
            Tell("RETURNS HAS ARRIVED AT THE QUAY. THROUGH THE DOOR");
        }

        readonly System.Collections.Generic.List<Target> hit = new();

        /// Hit by it, or only leant on.
        void Aside(Transform piece)
        {
            const float wide = 78;
            var player = Game.I.Player;
            var at = piece.InverseTransformPoint(player.State.position);
            var half = (piece == engine ? EngineHalf : WagonHalf) + 16;
            if (Mathf.Abs(at.x) >= wide || Mathf.Abs(at.z) >= half || at.y >= Wagon - 6) return;
            var side = at.x < 0 ? -1 : 1;
            player.Carry(piece.right * (side * wide - at.x), 0);
            if (piece != engine || at.z < EngineHalf - 60 || speed < 90) return;
            player.Shove(piece.right * side * 420 + Vector3.up * 220);
            player.Shake(0.8f);
            Sfx.Play("Thud");
            Game.I.HurtPlayer(25);
        }

        void Break()
        {
            var at = Freight.Door + Vector3.up * 110;
            for (var i = 0; i < 16; i++)
            {
                // Torn off, and nothing to trip over.
                var bit = GameObject.CreatePrimitive(PrimitiveType.Cube);
                DestroyImmediate(bit.GetComponent<Collider>());
                bit.transform.localScale = new(Random.Range(24, 90), Random.Range(30, 110), 5);
                bit.GetComponent<Renderer>().material = new Material(Kit.I.Picture(i % 4 == 0 ? "Hazard" : "Corrugated")) { mainTextureScale = new(0.5f, 0.6f) };
                Fx.I.Throw(bit.transform, at + new Vector3(Random.Range(-170, 170), Random.Range(-90, 150), 30), new Vector3(Random.Range(-260, 260), Random.Range(140, 460), Random.Range(260, 760)), 9);
                Destroy(bit);
            }
            foreach (var chip in new[] { -150, 0, 150 }) Fx.I.Explosion(at + Vector3.right * chip, 70);
            Sfx.At("Boom", at);
            Sfx.Play("Clank");
            Game.I.Player.Shake(1);
            Destroy(door.gameObject);
            door = null;
        }

        /// The hand comes along, stops over your crate and feels for it.
        void Fetch(float dt)
        {
            var game = Game.I;
            var then = lifting;
            lifting += dt;
            var along = Mathf.SmoothStep(0, 1, lifting / Comes);
            var down = Mathf.SmoothStep(0, 1, (lifting - Comes) / Lowers);
            Lift(Mathf.Lerp(Parked, Freight.Crate.z, along), Mathf.Lerp(High, Lid, down), 10 * Mathf.Sin(lifting * 1.9f) * (1 - down));
            if (Mathf.Floor(then / 1.6f) != Mathf.Floor(lifting / 1.6f) && lifting < Comes) Sfx.At("Groan", trolley.position, 0.5f);
            if (then < 9 && lifting >= 9) Tell("THERE'S NOTHING ON THE SHEET FOR TONIGHT. STOP THAT CRATE");
            if (lifting < Comes + Lowers) return;
            game.Taken.Add(Hooked);
            ToldAt = game.Clock;
            Sfx.At("Clank", crate.position + Vector3.up * Tall);
            game.Player.Shake(0.2f);
            game.Save(Freight.Dock + Vector3.up);
        }

        /// In you get. True once you've been put down again.
        public override bool Left()
        {
            var game = Game.I;
            if (leaving < 0)
            {
                leaving = 0;
                (from, looked) = (game.Player.Eye.position, game.Player.Eye.rotation);
                far = Freight.Stops;
                Roll();
                Sfx.Play("Thud");
                FindAnyObjectByType<Exit>().gameObject.SetActive(false);
                See();
            }
            var then = leaving;
            leaving += Time.fixedDeltaTime;
            if (GameInput.Pressed(Act.Jump) && leaving > 1) leaving = Over;
            foreach (var (when, words) in Script) if (then < when && leaving >= when) Hunter.Shout(words, true);
            if (then < In && leaving >= In) Sfx.Play("Clank");
            if (then < In + 0.2f && leaving >= In + 0.2f) Sfx.Play("Groan");
            if (then < Across && leaving >= Across) Sfx.Play("Groan");
            if (then < Down && leaving >= Down) Sfx.Play("Thud");
            return leaving >= Over;
        }

        void Update()
        {
            if (leaving >= 0 && Game.I.Playing) See();
        }

        /// Everything in the last of it, for how long you've been in there.
        void See()
        {
            var t = leaving + Mathf.Clamp(Time.time - Time.fixedTime, 0, Time.fixedDeltaTime);
            static float Ease(float from, float to, float t) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, to, t));
            float up = Ease(In + 0.2f, Up, t), along = Ease(Up - 0.6f, Across, t), down = Ease(Across, Down, t);
            var y = Mathf.Lerp(Mathf.Lerp(Freight.Crate.y, 545, up), 400, down);
            var z = Mathf.Lerp(Freight.Crate.z, Freight.Hatch.z, along);
            var swing = up * (1 - down * 0.7f);
            crate.SetPositionAndRotation(new(0, y, z), Quaternion.Euler(3.5f * swing * Mathf.Sin(t * 1.5f), -90 - 82 * up + 7 * swing * Mathf.Sin(t * 0.8f), 3 * swing * Mathf.Sin(t * 1.1f)));
            Lift(z, y + Tall);
            // Turned round with your back against the boards.
            var into = Ease(0, In, t);
            var eye = Vector3.Lerp(from, crate.TransformPoint(0, 72, -14), into);
            Eyes = (eye, Quaternion.Slerp(looked, crate.rotation * Quaternion.Euler(9 * up * (1 - along * 0.5f), 0, 0), into));
            Game.I.Dark = Mathf.Max(Ease(Across + 0.9f, Down - 0.35f, t), Game.I.Dark);
        }

        public override void Skip(int to)
        {
            var game = Game.I;
            game.Taken.Add(Eye_);
            game.Taken.Add(Freight.Needs[0].gate);
            if (to < 0) return; // only as far as the signal box
            game.Taken.Add(Freight.Points);
            game.Taken.Add(Freight.Throttle);
            if (door) Destroy(door.gameObject);
            (running, far) = (false, Freight.Stops);
            Roll();
            Physics.SyncTransforms();
            if (to == 0) return;
            game.Taken.Add(Hand);
            if (to == 1) return;
            game.Taken.Add(Hooked);
            Lift(Freight.Crate.z, Lid);
        }
    }
}
