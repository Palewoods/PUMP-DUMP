using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;
using When = PumpDump.Infirmary.When;

namespace PumpDump
{
    /// Why you're in the hospital: somebody found you under what was left of next door, and was kind about it, and then it was
    /// your heart they wanted. They were going to send it to Tom Morrow. So you find where things are sent from, and when he
    /// shuts the doors on you, you open them with the biggest magnet in the country and go as the parcel.
    public partial class Hospital : Errand
    {
        /// How near you get to somebody in bed before he's out of it, and to the scanner's desk before it's on.
        const float Waking = 330, Desk = 120;
        /// How long it takes to get going properly, and how often somebody comes to see about it.
        public const float Winds = 26;
        const float Every = 2.6f;
        /// How long the ride out of here lasts, as far as you'll see of it.
        const float Rides = 9;

        static readonly (float when, string words)[] Shutting =
        {
            (1, "LESTER? THEY SAID IT WAS A DONATION"), (4.5f, "SHUT THE DOORS. ALL OF THEM. AND THE ROOF"), (8.5f, "AND SOMEBODY TURN THE SUN OFF"),
        };
        static readonly (float when, string words)[] Pulling =
        {
            (1.2f, "WHO'S PUT THE SCANNER ON?"), (5.5f, "WOULD ANYBODY WITH A METAL HIP PLEASE HOLD ON TO SOMETHING"), (12, "TURN IT OFF. IT'S GOT THE CUTLERY"), (18.5f, "TURN IT OFF. IT'S GOT THE DOORS"),
        };
        static readonly (float when, string words)[] Riding = { (1, "GOT THE HEART?"), (2.8f, "IT'S IN THE BACK"), (4.8f, "STILL BEATING?"), (6.4f, "YOU CAN HEAR IT FROM HERE") };

        static readonly Vector3 Console = V(900, Infirmary.Up, -640);
        /// Kept to say you've been round the table; you've got your things back; you've read the label; and the doors are off.
        public static readonly Vector3 Woke = Infirmary.Table, Things = V(-170, Infirmary.Up, 230), Label = V(650, Infirmary.Down + 54, -2200), Torn = V(0, 0, -Infirmary.Long);

        public static readonly Lock[] Needs =
        {
            new()
            {
                piece = Piece.Eye, whose = "THE CONSULTANT", hint = "DR. SEYMOUR'S GONE UP TO THE LONG WARD FOR A LIE DOWN", at = V(-1700, Infirmary.Up, -900), gate = Infirmary.Gate, wide = 150, high = 140, kept = true,
                ambush = new[] { (24, V(-780, Infirmary.Up, -720)), (25, V(-1240, Infirmary.Up, -1010)), (24, V(-1010, Infirmary.Up, -690)), (25, V(-1500, Infirmary.Up, -700)), (26, V(-800, Infirmary.Up, -1000)) },
            },
        };

