using System.Linq;
using UnityEngine;

namespace PumpDump
{
    /// What goes on aboard the Good Morrow. You've been put at the bottom of the hold and Tom Morrow's at the top, so it's up
    /// through her to him; and when you get there he leaves in the lifeboat, back to the city. So is she going, then. But she's
    /// only idling, and what wakes her is a heart beside hers that's being squeezed.
    public class Passage : Errand
    {
        /// How near the wheel you have to be to try it, and her to be company.
        const float Near = 80, Company = 480;
        /// How many squeezes it takes, one on the beat counting twice, and how long she'll wait for the next before she loses one.
        public const int Wants = 12;
        const float Patience = 4;
        /// Being unpacked: when you can see, when you kick, when it goes, and when you're out.
        const float Lit = 2.6f, Kick1 = 3.5f, Kick2 = 4.4f, Step = 5.3f, Stood = 6.2f;
        /// Tom Morrow going: when it starts down, how it gathers, and when he's as good as gone.
        const float Lets = 3, Sinks = 28, Gone_ = 9;
        /// Bringing her round: when you've got hold, when she's round, when she hits, and when that's over.
        const float Holds = 0.9f, Round = 9, Hits = 15.5f, Over = 18.5f;

        static readonly (float when, string words)[] Delivery = { (0.2f, "BOTTOM OF THE HOLD, THEY SAID. THAT'S THE LOT. FORTY"), (1.7f, "FORTY-ONE"), (3.7f, "DID YOU HEAR THAT?") };
        static readonly (float when, string words)[] Going = { (0, "LESTER! THERE'S ONLY THE ONE SEAT. I DID LOOK"), (4.2f, "I'M GOING BACK TO THE OFFICE. KEEP THE SHIP. IT'S NOT INSURED") };
        static readonly (float when, string words)[] Turning = { (1.6f, "WHY ARE WE TURNING?"), (5.2f, "THAT'S THE CITY. THAT'S WHERE WE KEEP THE CITY"), (9.6f, "TOM MORROW HERE, FROM THE PIER. I CAN SEE MY SHIP. WHY CAN I SEE MY SHIP?"), (13.3f, "LESTER. LESTER, THE BRAKES") };

        /// Where his boat hangs, the middle of her engine, and the foot of the wheel.
        public static readonly Vector3 Boat = new(626, 360, 11240), Heart = new(0, -420, 7500), Helm = new(0, 360, 10690);
        /// The middle of the wheel, and how far from it you hold it.
        static readonly Vector3 Axle = Helm + new Vector3(0, 40, 12);
        const float Rim = 20;
        /// Where you're unpacked, and what's kept to say that she's awake.
        public static readonly Vector3 Crate = new(-215, -360, 2102), Awake = Heart;

        public static readonly Lock[] Needs =
        {
            new()
            {
                piece = Piece.Hand, whose = "THE FIRST MATE", hint = "HE WENT FORWARD, TO THE BOW. HE'D BEEN COUNTING", at = new(0, 0, -900), gate = new(50, 0, 5357), wide = 150, high = 130,
                ambush = new[] { (22, new Vector3(60, 0, 60)), (10, new(-600, 204, 330)), (10, new(200, 204, 400)), (11, new(-250, 0, 640)), (22, new(690, 0, 640)), (10, new(-120, 0, 1000)) },
            },
            new()
            {
                piece = Piece.Eye, whose = "THE HELMSMAN", hint = "THE DOCTOR HAS IT. ENGINE ROOM, UP ON THE GALLERY", at = new(-630, -199, 7960), gate = new(0, 0, 10507), wide = 120, high = 118,
                ambush = new[] { (22, new Vector3(-630, -199, 7200)), (10, new(300, -199, 7910)), (11, new(-200, -420, 8200)), (10, new(180, -420, 7850)), (22, new(-200, 0, 8790)), (10, new(620, 0, 9450)), (12, new(250, 0, 9500)) },
            },
        };