        /// What's pinned up, and which way it faces; or nothing, if it's part of something.
        static readonly (Clue clue, float? yaw)[] Notes =
        {
            (new() { at = V(-700, Infirmary.Up + 70, 467), title = "THEATRE LIST", words = "9:00, L. DAY, ONE HEART, OUT. 9:20, L. DAY, EVERYTHING ELSE, OUT. 9:30, COFFEE" }, 180),
            (new() { at = V(-206, Infirmary.Up + 46, 300), title = "RECEIVED WITH THANKS", words = "ONE SHOTGUN. ONE REVOLVER. ONE RIFLE, FOREIGN. ONE ROCKET LAUNCHER. ONE HAT. PATIENT SAYS THEY'RE FOR HIS NERVES" }, 90),
            (new() { at = V(-140, 74, -3), title = "GOING HOME", words = "HEARTS LEAVE FROM THE BASEMENT AT NOON. PATIENTS LEAVE FROM THE BASEMENT ALL DAY", tells = "THE BASEMENT" }, 0),
            (new() { at = V(700 - 3, 74, -560), title = "DISPATCH", words = "STAFF: THE GATE DOWNSTAIRS ONLY OPENS FOR THE CONSULTANT'S EYE. DR. SEYMOUR, PLEASE STOP LENDING IT OUT", tells = "THE EYE" }, -90),
            (new() { at = V(-1997, Infirmary.Up + 74, -640), title = "WARD NOTES, DR. W. SEYMOUR", words = "BED NINE IS NOT TO BE DISTURBED, LOOKED AT, OR SAID GOOD MORNING TO. IT'S VERY ILL" }, 90),
            (new() { at = V(-2280, Infirmary.Up + 50, -700), title = "LINEN", words = "ANYBODY ELSE WHO GOES DOWN THE CHUTE FOR A DARE WILL BE WASHED AT NINETY" }, null),
            (new() { at = V(740, Infirmary.Up + 74, -640), title = "THE MAGNET", words = "PLEASE REMOVE WATCHES, TEETH AND SHUTTERS. LAST TIME IT HAD THE FRONT DOORS OFF, AND THEY WERE DOWNSTAIRS", tells = "THE MAGNET" }, 90),
            (new() { at = V(-1380, 50, -700), title = "ADMISSIONS", words = "WALK-INS: TAKE A TICKET. CARRIED-INS: NO NEED. AVERAGE WAIT: SINCE MARCH" }, null),
            (new() { at = V(-220, Infirmary.Down + 74, -1052), title = "COLD ROOM", words = "THE PRINTING ON DRAWER NINE SAYS L. DAY. IT'S BEEN BOOKED SINCE TUESDAY. HE'S LATE" }, 0),
            (new() { at = V(-44, 52, -2366), title = "DRIVER'S SHEET", words = "ONE RUN TODAY. ONE HEART, TO MR. MORROW, WHEREVER HE'S GOT TO. I KNOW THE WAY. DON'T TELL ANYBODY" }, null),
            (new() { at = Label, title = "TO: T. MORROW. BY HAND", words = "ONE HEART, L. DAY'S, STILL GOING. THE AMBULANCE KNOWS THE WAY. IF HE'S OUT, LEAVE IT WITH A NEIGHBOUR", tells = "WHERE IT GOES" }, null),
        };

        /// The steel blinds: the front doors and the glass over them, the ward, the way to the chute, and the cold room's way out.
        public static readonly (Vector3 foot, float yaw, float wide, float high, string says)[] Blinds =
        {
            (V(0, 0, -Infirmary.Long - 8), 180, 424, 232, "SEALED"), (V(0, Infirmary.Up + 40, -Infirmary.Long - 20), 180, 1130, 330, "AND THIS"), (V(-708, Infirmary.Up, -850), -90, 142, 130, "WARD CLOSED"),
            (V(-2024, Infirmary.Up, -850), 90, 122, 118, "LINEN. STAFF ONLY"), (V(472, Infirmary.Down, -1250), 90, 122, 118, "STAFF, OR DEAD"),
        };
        /// Which of them are down.
        static bool Shut(int blind) => blind switch { 0 => Has(Label) && !Has(Torn), 1 => Has(Label), 2 => Has(Eye) && !Through, _ => !Has(Eye) };

        static bool Has(Vector3 what) => Game.I.Taken.Contains(what);
        static Vector3 Eye => Needs[0].at;
        static bool Through => Has(Infirmary.Gate);

        Transform root;
        Blind[] blinds;
        Blind Front => blinds[0];
        readonly List<Transform> slats = new();
        readonly List<Light> red = new();
        Mood day, dark, cellar;
        AudioSource whirr;
        Hunter consultant;
        /// Since he shut the doors, since the scanner went on, since the doors came off and since you got in the back: under 0 until then.
        float closing = -1, pulling = -1, torn = -1, riding = -1;
        /// How far the roof's closed, and how much of the light here is the cellar's and how much the alarm's.
        float roof, deep, alarm;
        /// And how far you are into the chapel, where there isn't any.
        float still;
        Penitent angel;
        int sent;
        bool eyeOut;
        Vector3 satFrom;
        Quaternion satLooking;

        /// Something on its way to the magnet: where from, past where, where to, and how it's turning.
        class Flung
        {
            public Transform what;
            public Vector3 from, past, to, spin, size;
            public float t, takes;
        }
        readonly List<Flung> flung = new();

        public override bool Out => Has(Torn);
        public override string Done => Game.I.Level.done;
        protected override Clue[] Clues { get; } = System.Array.ConvertAll(Notes, n => n.clue);
        public static IEnumerable<Clue> Reads { get { foreach (var (clue, _) in Notes) yield return clue; } }

        public override (string what, string how) Aim
        {
            get
            {
                if (!Has(Things)) return ("THEY WANTED YOUR HEART. YOU WANT YOUR GUNS", "PATIENTS' PROPERTY. THROUGH RECOVERY AND ON THE LEFT");
                const string where = "THEY WERE SENDING IT TO TOM MORROW. FIND OUT WHERE HE IS";
                if (Has(Label)) return pulling >= 0 ? ("IT'S WINDING UP", "DON'T LET ANYBODY NEAR THE PLUG") : ("THE AMBULANCE KNOWS THE WAY. HE'S SHUT THE DOORS", "THEY'RE STEEL. THERE'S A VERY BIG MAGNET UPSTAIRS, IN IMAGING");
                if (Through) return (where, "THERE'LL BE A LABEL. THERE'S ALWAYS A LABEL");
                if (Has(Eye)) return ("YOU'VE GOT THE CONSULTANT'S EYE. DISPATCH IS IN THE BASEMENT", "THEY'VE LOCKED THE WARD. THE SHEETS GET DOWN THERE SOMEHOW");
                return (where, "HEARTS GO FROM THE BASEMENT. ITS GATE WANTS DR. SEYMOUR'S EYE, AND HE'S ON THE LONG WARD");
            }
        }

        public override Vector3? Goal
        {
            get
            {
                var low = Game.I.Player.State.position.y < -60;
                if (!Has(Things)) return Things;
                if (Has(Label)) return Has(Torn) ? Game.I.Level.exit : Console;
                if (Through) return Label;
                if (Has(Eye)) return low ? Infirmary.Gate : Infirmary.Chute;
                return eyeOut ? Eye : Infirmary.Nine;
            }
        }

        /// What's at the top of the screen: who you're fighting, or how long you've got to.
        public override (string name, float share)? Bar => consultant && consultant.Alive && !consultant.Dormant ? ("DR. WILL SEYMOUR, CONSULTANT", consultant.Share) : pulling >= 0 && !Has(Torn) ? ("THE MAGNET", Mathf.Clamp01(pulling / Winds)) : null;

        public static Errand Begin(Transform level)
        {
            var it = new GameObject("Hospital").AddComponent<Hospital>();
            it.transform.SetParent(level, false);
            it.root = level;
            it.Set();
            return it;
        }

        static Mood Shaded(Mood like, Color fog, Color sky, Color ground, float sun, float near, float far) => new()
        {
            fog = fog, top = like.top, cloud = like.cloud, sun = like.sun, sunPower = sun, sunWay = like.sunWay, sky = sky, ground = ground, lamp = like.lamp, lampPower = like.lampPower, lampRange = like.lampRange, near = near, far = far, hands = like.hands, wet = like.wet,
        };