        public static readonly Clue[] Words =
        {
            new() { at = new(-215, -296, 2310), title = "ONE OF THE OTHERS", words = "HALE, M. RETURNED, FAIR CONDITION. HE'S BLINKING. THAT ISN'T ON THE LABEL" },
            new() { at = new(0, 62, -445), title = "THE FIRST MATE'S COUNT", words = "PAPERS SAY FORTY. COUNTED FORTY-ONE. COUNTED AGAIN. GOING FORWARD FOR SOME AIR" },
            new() { at = new(0, -344, 7336), title = "ON HER CRADLE", words = "SHE KEEPS TIME WITH WHOEVER'S NEAREST. STAFF WILL REMAIN CALM. NO RUNNING. NO SWEETHEARTS" },
            new() { at = new(-130, 40, 10700), title = "IN CASE OF SINKING", words = "WOMEN, CHILDREN AND MR. MORROW FIRST. THERE ARE NO WOMEN OR CHILDREN ABOARD" },
            new() { at = new(-88, 410, 10542), title = "THE LOG", words = "HEADING: AWAY. SPEED: AS SLOW AS SHE'LL GO. DON'T LET HER GET EXCITED" },
            new() { at = new(-626, 430, 11240), title = "THE OTHER LIFEBOAT", words = "RESERVED FOR MR. T. MORROW. HE TOOK THIS ONE OUT TO SEE IF IT WORKED. IT DIDN'T" },
        };
        static readonly Clue Idling = new() { title = "SLOW AHEAD", words = "SHE WON'T COME ROUND AT THIS. SHE WANTS WAKING UP. ENGINE ROOM, DOWN THE HATCH" };

        /// Hers, when they hear her: down both hatches, and waiting for you outside the house.
        static readonly (int look, Vector3 at)[] Late =
        {
            (12, new(-230, -420, 6900)), (22, new(130, -420, 8160)), (11, new(-150, -420, 6980)), (10, new(-100, 0, 8880)), (22, new(600, 0, 8950)), (10, new(-560, 0, 8500)), (11, new(-250, 0, 10320)), (10, new(150, 0, 9700)),
        };
        /// The first lot, as far as the hold, look the way you'll be coming: aft.
        const int Forward = 9;
        static readonly (int look, Vector3 at)[] People =
        {
            // Between the hold and the bow.
            (11, new(-330, 0, -330)), (10, new(260, 0, -250)), (22, new(420, 0, -620)), (22, new(820, 0, 1100)), (10, new(300, 0, 1240)), (11, new(-150, 0, 1600)), (22, new(60, 0, 1950)), (10, new(-640, 0, 1230)), (11, new(400, 0, 1700)),
            // In it, and looking down into it.
            (10, new(300, -360, 2730)), (22, new(-380, -360, 3080)), (11, new(300, -360, 3400)), (10, new(-200, 0, 2850)), (22, new(460, 0, 2850)), (10, new(740, 0, 3500)),
            // Under the crane, and the last of the stacks.
            (22, new(-200, 0, 3780)), (10, new(300, 0, 4200)), (11, new(-150, 0, 4500)), (10, new(-300, 102, 4560)), (22, new(-100, 8, 4960)), (11, new(30, 0, 5200)), (10, new(-820, 0, 5000)),
            // The deck cargo, then down among the engine, where the doctor and two colleagues look after it.
            (11, new(0, 0, 5600)), (10, new(620, 0, 5900)), (22, new(0, 0, 6180)), (12, new(-260, -420, 7330)), (12, new(300, -420, 7760)), (12, new(-60, -420, 7900)), (11, new(-630, -199, 7450)), (10, new(630, -199, 7700)), (22, new(430, -420, 7000)), (11, new(-430, -420, 8150)),
            (10, new(-200, 0, 8790)), (22, new(0, 0, 9500)), (10, new(-620, 0, 9450)), (12, new(250, 0, 10250)), (11, new(-300, 0, 10250)),
            // The crew's quarters, right aft.
            (22, new(-200, 0, 10800)), (10, new(200, 0, 11300)), (11, new(250, 180, 10800)), (10, new(-200, 180, 10760)), (10, new(-250, 360, 11250)), (22, new(-300, 360, 10800)), (10, new(300, 360, 10700)),
        };
        /// Which of them those are who come when she wakes.
        public static (int from, int to) Last => (People.Length, People.Length + Late.Length);