        void Set()
        {
            var game = Game.I;
            day = game.Level.mood;
            dark = Shaded(day, new(0.13f, 0.09f, 0.08f), new(0.15f, 0.13f, 0.14f), new(0.11f, 0.07f, 0.06f), day.sunPower, 600, 4200);
            cellar = Shaded(day, new(0.1f, 0.16f, 0.15f), new(0.24f, 0.3f, 0.29f), new(0.17f, 0.18f, 0.15f), day.sunPower, 300, 2600);
            blinds = new Blind[Blinds.Length];
            for (var i = 0; i < blinds.Length; i++)
            {
                var (foot, yaw, wide, high, says) = Blinds[i];
                blinds[i] = Blind.Hang(transform, foot, yaw, wide, high, Shut(i), says);
            }
            if (Has(Torn)) Front.leaf.gameObject.SetActive(false);
            roof = Has(Label) ? 1 : 0;
            for (var i = 0; i < 10; i++)
            {
                var slat = GameObject.CreatePrimitive(PrimitiveType.Cube).transform;
                Destroy(slat.GetComponent<Collider>());
                slat.SetParent(transform, false);
                slat.GetComponent<Renderer>().material = new Material(Kit.I.Picture("Corrugated")) { mainTextureScale = new(11, 1.5f) };
                slats.Add(slat);
            }
            foreach (var at in new[] { V(-580, 270, -500), V(580, 270, -500), V(-580, 270, -1300), V(580, 270, -1300), V(0, Infirmary.High - 60, -900), V(0, Infirmary.Up + 170, -60) })
            {
                var lamp = new GameObject("Alarm").AddComponent<Light>();
                lamp.transform.SetParent(transform, false);
                lamp.transform.position = at;
                (lamp.type, lamp.color, lamp.range) = (LightType.Point, new(1, 0.12f, 0.06f), 900);
                red.Add(lamp);
            }
            foreach (var (clue, yaw) in Notes)
                if (yaw is { } turn) Instantiate(Kit.I.Prop("Bill"), clue.at, Quaternion.Euler(0, turn, 0) * Kit.I.Prop("Bill").transform.rotation, transform);
            angel = Penitent.Begin(this);
            whirr = gameObject.AddComponent<AudioSource>();
            (whirr.clip, whirr.loop, whirr.volume) = (System.Array.Find(Kit.I.sounds, s => s.name == "Blades"), true, 0);
            for (var i = 0; i < Infirmary.Staff.Count; i++)
            {
                var when = Infirmary.Staff[i].when;
                if (when == When.Consultant) consultant = game.Crowd[i];
                if (!Due(when)) game.Crowd[i].Sleep();
            }
            if (!Has(Things)) game.Weapons.Confiscate();
            ToldAt = game.Clock;
            if (!game.Saved && game.Opened != game.LevelIndex)
            {
                game.Opened = game.LevelIndex;
                admission = Admission.Begin(this);
            }
            else
            {
                Woken();
                Light(9);
            }
        }

        static bool Due(When when) => when switch { When.Always => true, When.Awake => Has(Woke), When.Sealed => Has(Label), When.Leaving => Has(Torn), _ => false };

        void Rouse(When when, bool angry)
        {
            for (var i = 0; i < Infirmary.Staff.Count; i++) if (Infirmary.Staff[i].when == when) Game.I.Crowd[i].Rouse(angry);
        }

        // ---- the beginning ----

        Admission admission;

        /// Where your eyes are, while it lasts.
        public void Look(Vector3 at, Quaternion turn) => Eyes = (at, turn);
        public void LetGo() => Eyes = null;
        public override void Draw()
        {
            if (admission) admission.Draw();
            else angel.Draw();
        }
        public override float Hush => admission ? 0.75f : still;

        /// Off the table, and they're all looking at you.
        public void Woken()
        {
            admission = null;
            Eyes = null;
            var game = Game.I;
            if (Has(Woke)) return;
            game.Taken.Add(Woke);
            (game.Heart.held, game.Heart.blood) = (false, 1);
            Hunter.said = null;
            game.Weapons.drawnFor = 0;
            game.Dark = 0;
            Game.Dress(day);
            Light(9);
            Rouse(When.Awake, true);
            ToldAt = game.Clock;
        }

        // ---- the rest ----

        static void Say((float when, string words)[] script, float then, float now)
        {
            foreach (var (when, words) in script)
            {
                if (then > when || now <= when) continue;
                Sfx.Play("Tannoy");
                Hunter.Shout(words, true);
            }
        }

        public override void Tick(float dt)
        {
            if (admission)
            {
                admission.Tick(dt);
                return;
            }
            base.Tick(dt);
            var game = Game.I;
            var at = game.Player.State.position;
            if (!Has(Things) && Vector3.Distance(at, Things) < 150)
            {
                game.Taken.Add(Things);
                game.Weapons.Return();
                Hunter.Shout("SIGN HERE, HERE, AND HERE, PLEASE", true);
                ToldAt = game.Clock;
                game.Save(Things + Vector3.up);
            }
            Consult(at);
            for (var i = Has(Torn) ? 1 : 0; i < blinds.Length; i++)
            {
                blinds[i].shut = Shut(i);
                blinds[i].Tick(dt);
            }
            if (!Has(Label) && Through && Vector3.Distance(game.Player.EyePosition, Label) < 110) Seal();
            if (closing >= 0)
            {
                var then = closing;
                closing += dt;
                Say(Shutting, then, closing);
                if (then < 12 && closing >= 12)
                {
                    ToldAt = game.Clock;
                    Sfx.Play("Chime");
                }
            }
            roof = Mathf.MoveTowards(roof, Has(Label) ? 1 : 0, dt / 3);
            Draw(dt, at);
            Ride(dt);
        }

        /// The man in bed nine.
        void Consult(Vector3 at)
        {
            if (Has(Eye) || !consultant) return;
            if (consultant.Dormant && consultant.Alive && Mathf.Abs(at.y - Infirmary.Up) < 90 && Movement.Flat(at - Infirmary.Nine).magnitude < Waking)
            {
                consultant.Rouse(true);
                Sfx.At("Whoosh", Infirmary.Nine + Vector3.up * 40);
                Hunter.Shout("LESTER! YOU REALLY SHOULDN'T BE UP", true);
                for (var i = 0; i < 6; i++) Fx.I.Smoke(Infirmary.Nine + Vector3.up * 40 + Random.insideUnitSphere * 30, 20);
            }
            if (bed) bed.SetActive(consultant.Dormant && consultant.Alive);
            if (consultant.Alive || eyeOut) return;
            eyeOut = true;
            // Where he dropped it, if that's somewhere you can get to.
            var there = consultant.Feet;
            Found.Key(Needs[0], !consultant.Gone && Mathf.Abs(there.y - Infirmary.Up) < 20 ? there : Eye);
            Hunter.Shout("I'D LIKE A SECOND OPINION", true);
        }

        GameObject bed;

        void Start()
        {
            bed = Instantiate(Kit.I.Prop("TakenBed"), Infirmary.Nine, Quaternion.Euler(0, 180, 0) * Kit.I.Prop("TakenBed").transform.rotation, transform);
            var made = Instantiate(Kit.I.Prop("WardBed"), Infirmary.Nine - Vector3.up * 0.4f, bed.transform.rotation, transform);
            made.transform.localScale *= 0.985f; // inside the other until he's got out of it
        }

        void Seal()
        {
            var game = Game.I;
            game.Taken.Add(Label);
            closing = 0;
            Sfx.Play("Rip", 0.5f);
            Rouse(When.Sealed, false);
            game.Save(V(650, Infirmary.Down + 1, -2110));
        }

        void Fling(Transform what, Vector3 from, Vector3 past, Vector3 to, float takes, float size) =>
            flung.Add(new() { what = what, from = from, past = past, to = to, takes = takes, spin = Random.onUnitSphere * 520, size = what.localScale * size });

        /// The scanner: on once you're at its desk, if there's a reason for it to be. It takes its time, and then everything.
        void Draw(float dt, Vector3 at)
        {
            var game = Game.I;
            if (pulling < 0 && Has(Label) && !Has(Torn) && Vector3.Distance(at, Console) < Desk)
            {
                pulling = 0;
                game.Save(Console + Vector3.up);
                Sfx.Play("Click");
                Sfx.Play("Groan");
                whirr.Play();
                ToldAt = game.Clock;
            }
            Slug.Drawn = pulling >= 1 && pulling < Winds + 2 ? Infirmary.Magnet + Vector3.up * 74 : null;
            if (pulling >= 0)
            {
                var then = pulling;
                pulling += dt;
                Say(Pulling, then, pulling);
                var k = Mathf.Clamp01(pulling / Winds);
                if (pulling < Winds + 4) game.Player.Shake(0.05f + 0.2f * k * k);
                bool Passed(float every) => Mathf.Floor(then / every) != Mathf.Floor(pulling / every);
                if (pulling < Winds && Passed(Every)) Send();
                if (pulling < Winds && Passed(1.7f))
                {
                    var thing = Instantiate(Kit.I.Prop(Random.value < 0.5f ? "DripStand" : "Cart"), transform).transform;
                    var side = Random.Range(-60f, 60f);
                    Fling(thing, V(-500, Random.Range(100f, 600f), -1200 + side), V(690, Infirmary.Up + 130, -1200 + side), Infirmary.Magnet + new Vector3(-64, Random.Range(20f, 140f), Random.Range(-80f, 80f)), 1.5f, 0.9f);
                    Sfx.At("Clank", Infirmary.Magnet, 0.5f);
                }
                if (then < Winds && pulling >= Winds) Tear();
            }
            for (var i = flung.Count - 1; i >= 0; i--)
            {
                var it = flung[i];
                it.t += dt / it.takes;
                var t = Mathf.Min(it.t, 1);
                var s = t * t;
                it.what.position = (1 - s) * (1 - s) * it.from + 2 * s * (1 - s) * it.past + s * s * it.to;
                it.what.Rotate(it.spin * (dt * (1 - 0.6f * s)), Space.World);
                it.what.localScale = Vector3.Lerp(it.what.localScale, it.size, s * 0.2f);
                if (it.t < 1) continue;
                flung.RemoveAt(i);
                Sfx.At("Clank", it.to);
                Sfx.At("Clobber", it.to);
                game.Player.Shake(0.5f);
                for (var k = 0; k < 4; k++) Fx.I.Dust(it.to + Random.insideUnitSphere * 30, Vector3.left, true);
            }
            if (torn < 0) return;
            torn += dt;
        }