        /// The ship: who's on her and what they're told. What she's made of is in Levels.
        public static Level Level() => new()
        {
            name = "THE SHIP", air = "Storm", toll = "CREW KILLED", errand = Begin, storm = true, blurb = "The Good Morrow. You're at the bottom of her and Tom Morrow's at the top. Nobody's signed for you yet.",
            spawn = new(-215, -359, 2178), exit = Helm, way = "Helm", leave = "SHE'S WIDE AWAKE. TURN HER ROUND", done = "SHE'S PARKED",
            stops = new Vector3[]
            {
                new(-430, 1, 1960), new(237, 1, 1790), new(165, 1, 1090), new(8, 1, 100), new(660, 1, 2490), new(425, 1, 3890), new(53, 1, 5290), new(0, 1, 6100), new(-282, -419, 7390), new(-90, -419, 8250),
                new(-112, 1, 9300), new(-67, 1, 10190), new(0, 1, 10700), new(-480, 361, 11480),
            },
            hunters = People.Concat(Late).Select(p => p.at).ToArray(), looks = People.Concat(Late).Select(p => p.look).ToArray(), yaws = new float[Forward],
            guns = new[] { (WeaponKind.Rifle, new Vector3(-100, 8, 330)) },
            secrets = new[] { ("Harpoon", new Vector3(0, 0, -1290)) },
            locks = Needs, hearts = new Vector3[] { new(790, -420, 8350) },
            calls = new[]
            {
                (2400f, "GOOD EVENING, CREW. TOM MORROW HERE. IF ANYBODY SEES A PARCEL WALKING ABOUT, PLEASE DON'T TELL ME"),
                (2900f, "WHOEVER'S IN THE HOLD, PLEASE DON'T COUNT THEM. WE'VE HAD COMPLAINTS"),
                (4200f, "OVERTIME IS NOT PAID FOR DYING. IT'S IN THE HANDBOOK"),
                (6350f, "ENGINE ROOM STAFF ARE REMINDED THAT SHE CAN HEAR YOU"),
                (7900f, "ANYBODY FEELING WELL SHOULD REPORT TO THE DOCTOR AT ONCE"),
                (10450f, "THERE IS ONE LIFEBOAT. PLEASE DON'T ALL RUSH. PLEASE DON'T ANY OF YOU RUSH"),
            },
            mood = new Mood
            {
                fog = new(0.13f, 0.16f, 0.19f), top = new(0.025f, 0.032f, 0.045f), cloud = new(0.17f, 0.2f, 0.25f), sun = new(0.62f, 0.74f, 0.92f), sunPower = 1.7f, sunWay = new(-0.4f, -1, 0.5f),
                sky = new(0.42f, 0.49f, 0.58f), ground = new(0.17f, 0.185f, 0.2f), lamp = new(1, 0.78f, 0.52f), lampPower = 6.5f, hands = new(0.85f, 0.9f, 1), wet = 1,
            },
            build = Levels.BuildShip,
        };

        static Vector3 Hand => Needs[0].at;
        static Vector3 Eye_ => Needs[1].at;
        static bool Has(Vector3 what) => Game.I.Taken.Contains(what);

        Transform boat, lid, wheel, dead, city;
        Material lights;
        Actor tom;
        readonly Transform[] falls = new Transform[2];
        /// Seconds since you were put down, since he saw you, and since you took the wheel; under 0 until then.
        float unpacking = -1, going = -1, leaving = -1;
        int squeezes;
        float sinceLast, squeezed = 99;
        Vector3 from;
        Quaternion looked;
        Rig you;

        public override bool Out => Has(Awake);
        public override string Done => Game.I.Level.done;
        protected override Clue[] Clues => Words;

        static bool Beside => Movement.Flat(Game.I.Player.State.position - Heart).magnitude < Company && Game.I.Player.State.position.y < -100;

        public override (string what, string how) Aim
        {
            get
            {
                if (!Has(Hand)) return ("YOU'RE AT THE BOTTOM. TOM MORROW'S AT THE TOP", "THE WAY AFT WANTS THE FIRST MATE'S HAND. HE'S AT THE BOW");
                if (!Has(Needs[0].gate)) return ("YOU'VE GOT THE MATE'S HAND", "SHOW IT TO THE BULKHEAD, AFT OF THE CRANE");
                if (!Has(Eye_)) return ("TOM'S IN THE HOUSE, RIGHT AFT", "IT WANTS THE HELMSMAN'S EYE. THE DOCTOR HAS THAT, IN THE ENGINE ROOM");
                if (!Has(Boat)) return ("GET UP TO TOM MORROW", "INTO THE HOUSE, AND UP TO THE TOP OF IT");
                if (!Has(Helm)) return ("HE'S OFF BACK TO THE CITY, AND SO ARE YOU", "TURN HER ROUND. THE WHEEL'S ON THE BRIDGE");
                return Beside ? ("WAKE HER UP. SQUEEZE YOUR HEART WHERE SHE CAN HEAR IT", $"{squeezes} OF {Wants}. ON THE BEAT COUNTS TWICE") : ("SHE'S TOO SLEEPY TO TURN", "DOWN TO THE ENGINE ROOM. SHE KEEPS TIME WITH WHOEVER'S NEAREST");
            }
        }

        public override Vector3? Goal => Out || (Has(Boat) && !Has(Helm)) ? Helm : !Has(Hand) ? Hand : !Has(Needs[0].gate) ? Needs[0].gate : !Has(Eye_) ? Eye_ : !Has(Needs[1].gate) ? Needs[1].gate : !Has(Boat) ? new Vector3(0, 360, 11060) : Heart;

        public static Errand Begin(Transform parent)
        {
            var it = new GameObject("Passage").AddComponent<Passage>();
            it.transform.SetParent(parent, false);
            it.ToldAt = Game.I.Clock;
            it.Build();
            return it;
        }