        /// The next of them up to see what the noise is.
        void Send()
        {
            for (; sent < Infirmary.Staff.Count; sent++)
            {
                if (Infirmary.Staff[sent].when != When.Pulling || !Game.I.Crowd[sent].Alive) continue;
                Game.I.Crowd[sent++].Rouse(true);
                return;
            }
        }

        void Tear()
        {
            var game = Game.I;
            torn = 0;
            game.Taken.Add(Torn);
            foreach (var box in Front.leaf.GetComponentsInChildren<Collider>()) Destroy(box);
            Destroy(Front.leaf.GetComponent<UnityEngine.AI.NavMeshObstacle>());
            Fling(Front.leaf, Front.leaf.position, V(560, Infirmary.Up + 330, -1230), Infirmary.Magnet + new Vector3(-72, 130, 0), 1.5f, 0.42f);
            Sfx.Play("Boom");
            Sfx.Play("Groan");
            game.Player.Shake(1.4f);
            Rouse(When.Leaving, false);
            ToldAt = game.Clock;
            game.Save(Console + Vector3.up);
        }

        /// In the back, in with the blankets.
        public override bool Left()
        {
            if (riding >= 0) return riding > Rides;
            riding = 0;
            var eye = Game.I.Player.Eye;
            (satFrom, satLooking) = (eye.position, eye.rotation);
            Look(satFrom, satLooking);
            Sfx.Play("Clank");
            return false;
        }

        void Ride(float dt)
        {
            if (riding < 0) return;
            var then = riding;
            riding += dt;
            foreach (var (when, words) in Riding) if (then <= when && riding > when) Hunter.Shout(words, true);
            if (then < 3.4f && riding >= 3.4f) Sfx.Play("Groan", 0.7f);
            Game.I.Dark = Mathf.Clamp01((riding - 3.6f) / 2.6f);
        }

        void Update()
        {
            var game = Game.I;
            if (!game.Playing || admission) return;
            for (var i = 0; i < slats.Count; i++)
            {
                var shut = Mathf.Clamp01(roof * 1.6f - 0.06f * i);
                slats[i].gameObject.SetActive(shut > 0);
                slats[i].position = V(0, Infirmary.High + 7, -180 * i - 90 * shut);
                slats[i].localScale = new(2 * Infirmary.Half, 4, 181 * shut);
            }
            Light(Time.deltaTime);
            var turning = pulling >= 0 ? Mathf.Clamp01(pulling / Winds) * (1 - Mathf.Clamp01((pulling - Winds - 1) / 3)) : 0;
            (whirr.volume, whirr.pitch) = (0.75f * Mathf.Sqrt(turning) * Settings.Loudness("Blades"), 0.35f + 1.5f * turning);
            if (riding < 0) return;
            // Sat on the bench, looking back at where you've been.
            var t = Mathf.SmoothStep(0, 1, riding / 1.7f);
            var going = Mathf.Max(0, riding - 3.6f);
            var jolt = going > 0 ? 0.7f * Mathf.PerlinNoise(Time.time * 7, 0) * Mathf.Clamp01(going) : 0;
            Look(Vector3.Lerp(satFrom, V(-13, 66 + jolt, -2486), t) + Vector3.up * (-9 * Mathf.Sin(Mathf.PI * t)), Quaternion.Slerp(satLooking, Quaternion.Euler(7 + 3 * jolt, 184, 2 * Mathf.Sin(riding * 2)), t));
        }