        Transform Put(string prop, Vector3 at, float yaw = 0)
        {
            var it = new GameObject(prop).transform;
            it.SetParent(transform, false);
            it.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0));
            Instantiate(Kit.I.Prop(prop), it);
            return it;
        }

        void Build()
        {
            var game = Game.I;
            wheel = Put("HelmWheel", Axle);
            foreach (var look in wheel.GetComponentsInChildren<Renderer>()) look.material.SetColor("_BaseColor", new Color(0.5f, 0.38f, 0.32f)); // darker than what'll be holding it
            dead = Put("HelmHand", Axle);
            dead.SetParent(wheel, true);
            lid = Put("CrateLid", Crate + Vector3.forward * 43);
            if (Has(Boat)) Put("Davits", Boat);
            else
            {
                boat = Put("Lifeboat", Boat);
                tom = Instantiate(Kit.I.morrow, Boat + new Vector3(62, 46, 0), Quaternion.Euler(0, -90, 0), transform).AddComponent<Actor>();
                var lamp = new GameObject("Lamp").AddComponent<Light>();
                lamp.transform.SetParent(tom.transform, false);
                lamp.transform.localPosition = new(20, 62, 26);
                (lamp.color, lamp.range, lamp.intensity) = (new(1, 0.8f, 0.5f), 420, Fx.Bright(2));
            }
            if (Out) Engine.I.Hurry = 1;
            else for (var i = Last.from; i < Last.to; i++) game.Crowd[i].Sleep();
            if (game.Saved) Opened(1);
            else (unpacking, game.Dark) = (0, 1);
        }

        static void Tell(string words)
        {
            Sfx.Play("Tannoy");
            Hunter.Shout(words, true);
        }

        static void Say((float when, string words)[] script, float then, float now)
        {
            foreach (var (when, words) in script) if (then <= when && now > when) Hunter.Shout(words, true);
        }

        public override void Tick(float dt)
        {
            if (leaving >= 0) return;
            if (unpacking >= 0)
            {
                Unpack(dt);
                return;
            }
            base.Tick(dt);
            var game = Game.I;
            var you = game.Player.State.position;
            if (!Has(Boat) && going < 0 && you.y > 330 && Sees()) going = 0;
            if (going >= 0) Leave(dt);
            if (Out || !Has(Boat)) return;
            if (Vector3.Distance(you, Helm) < Near)
            {
                Hold(Idling, 0.3f);
                if (game.Taken.Add(Helm))
                {
                    ToldAt = game.Clock;
                    Sfx.At("Groan", Axle);
                    game.Save(Helm + new Vector3(0, 1, 60));
                }
            }
            if (Has(Helm)) Wake(dt);
        }

        /// Nothing between you and him, the funnel for one.
        bool Sees() => !World.CastRay(Game.I.Player.Eye.position, Movement.Flat(Boat - Game.I.Player.Eye.position) * 0.98f, out var hit) && Vector3.Distance(Boat, Game.I.Player.Eye.position) < 1300;

        // ---- being unpacked ----

        /// How far over the lid's gone: 0 shut, 1 flat.
        void Opened(float share) => lid.rotation = Quaternion.Euler(90 * share, 0, 0);

        void Unpack(float dt)
        {
            var game = Game.I;
            var then = unpacking;
            unpacking += dt;
            if (GameInput.Pressed(Act.Jump) && unpacking > 0.3f) unpacking = Stood;
            bool Passed(float when) => then < when && unpacking >= when;
            if (then == 0) Sfx.Play("Thud");
            Say(Delivery, then, unpacking);
            if (Passed(Kick1) || Passed(Kick2))
            {
                Sfx.At("Thud", lid.position + Vector3.up * 40);
                game.Player.Shake(0.5f);
                for (var i = 0; i < 5; i++) Fx.I.Dust(lid.position + new Vector3(Random.Range(-36, 36), Random.Range(6, 120), 0), Vector3.forward, true);
            }
            if (Passed(Kick2 + 0.55f)) Sfx.At("Clank", lid.position + Vector3.forward * 60);
            if (unpacking < Stood) return;
            (unpacking, Eyes, ToldAt) = (-1, null, game.Clock);
            game.Dark = 0;
            Opened(1);
        }

        void Unpacking()
        {
            var t = unpacking + Mathf.Clamp(Time.time - Time.fixedTime, 0, Time.fixedDeltaTime);
            var fall = Mathf.Clamp01((t - Kick2) / 0.55f);
            Opened(t < Kick2 ? 0.05f * Mathf.Exp(-5 * Mathf.Max(t - Kick1, 0)) * (t > Kick1 ? 1 : 0) : fall * fall);
            var out_ = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(Step, Stood, t));
            // Rocked back before each, and down and through as it lands.
            float Lunge(float at) => t < at - 0.35f || t > at + 0.5f ? 0 : t < at ? -Mathf.SmoothStep(0, 1, (t - at + 0.35f) / 0.35f) : Mathf.Lerp(-1, 0, 1 - Mathf.Exp(-(t - at) * 9)) + 0.6f * Mathf.Exp(-(t - at) * 7);
            var push = Lunge(Kick1) + Lunge(Kick2);
            var spawn = Game.I.Level.spawn + Vector3.up * Kit.I.movement.eyeHeight;
            var eye = Vector3.Lerp(Crate + new Vector3(0, 52, -14 + 5 * push), spawn, out_) + Vector3.up * (4 * Mathf.Sin(Mathf.PI * out_));
            Eyes = (eye, Quaternion.Euler(Mathf.Lerp(4, 0, out_) - 5 * push, 2 * Mathf.Sin(t * 1.3f) * (1 - out_), 3 * Mathf.Sin(t * 0.9f) * (1 - out_)));
            Game.I.Dark = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(Lit, Lit + 0.8f, t));
        }

        // ---- him ----

        void Leave(float dt)
        {
            var game = Game.I;
            var then = going;
            going += dt;
            Say(Going, then - (then == 0 ? 1 : 0), going);
            if (then < Lets && going >= Lets)
            {
                // Off its arms, and on two ropes.
                Destroy(boat.gameObject);
                Put("Davits", Boat);
                boat = Put("Launch", Boat);
                for (var i = 0; i < 2; i++)
                {
                    falls[i] = GameObject.CreatePrimitive(PrimitiveType.Cube).transform;
                    Destroy(falls[i].GetComponent<Collider>());
                    falls[i].SetParent(transform, false);
                    falls[i].GetComponent<Renderer>().sharedMaterial = Kit.I.Picture("Concrete");
                }
                Sfx.At("Groan", Boat);
            }
            if (tom)
            {
                var to = Movement.Flat(game.Player.State.position - tom.transform.position);
                if (to.sqrMagnitude > 1) tom.transform.rotation = Quaternion.RotateTowards(tom.transform.rotation, Quaternion.LookRotation(to), 120 * dt);
            }
            var down = Mathf.Max(0, going - Lets);
            const float drop = 800;
            var low = Mathf.Min(Sinks * down * down / 2, drop);
            var splash = Mathf.Sqrt(2 * drop / Sinks);
            if (boat && going >= Lets)
            {
                // Down her side, and then off astern on his own engine, the way they've come.
                var away = Mathf.Max(0, down - splash);
                var turn = Quaternion.Euler(2 * Mathf.Sin(going * 1.9f), 30 * Mathf.Clamp01(away / 2), 3 * Mathf.Sin(going * 1.3f));
                boat.SetPositionAndRotation(Boat + new Vector3(60 * away, -low + (away > 0 ? 14 * Mathf.Sin(going * 1.4f) : 0), 45 * away * away), turn);
                tom.transform.position = boat.TransformPoint(62, 46, 0);
                for (var i = 0; i < 2; i++)
                {
                    if (!falls[i]) continue;
                    Vector3 top = Boat + new Vector3(62, 142, i == 0 ? -88 : 88), end = boat.TransformPoint(62, 96, i == 0 ? -88 : 88);
                    falls[i].SetPositionAndRotation((top + end) / 2, Quaternion.FromToRotation(Vector3.up, top - end));
                    falls[i].localScale = new(1.6f, (top - end).magnitude, 1.6f);
                    if (away > 0) Destroy(falls[i].gameObject);
                }
                if (down - dt < splash && down >= splash) Sfx.At("Wave", boat.position);
                if (away > 14)
                {
                    Destroy(boat.gameObject);
                    Destroy(tom.gameObject);
                    (boat, tom, going) = (null, null, -1);
                    return;
                }
            }
            if (then >= Gone_ || going < Gone_) return;
            game.Taken.Add(Boat);
            ToldAt = game.Clock;
            game.Save(new Vector3(-480, 361, 11480));
        }

        // ---- her ----

        void Wake(float dt)
        {
            var game = Game.I;
            var heart = game.Heart;
            sinceLast += dt;
            var fresh = heart.sinceSqueeze < squeezed;
            squeezed = heart.sinceSqueeze;
            if (sinceLast > Patience && squeezes > 0) (squeezes, sinceLast) = (squeezes - 1, 0);
            Engine.I.Hurry = Mathf.MoveTowards(Engine.I.Hurry, squeezes / (float)Wants, dt * 0.5f);
            if (!fresh || !Beside) return;
            if (squeezes == 0)
            {
                for (var i = Last.from; i < Last.to; i++) if (game.Crowd[i].Dormant) game.Crowd[i].Rouse(true);
                Tell("SOMEBODY'S HEART IS RACING IN THE ENGINE ROOM. WHOSE HEART IS THAT?");
            }
            squeezes += heart.sincePerfect == 0 ? 2 : 1;
            (sinceLast, ToldAt) = (0, game.Clock);
            Engine.I.Answer();
            if (squeezes < Wants) return;
            game.Taken.Add(Awake);
            Engine.I.Hurry = 1;
            game.Player.Shake(1);
            Storm.I.Lurch();
            game.Save(game.Player.State.position);
            Tell("FULL AHEAD. WHO SAID FULL AHEAD? NOBODY SAID FULL AHEAD");
        }

        // ---- bringing her round ----

        public override bool Left()
        {
            var game = Game.I;
            if (leaving < 0)
            {
                leaving = 0;
                (from, looked) = (game.Player.Eye.position, game.Player.Eye.rotation);
                you = new Rig(Instantiate(Kit.I.Prop("Dangling"), transform).transform);
                Town();
                FindAnyObjectByType<Exit>().gameObject.SetActive(false);
                Steer();
            }
            var then = leaving;
            leaving += Time.fixedDeltaTime;
            bool Passed(float when) => then < when && leaving >= when;
            if (GameInput.Pressed(Act.Jump) && leaving > 1 && leaving < Hits - 0.6f) (leaving, then) = (Hits - 0.6f, Hits - 0.6f);
            Say(Turning, then, leaving);
            if (Passed(Holds - 0.35f))
            {
                // Its last owner's.
                Fx.I.Throw(dead.GetChild(0), dead.position, new Vector3(160, 190, 60), 6);
                Destroy(dead.gameObject);
                Sfx.Play("Squelch");
            }
            if (Passed(Holds) || Passed(3.4f) || Passed(6.2f)) Sfx.Play("Groan");
            if (Passed(2.2f) || Passed(Round + 1)) Storm.I.Flash();
            if (Passed(Hits))
            {
                foreach (var name in new[] { "Boom", "Clobber", "Clank", "Groan" }) Sfx.Play(name);
                game.Player.Shake(1.6f);
            }
            if (Passed(Hits + 0.7f)) Sfx.Play("Thud");
            if (Passed(Hits + 1.6f)) Sfx.Play("Clank", 0.6f);
            return leaving >= Over;
        }

        void Update()
        {
            if (!Game.I.Playing) return;
            if (unpacking >= 0) Unpacking();
            if (leaving >= 0) Steer();
        }

        void OnDisable()
        {
            if (Storm.I) Storm.I.Heel = 0;
        }

        /// How far round you've turned the wheel, in degrees: stiff to begin with, and eased off as she comes straight.
        public static float Spun(float t)
        {
            const float quick = 88, gather = 1.6f, ends = Round - 1.6f;
            t -= Holds;
            if (t <= 0) return 0;
            var last = ends - Holds;
            float Eased(float s) => s < gather ? s * s / (2 * gather) : s - gather / 2;
            var on = t < last ? Eased(t) : Eased(last) + gather * (1 - Mathf.Exp(-(t - last) / gather));
            // Heave, and heave.
            return quick * (on + 0.05f * Mathf.Sin(t * 2 * Mathf.PI / Heave * 2) * Mathf.Clamp01(t / gather) * Mathf.Clamp01((last - t) / 1.5f));
        }

        /// How long it takes each hand to come round again, and how much of that it's holding on for.
        const float Heave = 1.3f, Grip = 0.6f;

        /// Where a hand is round the wheel, in degrees from the top; and how far it's let go.
        public static (float round, float off) Hold(int i, float t)
        {
            float start = i == 0 ? -58 : -8, half = i * 0.5f;
            var since = Mathf.Max(0, t - Holds) / Heave + half;
            if (t < Holds) return (start, 1 - Mathf.SmoothStep(0, 1, t / Holds));
            float Took(float turn) => Holds + Mathf.Max(0, turn - half) * Heave;
            var k = Mathf.Floor(since);
            float took = Took(k), lets = Took(k + Grip), held = start + Spun(Mathf.Min(t, lets)) - Spun(took);
            var back = Mathf.Clamp01((since - k - Grip) / (1 - Grip));
            var (round, off) = (Mathf.Lerp(held, start, Mathf.SmoothStep(0, 1, back)), Mathf.Sin(Mathf.PI * back));
            // Straight now: both on, and staying there.
            var settled = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(Round - 1.4f, Round - 0.5f, t));
            return (Mathf.Lerp(round, (i == 0 ? -34 : 34) + 3 * Mathf.Sin(t * 1.7f) * settled, settled), off * (1 - settled));
        }

        /// Everything in the last of it, for how long you've had the wheel.
        void Steer()
        {
            var t = leaving + Mathf.Clamp(Time.time - Time.fixedTime, 0, Time.fixedDeltaTime);
            static float Ease(float from, float to, float t) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, to, t));
            var into = Ease(0, Holds, t);
            var settled = Ease(Round - 1.4f, Round - 0.5f, t);
            wheel.rotation = Quaternion.Euler(0, 0, Spun(t) + 3 * Mathf.Sin(t * 1.7f) * settled);

            // She leans away from it, and the town comes round from astern.
            var hard = Ease(1.2f, 4, t) * (1 - Ease(Round - 2, Round + 1.5f, t));
            Storm.I.Heel = 11 * hard;
            var off = 168 * (1 - Ease(1, Round + 0.6f, t));
            var far = Mathf.Lerp(17500, 12150, Mathf.InverseLerp(Round - 2, Hits, t));
            var way = Quaternion.Euler(0, off, 0);
            city.localScale = Vector3.one * Mathf.Lerp(1.1f, 2.3f, Mathf.InverseLerp(Round - 3, Hits, t));
            city.SetPositionAndRotation(new Vector3(0, -420, Helm.z) + way * Vector3.back * far, way);
            lights.SetColor("_BaseColor", Color.white * Mathf.Lerp(0.4f, 1, Ease(4, Hits - 2, t)));
            RenderSettings.fogEndDistance = Mathf.Lerp(Game.I.Level.mood.far, 15000, Ease(Round - 3, Hits - 2, t));

            // Thrown at the window, when it comes to that.
            var hit = Mathf.Max(0, t - Hits);
            var thrown = Mathf.Min(hit * 420, 120);
            var heave = Mathf.Sin((t - Holds) * 2 * Mathf.PI / Heave) * Ease(Holds, Holds + 1, t) * (1 - settled);
            var facing = Quaternion.Euler(0, 180, 0);
            var turn = facing * Quaternion.Euler(8 + 40 * Mathf.Clamp01(hit * 3), 7 * heave, -4 * heave);
            var stood = Axle + facing * new Vector3(2.4f * heave, 15.5f - 0.9f * Mathf.Abs(heave), -19.5f) + facing * new Vector3(0, -thrown * 0.1f, thrown);
            for (var i = 0; i < 2; i++) wrists[i] = Wrist(i, t, facing);
            Getaway.Pose(you, stood, turn, new(4 + 6 * heave, 4 - 6 * heave, 0), 0.6f, t);
            for (var i = 0; i < 2; i++)
            {
                var (at, hand, open) = wrists[i];
                Getaway.Arm(you, i, at + facing * new Vector3(0, 0, thrown * 0.15f), turn * new Vector3(i == 0 ? -0.6f : 0.6f, -1, -0.1f), hand, _ => Mathf.Max(open, Mathf.Clamp01(hit * 5)));
            }
            // At the wheel, out to where it's coming from, and then along with it.
            var see = Mathf.Lerp(0, Mathf.Clamp(off, 0, 62), Ease(1.8f, 3.4f, t));
            var down = Mathf.Lerp(26, 9, Ease(1.5f, 3.2f, t));
            var eye = stood + turn * new Vector3(0, 6.5f, 0.2f) + facing * new Vector3(0, 2.8f, 3);
            var look = facing * Quaternion.Euler(down + 30 * Mathf.Clamp01(hit * 2.5f), see, -Storm.I.Lean * 0.8f * Settings.Shake.Value - 1.5f * heave + 40 * Mathf.Clamp01(hit * 1.5f));
            Eyes = (Vector3.Lerp(from, eye, into), Quaternion.Slerp(looked, look, into));
            Game.I.Dark = Ease(Hits + 0.12f, Hits + 0.45f, t);
        }

        readonly (Vector3 at, Quaternion turn, float open)[] wrists = new (Vector3, Quaternion, float)[2];

        /// Round the rim with your fingers over it, and your wrist on your own side of it.
        static (Vector3 at, Quaternion turn, float open) Wrist(int i, float t, Quaternion facing)
        {
            var (round, off) = Hold(i, t);
            var a = round * Mathf.Deg2Rad;
            var out_ = facing * new Vector3(Mathf.Sin(a), Mathf.Cos(a), 0);
            var hand = Quaternion.LookRotation(facing * Vector3.forward, out_) * Quaternion.Euler(12, 0, 0);
            var rim = Axle + out_ * Rim + facing * new Vector3(0, 3, -4) * off;
            return (rim - hand * new Vector3(i == 0 ? -0.7f : 0.7f, 4.8f, 2.7f), hand, 0.7f * off);
        }

        /// The city from the sea: everything lit, his tower in the middle of it, and the pier. Faces you, from its front edge.
        void Town()
        {
            city = new GameObject("City").transform;
            city.SetParent(transform, false);
            var random = new System.Random(5);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            // One picture of windows, and everybody gets a different piece of it.
            const int N = 64;
            var panes = new Texture2D(N, N, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
            for (var y = 0; y < N; y++)
                for (var x = 0; x < N; x++)
                    panes.SetPixel(x, y, x % 2 == 1 || y % 2 == 1 ? new Color(0.035f, 0.045f, 0.06f) : random.NextDouble() < 0.34 ? Color.Lerp(new(1, 0.72f, 0.36f), new(0.8f, 0.85f, 0.8f), Some(0, 0.7f)) : new Color(0.06f, 0.075f, 0.095f));
            panes.Apply();
            lights = new Material(Kit.I.black);
            lights.SetTexture("_BaseMap", panes);
            void Block(float x, float z, float wide, float high, float deep, Color? plain = null)
            {
                var it = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(it.GetComponent<Collider>());
                it.transform.SetParent(city, false);
                it.transform.localPosition = new(x, high / 2, -z - deep / 2);
                it.transform.localScale = new(wide, high, deep);
                var look = it.GetComponent<Renderer>();
                look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (plain is { } colour)
                {
                    look.sharedMaterial = new Material(Kit.I.black);
                    look.sharedMaterial.SetColor("_BaseColor", colour);
                    return;
                }
                look.sharedMaterial = lights;
                // Two across and two up to a window.
                var mesh = it.GetComponent<MeshFilter>().mesh;
                Vector2 size = new(Mathf.Round(wide / 110) * 2 / N, Mathf.Round(high / 130) * 2 / N), corner = new(2 * random.Next(N / 2) / (float)N, 2 * random.Next(N / 2) / (float)N);
                mesh.uv = mesh.uv.Select(uv => corner + Vector2.Scale(uv, size)).ToArray();
            }
            Color dark = new(0.03f, 0.036f, 0.046f), lamp = new(1, 0.76f, 0.4f);
            for (var row = 0; row < 3; row++)
                for (var x = -9000f; x < 9000;)
                {
                    float wide = Some(380, 820), middle = 1 - Mathf.Abs(x) / 11000;
                    if (row < 2 || Mathf.Abs(x + wide / 2) > 900) Block(x + wide / 2, 900 + 900 * row, wide, (420 + Some(300, 900) * (1 + row)) * middle + 420, 600);
                    x += wide + Some(20, 160);
                }
            // His: all of it dark but the top floor.
            Block(0, 2800, 1100, 4200, 900, dark);
            foreach (var (y, high) in new[] { (3900f, 220f) })
                for (var i = 0; i < 6; i++)
                {
                    Block(-440 + 176 * i, 2770, 130, high, 10, lamp);
                    city.GetChild(city.childCount - 1).localPosition += Vector3.up * y;
                }
            var sign = Paint.Sign("MORROW", "Head", new Color(1, 0.16f, 0.1f));
            sign.transform.SetParent(city, false);
            sign.transform.localPosition = new(0, 3450, -2740);
            sign.transform.localRotation = Quaternion.Euler(0, 180, 0);
            sign.transform.localScale = Vector3.one * 420;
            // Seen through anything, like the rest of it.
            void Shines(GameObject one)
            {
                var look = one.GetComponent<Renderer>();
                look.material.SetFloat("_Fade", 2);
            }
            Shines(sign);
            // What she's going to hit.
            Block(0, 0, 7000, 400, 800, dark);
            Block(0, 200, 1700, 1000, 600, new(0.07f, 0.06f, 0.055f));
            for (var x = -3400; x <= 3400; x += 400)
            {
                Block(x, -12, 46, 46, 10, lamp);
                city.GetChild(city.childCount - 1).localPosition += Vector3.up * 560;
            }
            var wall = Paint.Sign("MORROW FREIGHT", "Head", new Color(0.9f, 0.8f, 0.6f));
            wall.transform.SetParent(city, false);
            wall.transform.SetLocalPositionAndRotation(new(0, 1130, -190), Quaternion.Euler(0, 180, 0));
            wall.transform.localScale = Vector3.one * 130;
            Shines(wall);
        }

        public override void Skip(int to)
        {
            var game = Game.I;
            if (unpacking >= 0) (unpacking, Eyes, game.Dark) = (-1, null, 0);
            Opened(1);
            foreach (var need in Needs) (_, _) = (game.Taken.Add(need.at), game.Taken.Add(need.gate));
            if (to == 0) return; // as far as the house
            if (!Has(Boat))
            {
                Destroy(boat.gameObject);
                Destroy(tom.gameObject);
                Put("Davits", Boat);
            }
            game.Taken.Add(Boat);
            game.Taken.Add(Helm);
            if (to == 1) return; // as far as waking her
            game.Taken.Add(Awake);
            Engine.I.Hurry = 1;
        }
    }
}