        /// It's another place downstairs, and another again with the roof shut: nobody lit it for both.
        void Light(float dt)
        {
            var at = Game.I.Player.State.position;
            deep = Mathf.MoveTowards(deep, Mathf.InverseLerp(-60, -260, at.y), dt * 2);
            var hall = Has(Label) && at.z > -40 && at.z < Infirmary.Long;
            alarm = Mathf.MoveTowards(alarm, hall ? Has(Torn) ? 0.5f : 1 : 0, dt * 0.5f);
            still = Mathf.MoveTowards(still, Penitent.Inside(at) ? 1 : 0, dt * 3);
            Color Mixed(Color a, Color b, Color c) => Color.Lerp(Color.Lerp(Color.Lerp(a, b, alarm), c, deep), Penitent.Blank, still);
            RenderSettings.fogColor = Mixed(day.fog, dark.fog, cellar.fog);
            RenderSettings.ambientSkyColor = Mixed(day.sky, dark.sky, cellar.sky);
            RenderSettings.ambientGroundColor = Mixed(day.ground, dark.ground, cellar.ground);
            RenderSettings.ambientEquatorColor = Color.Lerp(RenderSettings.ambientSkyColor, RenderSettings.ambientGroundColor, 0.5f) * 0.95f;
            RenderSettings.fogStartDistance = Mathf.Lerp(Mathf.Lerp(day.near, dark.near, alarm), cellar.near, deep);
            RenderSettings.fogEndDistance = Mathf.Lerp(Mathf.Lerp(day.far, dark.far, alarm), cellar.far, deep);
            RenderSettings.reflectionIntensity = Mathf.Lerp(Mathf.Lerp(1, 0.35f, Mathf.Max(alarm, deep)), 0, still);
            foreach (var lamp in red)
            {
                lamp.enabled = roof > 0;
                lamp.intensity = Fx.Bright(5 * roof * (0.35f + 0.65f * Mathf.Max(0, Mathf.Sin(Time.time * 3 + lamp.transform.position.x))));
            }
        }

        void OnDestroy()
        {
            Slug.Drawn = null;
            RenderSettings.reflectionIntensity = 1;
        }

        /// Dev: off the table with your things; the eye; the label read; the doors off.
        public override void Skip(int to)
        {
            var game = Game.I;
            if (admission) admission.End();
            if (!Has(Things))
            {
                game.Taken.Add(Things);
                game.Weapons.Return();
            }
            if (to == 0)
            {
                game.Player.Place(V(0, Infirmary.Up + 1, 120));
                return;
            }
            if (to >= 2 || to == 1) game.Taken.Add(Eye);
            if (to == 1)
            {
                game.Player.Place(V(-1900, Infirmary.Up + 1, -850));
                return;
            }
            game.Taken.Add(Infirmary.Gate);
            if (!Has(Label)) Seal();
            (roof, closing) = (1, 12);
            if (to == 2)
            {
                game.Player.Place(V(590, 1, -260), Mathf.PI);
                return;
            }
            if (!Has(Torn))
            {
                pulling = Winds;
                Tear();
            }
            game.Player.Place(V(0, 1, -1500));
        }
    }

    /// What the gas man leaves behind: stand in it and your heart forgets what it was doing.
    public class Ether : MonoBehaviour
    {
        const float Lasts = 6, Wide = 125, Saps = 0.16f;
        float age, puff;

        public static void Put(Vector3 at) => new GameObject("Ether").AddComponent<Ether>().transform.position = at;

        void FixedUpdate()
        {
            var game = Game.I;
            if (!game.Playing) return;
            age += Time.fixedDeltaTime;
            if (age > Lasts) Destroy(gameObject);
            if (Vector3.Distance(game.Player.State.position + Vector3.up * 36, transform.position) > Wide || game.Player.State.dash != null || game.Unarmed) return;
            game.Heart.blood = Mathf.Max(0, game.Heart.blood - Saps * Time.fixedDeltaTime);
            game.Player.Kick(0.03f * Mathf.Sin(age * 9));
        }

        void Update()
        {
            if (!Game.I.Playing || (puff -= Time.deltaTime) > 0 || age > Lasts - 0.8f) return;
            puff = 0.045f;
            var off = Random.insideUnitSphere * Wide * 0.85f;
            Fx.I.Vapour(transform.position + new Vector3(off.x, Mathf.Abs(off.y) * 0.5f, off.z), 64);
        }
    }
}
