using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Morrow Heights: a ring of four streets round a park, and a gated close off the north side of it. Somebody on the close
    /// was paid for you, and you've to work out which house. Here places are as they are in the world: +Z is north.
    public static class Heights
    {
        /// A house and its garden. It's drawn with the road towards +Z, and then turned to face it.
        public class Plot
        {
            public string look, whose, letter;
            /// You can go in.
            public bool open;
            public Vector3 at;
            public float yaw;
            public int flamingos, car = -1;
            public bool Tall => look.EndsWith("Butter") || look.EndsWith("Blue");
            public Vector3 Of(float x, float y, float z) => at + Quaternion.Euler(0, yaw, 0) * new Vector3(x, y, z);
            public Plot(string look, float x, float z, float yaw, string whose, string letter)
            {
                (this.look, at, this.yaw, this.whose, this.letter) = (look, new(x, 0, z), yaw, whose, letter);
                open = look.StartsWith("Open");
            }
        }

        /// Something to read, or hear. `tells`: what it says about him, if it does.
        public class Clue
        {
            public Vector3 at;
            public string title, words, tells;
        }

        /// What's shut: somewhere across a way through, along x or not, and whether the lockdown opens it or shuts it.
        public class Leaf
        {
            public Vector3 at;
            public float wide, high;
            public bool across, opens;
        }

        const int Posted = 2, Phone = 4, First = 5, His = 15;
        public static readonly Plot[] Plots =
        {
            // Dividend Drive, from the south.
            new("HouseMint", -2250, 400, 90, "THE PENNYWORTHS", "FINAL NOTICE. YOUR HEDGE IS TWO INCHES OVER. THE HEDGE HAS BEEN INFORMED") { car = 1 },
            new("OpenButter", -2250, 1260, 90, "MR HAROLD GRIST", "THANK YOU FOR TWENTY YEARS OF SERVICE. PLEASE RETURN THE CHAIR"),
            new("HousePink", -2250, 2120, 90, "THE ODDYS", "NOT FOR US. IT'S FOR THE NEW MAN ON HANDSHAKE CLOSE: A STAIRLIFT BROCHURE. HE'S WRITTEN 'NO STAIRS' ON IT AND SENT IT BACK") { flamingos = 2 },
            new("OpenBlue", -2250, 2980, 90, "MISS L. VANE", "WE ARE SORRY FOR YOUR LOSS. IT IS SCHEDULED FOR THURSDAY"),
            new("OpenMint", -2250, 3840, 90, "MRS B. TULLY", "YOUR TELEPHONE BILL. FORTY-ONE PAGES, ALL OF IT ONE CALL") { car = 2 },
            // Overtime Avenue. You come out of the woods behind the first.
            new("OpenPink", -1100, -750, 0, "THE DOBBSES", "YOUR BACK FENCE IS DOWN. ANYTHING COULD WALK IN") { car = 3 },
            new("HouseButter", -240, -750, 0, "MR PYKE", "YOU HAVE WON A CRUISE. SAILS TONIGHT. STAFF ONLY. NOT YOU"),
            new("HouseMint", 620, -750, 0, "THE OCCUPIER", "TO THE OCCUPIER: PLEASE STOP") { flamingos = 1 },
            // Bonus Boulevard.
            new("OpenPink", 2250, 2980, 270, "THE FAIRWEATHERS", "ABOUT THE SCREAMING. IT IS NOT ON THE LIST OF PERMITTED NOISES") { car = 1 },
            new("HouseBlue", 2250, 3840, 270, "DR AMES", "SAMPLES ENCLOSED. DO NOT ENCLOSE ANY MORE"),
            // Pension Place.
            new("HouseButter", -2250, 5150, 180, "MRS HALLOWAY", "WE REGRET TO INFORM YOU THAT YOUR HUSBAND HAS BEEN PROMOTED") { flamingos = 2 },
            new("OpenMint", 2250, 5150, 180, "MR STUBBS", "YOUR BUNKER COUNTS AS A SHED. NO SHEDS"),
            // Handshake Close. One floor, a red car, three flamingos: there's only one with all of those.
            new("HouseBlue", -750, 5400, 90, "THE FENNS", "CONGRATULATIONS ON THE NEW CAR. RED WAS THE RIGHT CHOICE") { car = 0 },
            new("HouseMint", 750, 5400, 270, "MISS TODD", "NO FLAMINGOS. THE ASSOCIATION THANKS YOU") { car = 0 },
            new("HousePink", -750, 6260, 90, "THE GRAYS", "SECOND WARNING. ALL THREE FLAMINGOS. WE LIKE THE BLUE CAR") { car = 1, flamingos = 3 },
            new("OpenPink", 750, 6260, 270, "N. O'TIME", "WELCOME HOME. A DEAL'S A DEAL. REGARDS, T. M.") { car = 0, flamingos = 3 },
            new("HouseButter", 0, 7450, 180, "THE COLONEL", "UPSTAIRS OR DOWN, COLONEL, WE CAN SEE YOU IN THE WINDOW") { car = 0, flamingos = 3 },
        };
        public static Plot Nicks => Plots[His];

        /// The three that tell you something come first.
        public static readonly Clue[] Clues = new Clue[]
        {
            Mail(Plots[Posted], "ONE FLOOR"),
            new() { at = Plots[Phone].Of(150, 48, 50), title = "SOMEBODY'S STILL TALKING", words = "...AND HIM ON THE CLOSE, BRENDA. NEW RED CAR. NO JOB. WHERE DOES A MAN GET A RED CAR?", tells = "RED CAR" },
            new() { at = new(470, 44, 3820), title = "HANDSHAKE CLOSE: COMPLAINTS", words = "THE NEW RESIDENT HAS THREE FLAMINGOS. THE LIMIT IS TWO. HE SAYS THEY WERE A GIFT FROM TOM", tells = "THREE FLAMINGOS" },
            new() { at = new(-1000, 48, -225), title = "WHERE EVERYBODY LIVES", words = "SOMEBODY'S PAINTED OVER HANDSHAKE CLOSE. 'IF YOU NEED TO KNOW, ASK. IF YOU ASK, WE'LL KNOW'" },
        }.Concat(Plots.Where((_, i) => i != Posted).Select(p => Mail(p))).ToArray();
        public const int Telling = 3;

        static Clue Mail(Plot plot, string tells = null) => new() { at = plot.Of(60, 50, 468), title = plot.whose, words = plot.letter, tells = tells };

        /// The way out of the back of the close, the main gate, and the close's own gate behind you.
        public static readonly Leaf[] Leaves =
        {
            new() { at = new(1507, 0, 5400), wide = 160, high = 114, opens = true }, new() { at = new(1500, 0, -1516), wide = 330, high = 150, across = true, opens = true },
            new() { at = new(0, 0, 4690), wide = 330, high = 150, across = true },
        };
        /// What they drag into the road.
        public static readonly (Vector3 at, float yaw)[] Blocks =
        {
            (new(1410, 0, 3300), 0), (new(1590, 0, 3300), 0), (new(-1410, 0, 2600), 0), (new(-1590, 0, 2600), 0), (new(600, 0, 4310), 90), (new(600, 0, 4490), 90), (new(1400, 0, -900), 0), (new(1600, 0, -900), 0),
        };
        /// The van, stuck where the main gate would like to be.
        public static readonly (Vector3 at, float yaw) Van = (new(1605, 0, -1470), 12);

        static (int look, Vector3 at, float yaw) In(int plot, int look, float x, float z, float y = 12, float turn = 0) => (look, Plots[plot].Of(x, y, z), Plots[plot].yaw + turn);
        /// Just inside the front door.
        static (int look, Vector3 at, float yaw) Hall(int plot, int look) => In(plot, look, 0, Plots[plot].Tall ? 70 : 90);

        /// Everybody who's about from the start, by look (see Level.looks), and which way they're facing.
        static readonly (int look, Vector3 at, float yaw)[] About =
        {
            In(First, 4, -60, 40), In(First, 5, 150, -20, 12, 180), Hall(6, 6), Hall(7, 4), Hall(0, 5), In(1, 4, 40, 40), In(1, 6, 0, 40, 128), Hall(2, 4), In(3, 5, 0, 30), In(3, 4, 0, 40, 128),
            In(Phone, 6, -60, 40), In(Phone, 5, 330, 0, 0), In(8, 4, -60, 40), In(8, 5, 150, -20), Hall(9, 6), Hall(10, 4), In(11, 5, -60, 40), In(11, 4, 330, 0, 0),
            Hall(12, 4), Hall(13, 6), Hall(14, 5), Hall(16, 4),
            // The show home, the concert, and the supermarket.
            (6, new(-1910, 8, -680), 90), (5, new(0, 40, 1000), 180), (4, new(-200, 0, 700), 90), (6, new(260, 0, 1250), 200),
            (5, new(2360, 1, 340), 270), (6, new(2700, 1, 680), 270), (4, new(2060, 1, 850), 270), (7, new(2680, 1, 1148), 180), (7, new(2915, 0, 1650), 180),
            // The association: dug in at the pool, in its office, and on the gate.
            (7, new(275, -36, 1880), 180), (7, new(-125, -120, 2650), 180), (7, new(55, -120, 2850), 180), (7, new(275, -120, 2700), 180), (7, new(-350, 4, 3900), 180), (7, new(20, 4, 3700), 180), (7, new(-130, 0, 4560), 180), (7, new(130, 0, 4560), 180),
        };
        /// He's the next one after those. Then everybody who turns out for the lockdown.
        public static int Nick => About.Length;
        static readonly (int look, Vector3 at, float yaw)[] Late =
        {
            (7, new(-120, 0, 5150), 0), (7, new(120, 0, 5150), 0), (7, new(0, 0, 4950), 0), (7, new(1260, 0, 5560), 0), (7, new(1300, 0, 5240), 270), (7, new(1750, 0, 5480), 270), (7, new(2000, 0, 5750), 270), (5, new(2760, 0, 5250), 270),
            (7, new(700, 0, 4330), 90), (7, new(700, 0, 4470), 90), (7, new(1420, 0, 3180), 0), (7, new(1580, 0, 3180), 0), (5, new(1750, 0, 2450), 0), (7, new(-560, 0, 2400), 40), (7, new(560, 0, 2600), 20),
            (7, new(-1420, 0, 2480), 0), (7, new(-1580, 0, 2480), 0), (5, new(900, 0, 900), 20), (7, new(1780, 0, 1000), 0), (7, new(1400, 0, -1040), 0), (7, new(1600, 0, -1040), 0), (7, new(1480, 0, -1260), 0), (5, new(1180, 0, -400), 0),
        };
        public static (int from, int to) Squads => (Nick + 1, Nick + 1 + Late.Length);
        static IEnumerable<(int look, Vector3 at, float yaw)> Everyone => About.Append(In(His, Hunter.Partner, 4, 34)).Concat(Late);

        static readonly Lock Gate = new()
        {
            piece = Piece.Eye, whose = "THE TREASURER", hint = "HE'S HAVING A BARBECUE, ROUND THE SIDE OF THE ASSOCIATION'S OFFICE. SOMETHING'S BURNING", at = new(800, 0, 3850), gate = new(0, 0, 4687), wide = 330, high = 150,
            ambush = new[] { (7, new Vector3(900, 0, 3500)), (7, new Vector3(620, 0, 4180)), (5, new Vector3(1150, 0, 3700)), (5, new Vector3(1150, 0, 4050)), (7, new Vector3(390, 4, 3740)) },
        };

        /// How it looks with the curfew on: the sun's gone in with everybody else.
        public static readonly Mood Curfew = new()
        {
            fog = new(0.42f, 0.2f, 0.17f), top = new(0.07f, 0.08f, 0.17f), cloud = new(0.62f, 0.22f, 0.16f), sun = new(1, 0.45f, 0.28f), sunPower = 1.5f, sunWay = V(0.5f, -0.3f, -0.65f),
            sky = new(0.42f, 0.34f, 0.42f), ground = new(0.24f, 0.19f, 0.17f), lamp = new(1, 0.8f, 0.5f), hands = Color.white, wet = 0.45f, stars = 0.3f,
        };

        public static Level Level() => new()
        {
            name = "THE SUBURBS", air = "Night", toll = "RESIDENTS KILLED", estate = true,
            blurb = "The receipt says Handshake Close. Somebody there got paid for you. You don't have to kill the neighbours. They'll try to kill you.",
            spawn = new(-1100, 1, -2700), exit = new(1470, 0, -1700), leave = "THE MAIN GATE'S JAMMED OPEN. GET OUT",
            hunters = Everyone.Select(p => p.at).ToArray(), looks = Everyone.Select(p => p.look).ToArray(), yaws = Everyone.Select(p => p.yaw).ToArray(),
            // In no order but the one you'd most likely find them in: you've got to one once you've been there.
            stops = new Vector3[]
            {
                new(-1125, 1, -1350), new(-1500, 1, 0), new(-1500, 1, 1850), new(-1500, 1, 3700), new(-900, 1, 4400), new(560, 1, 3480), new(0, 1, 4480), new(0, 1, 5800), new(1680, 1, 5400), new(1500, 1, 4400), new(1500, 1, 2500), new(1500, 1, 0),
            },
            hearts = new Vector3[] { new(2630, -110, 5720), new(2750, 0, 1510) },
            guns = new[] { (WeaponKind.Shotgun, Plots[First].Of(330, 0, -60)) },
            locks = new[] { Gate },
            mood = new Mood
            {
                fog = new(0.76f, 0.6f, 0.54f), top = new(0.26f, 0.38f, 0.62f), cloud = new(1.15f, 0.66f, 0.55f), sun = new(1, 0.76f, 0.55f), sunPower = 2.5f, sunWay = V(0.5f, -0.55f, -0.65f),
                sky = new(0.72f, 0.7f, 0.8f), ground = new(0.36f, 0.36f, 0.27f), lamp = new(1, 0.8f, 0.5f), hands = Color.white, wet = 0.45f,
            },
            build = Build,
        };

        const float Road = 190, Side = 1500, North = 4400, Back = 3000, Edge = 3900;

        static void Build(LevelBuilder b)
        {
            var random = new System.Random(7);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());

            // All of it, with a swimming pool in it, and what somebody's been digging behind his house.
            b.Ground(new(-Edge, -140, -3000), new(Edge, 0, 8300), Surface.Cabin, Surface.Grass,
                (new(-425, -120, 1700), new(425, 0, 3100)), (new(2500, -110, 5400), new(2610, 0, 5590)), (new(2500, -110, 5590), new(2720, -8, 5800)));
            foreach (var s in new[] { -1, 1 }) b.Solid(new(s * Edge, -140, -3000), new(s * (Edge - 60), 1600, 8300));
            b.Solid(new(-Edge, -140, -3000), new(Edge, 1600, -2940));
            b.Solid(new(-Edge, -140, 8240), new(Edge, 1600, 8300));

            // The streets: a strip down each side to walk on, and a kerb.
            void Street(float x0, float z0, float x1, float z1)
            {
                var along = Mathf.Abs(z1 - z0) > Mathf.Abs(x1 - x0);
                b.Trim(new(x0 - (along ? Road : 0), 0, z0 - (along ? 0 : Road)), new(x1 + (along ? Road : 0), 1.2f, z1 + (along ? 0 : Road)), Surface.Asphalt, Surface.Asphalt);
                var long_ = along ? z1 - z0 : x1 - x0;
                for (var t = 130f; t < long_ - 100; t += 200)
                    if (along) b.Trim(new(x0 - 4, 0, z0 + t), new(x0 + 4, 1.8f, z0 + t + 90), Surface.Concrete, Surface.Concrete);
                    else b.Trim(new(x0 + t, 0, z0 - 4), new(x0 + t + 90, 1.8f, z0 + 4), Surface.Concrete, Surface.Concrete);
            }
            void Walk(float x0, float z0, float x1, float z1) => b.Trim(new(x0, 0, z0), new(x1, 2.6f, z1), Surface.Concrete, Surface.Paving);
            Street(-Side, -Road, -Side, North + Road);
            Street(Side, -1900, Side, North + Road);
            Street(-Side + Road, 0, Side - Road, 0);
            Street(-Side + Road, North, Side - Road, North);
            Street(0, North + Road, 0, 6750);
            b.Trim(new(-420, 0, 6600), new(420, 1, 7020), Surface.Asphalt, Surface.Asphalt);
            const float In = Side - Road, Out = Side + Road, Path = 80;
            Walk(-Out - Path, -Road - Path, -Out, North + Road + Path);
            Walk(Out, -1480, Out + Path, North + Road + Path);
            Walk(-Out, -Road - Path, In, -Road);
            Walk(In - Path, -1480, In, -Road - Path);
            Walk(-Out, North + Road, -Road, North + Road + Path);
            Walk(Road, North + Road, Out, North + Road + Path);
            foreach (var s in new[] { -1, 1 })
            {
                Walk(s < 0 ? -In : In - Path, Road, s < 0 ? -In + Path : In, North - Road);
                Walk(s < 0 ? -Road - Path : Road, 4700, s < 0 ? -Road : Road + Path, 6600);
            }
            Walk(-In + Path, Road, In - Path, Road + Path);
            Walk(-In + Path, North - Road - Path, In - Path, North - Road);

            foreach (var plot in Plots)
            {
                (b.turned, b.shift) = (Quaternion.Euler(0, plot.yaw, 0), plot.at);
                Lot(b, plot, random);
            }
            (b.turned, b.shift) = (Quaternion.identity, Vector3.zero);

            // Everybody's back fence, with a board or two missing between one garden and the next.
            void Fence(float x0, float z0, float x1, float z1, float gap = -1)
            {
                void Run(float from, float to)
                {
                    if (to - from < 1) return;
                    // `t0` to `t1` along it, `deep` either side.
                    (Vector3, Vector3) Bit(float t0, float t1, float low, float high, float deep) =>
                        x0 == x1 ? (new(x0 - deep, low, t0), new(x0 + deep, high, t1)) : (new(t0, low, z0 - deep), new(t1, high, z0 + deep));
                    void Look(float t0, float t1, float low, float high, float deep)
                    {
                        var (p, q) = Bit(t0, t1, low, high, deep);
                        b.Trim(p, q, Surface.Planks, Surface.Planks);
                    }
                    var (near, far) = Bit(from, to, 0, 130, 5);
                    b.Solid(near, far);
                    // Panels between posts, and no two put up by the same person.
                    var panels = Mathf.Max(1, Mathf.RoundToInt((to - from) / 150));
                    var wide = (to - from) / panels;
                    for (var k = 0; k < panels; k++)
                    {
                        float t = from + wide * k, high = 126 + Some(-8, 4);
                        Look(t, t + wide, Some(0, 5), high, Some(3.4f, 4.6f));
                        Look(t - 1, t + wide + 1, high, high + 4, 7);
                        foreach (var y in new[] { 26, 88 }) Look(t, t + wide, y, y + 8, 6.5f);
                        Look(t - 5, t + 5, 0, 138, 8);
                    }
                    Look(to - 5, to + 5, 0, 138, 8);
                }
                float a = x0 == x1 ? z0 : x0, c = x0 == x1 ? z1 : x1;
                if (gap < 0) Run(a, c);
                else
                {
                    Run(a, a + gap);
                    Run(a + gap + 130, c);
                }
            }
            foreach (var s in new[] { -1, 1 }) Fence(s * Back, -1500, s * Back, 5900);
            Fence(-Back, 5900, -1514, 5900);
            Fence(1514, 5900, Back, 5900);
            Fence(-Back, -1500, 1050, -1500, 1810); // where you come in
            for (var i = 0; i < 6; i++) Fence(-Back, -30 + 860 * i, -2480, -30 + 860 * i, i % 2 == 0 ? 60 : 330);
            for (var i = 0; i < 3; i++) Fence(-1530 + 860 * i, -1500, -1530 + 860 * i, -960, i % 2 == 0 ? 60 : 340);
            foreach (var (z, gap) in new[] { (2480, 330), (3410, 60), (4270, 330) }) Fence(2480, z, Back, z, gap);
            foreach (var z in new[] { 5830, 6700 })
            {
                Fence(-1486, z, -960, z, 300);
                Fence(960, z, 1486, z, 120);
            }

            // Woods, all the way round. You come out of the bottom of them.
            void Woods(float x0, float z0, float x1, float z1)
            {
                for (var x = x0; x < x1; x += 320)
                    for (var z = z0; z < z1; z += 290)
                    {
                        float px = x + Some(-90, 90), pz = z + Some(-80, 80);
                        if (pz < -1500 && Mathf.Abs(px + 1125) < 150 + 60 * Mathf.Sin(pz / 300)) continue;
                        b.Pine(px, -pz, Some(0.8f, 1.4f), Some(0, 360));
                    }
            }
            Woods(-2900, -2900, 950, -1600);
            Woods(2000, -2850, 3800, -1700);
            foreach (var s in new[] { -1, 1 })
            {
                Woods(s < 0 ? -3750 : 3150, -2800, s < 0 ? -3100 : 3750, 5900);
                Woods(s < 0 ? -3750 : 1700, 6080, s < 0 ? -1650 : 3750, 8150);
            }
            b.Tufts(new(-2950, 0, -2900), new(1000, 0, -1520), 800, 21);
            b.Tufts(new(-2980, 0, -1480), new(-2500, 0, 5880), 620, 22);
            b.Tufts(new(2860, 0, -1400), new(2980, 0, 5350), 300, 23);
            b.Tufts(new(-1480, 0, -1480), new(1030, 0, -1000), 260, 24);
            foreach (var s in new[] { -1, 1 })
            {
                b.Tufts(new(s * 1480, 0, 4720), new(s * 1000, 0, 7950), 260, 25 + s);
                b.Tufts(new(s * 1200, 0, 300), new(s * 620, 0, 4050), 420, 28 + s);
            }

            // The close. They've walled it in, and put a gate on it.
            b.Barrier(-4680, -1514, 1514, Gate, 210, Surface.Brick, Surface.Concrete);
            void Wall(float x0, float z0, float x1, float z1)
            {
                b.Box(new(x0, 0, z0), new(x1, 210, z1), Surface.Brick, Surface.Concrete);
                b.Solid(new(x0, 210, z0), new(x1, 2400, z1));
            }
            Wall(-1514, 4680, -1500, 8000);
            Wall(1500, 4680, 1514, 5320);
            Wall(1500, 5480, 1514, 8000);
            b.Box(new(1500, 114, 5320), new(1514, 210, 5480), Surface.Brick, Surface.Concrete, false);
            b.Solid(new(1500, 210, 5320), new(1514, 2400, 5480));
            Wall(-1514, 7986, 1514, 8000);
            b.Lamp(-262, -4600, 250);
            b.Lamp(262, -5000, 250);
            b.Lamp(-262, -6000, 250);
            b.Lamp(440, -6900, 250);
            b.Words("HANDSHAKE CLOSE", new(-700, 150, 4680), Vector3.back, 34, new(0.85f, 0.78f, 0.6f));
            b.Words("YOU'VE EARNED IT", new(700, 150, 4680), Vector3.back, 30, new(0.85f, 0.78f, 0.6f));
            b.Words("NO WAY THROUGH", new(1514, 150, 5400), Vector3.right, 16, new(0.85f, 0.78f, 0.6f));

            // The main gate, and what's past it: the road to the yard.
            void Gateside(float x0, float x1)
            {
                Wall(x0, -1532, x1, -1500);
                b.Trim(new(x0, 196, -1540), new(x1, 214, -1492), Surface.Concrete, Surface.Concrete);
            }
            Gateside(1050, 1335);
            Gateside(1665, Edge);
            b.Box(new(1335, 150, -1532), new(1665, 210, -1500), Surface.Brick, Surface.Concrete, false);
            b.Solid(new(1335, 210, -1532), new(1665, 2400, -1500));
            b.Trim(new(1315, 208, -1544), new(1685, 220, -1488), Surface.Hazard, Surface.Hazard);
            Wall(1036, -3000, 1050, -1500);
            foreach (var s in new[] { -1, 1 }) Wall(1500 + s * 190, -1900, 1500 + s * 176, -1532);
            b.Solid(new(1310, 0, -1900), new(1690, 2400, -1880));
            b.Words("MORROW HEIGHTS", new(1500, 180, -1500), Vector3.forward, 34, new(0.85f, 0.78f, 0.6f));
            b.Words("RESIDENTS LEAVE BY APPOINTMENT", new(1190, 120, -1500), Vector3.forward, 12, new(0.85f, 0.78f, 0.6f));
            b.Lamp(1290, 1420, 250);
            b.Lamp(1712, 1100, 250);

            // Where you are.
            void Sign(string street, float x, float z, Vector3 facing)
            {
                b.Box(new(x - 3, 0, z - 3), new(x + 3, 118, z + 3), Surface.Plates);
                var side = Vector3.Cross(Vector3.up, facing) * 74;
                Vector3 at = new(x, 106, z);
                b.Trim(at - side - Vector3.up * 11 - facing * 4, at + side + Vector3.up * 11 + facing * 4, Surface.Concrete, Surface.Concrete);
                foreach (var s in new[] { -1, 1 }) b.Words(street, at + facing * 4 * s, facing * s, 13, new(0.95f, 0.88f, 0.7f));
            }
            Sign("DIVIDEND DRIVE", -1270, 290, Vector3.forward);
            Sign("OVERTIME AVENUE", -1290, -215, Vector3.right);
            Sign("BONUS BOULEVARD", 1270, 290, Vector3.forward);
            Sign("PENSION PLACE", 1210, 4150, Vector3.right);
            Sign("PENSION PLACE", -1210, 4150, Vector3.right);
            b.Model("Notice", new(-1000, 0, -235), 0);
            b.Solid(new(-1050, 0, -241), new(-950, 80, -229));
            b.Model("Notice", new(-700, 0, 4200), 0);
            b.Solid(new(-750, 0, 4194), new(-650, 80, 4206));
            foreach (var (x, z) in new[] { (-1750, 300), (-1750, 2550), (-1750, 4120), (1240, 1500), (1240, 3600), (1750, 2500), (-700, 240), (700, 240), (600, 4150), (-1240, 1500), (-1240, 3200) }) b.Lamp(x, -z, 250);
            foreach (var (x, z, paint) in new[] { (-1360, 900, 3), (-1640, 3350, 0), (1360, 1900, 2), (1640, 3900, 1), (1360, 500, 0) }) b.Car(x, -z, paint);

            Park(b);
            Office(b);
            b.shift = new(875, 0, -6400);
            Pool(b);
            b.shift = new(-850, 0, -7800);
            Concert(b, random);
            b.shift = new(1500, 0, -9850);
            Parade(b);
            b.shift = new(-1270, 0, -12760);
            ShowHome(b);
            b.shift = new(3920, 0, 830);
            Bunker(b);
            b.shift = Vector3.zero;
            b.Thing("SignHome", new(-1750, 0, -470), new(150, 120, 8), 20);
        }

        /// One house, its front garden and its drive.
        static void Lot(LevelBuilder b, Plot plot, System.Random random)
        {
            b.House(plot.look, plot.Tall, plot.open);
            b.Trim(new(-26, 0, plot.Tall ? 216 : 203), new(26, 1.2f, 480), Surface.Concrete, Surface.Paving);
            b.Model("Mailbox", new(60, 0, 468), 0);
            b.Solid(new(54, 0, 462), new(66, 56, 474));
            b.Trim(new(264, 0, 88), new(396, 1, 548), Surface.Concrete, Surface.Concrete);
            if (plot.car >= 0) b.Car(330, plot.Tall ? -250 : -380, plot.car);
            if (plot.Tall)
                foreach (var x in new[] { -330, -170 })
                {
                    b.Model("Fence", new(x, 0, 450), 0);
                    b.Solid(new(x - 80, 0, 446), new(x + 80, 42, 454));
                }
            for (var k = 0; k < plot.flamingos; k++) b.Model("Flamingo", new(-110 - 62 * k, 0, 330 + 34 * (k % 2)), 40 * k - 30);
            if (plot.flamingos == 0) b.Pine(-240, -330, 0.55f, plot.at.z % 360);
            // Out the back: something to burn things in, and somewhere to sit and watch it.
            b.Thing("Barrel", new(-300, 0, -480), new(30, 46, 30), 70);
            b.Model("Chair", new(-230, 0, -520), 250);
            if (random.Next(2) == 0) b.Crate(300, 0, 600, 48);
            if (!plot.open) return;
            if (plot.Tall) Tall(b);
            else Ranch(b, plot == Nicks);
        }

        /// A wall in a house, between two corners, with holes in it: how far along each starts and ends, and how high.
        static void Panel(LevelBuilder b, Vector3 from, Vector3 to, Surface surface, params (float a, float c, float low, float high)[] holes)
        {
            var along = to.x - from.x > to.z - from.z ? 0 : 2;
            void Piece(float a, float c, float low, float high)
            {
                if (c - a < 0.1f || high - low < 0.1f) return;
                Vector3 p = from, q = to;
                (p[along], q[along], p.y, q.y) = (a, c, low, high);
                b.Box(p, q, surface, surface, false);
            }
            var at = from[along];
            foreach (var (a, c, low, high) in holes.OrderBy(h => h.a))
            {
                Piece(at, a, from.y, to.y);
                Piece(a, c, from.y, low);
                Piece(a, c, high, to.y);
                at = c;
            }
            Piece(at, to[along], from.y, to.y);
        }

        /// Inside a long low house: a front room, a kitchen, and a door through to the garage. It fits homes.ranch.
        static void Ranch(LevelBuilder b, bool his)
        {
            const float floor = 12, top = 116;
            b.Box(new(-239, 0, -169), new(44, floor, 129), Surface.Concrete, Surface.Carpet, false);
            b.Box(new(44, 0, -169), new(239, floor, 129), Surface.Concrete, Surface.Tiles, false);
            b.Box(new(-239, top, -169), new(239, top + 6, 129), Surface.Ceiling, Surface.Roof, false);
            Panel(b, new(-239.5f, floor, 120), new(239.5f, top, 129.5f), Surface.Wall, (-34, 34, floor, 104), (-176, -104, 49, 99), (104, 176, 49, 99));
            Panel(b, new(-239.5f, floor, -169.5f), new(239.5f, top, -160), Surface.Wall, (-164, -96, floor, 104));
            Panel(b, new(-239.5f, floor, -160), new(-230, top, 120), Surface.Wall);
            Panel(b, new(230, floor, -160), new(239.5f, top, 120), Surface.Wall, (-92, -16, floor, 104));
            Panel(b, new(40, floor, -160), new(48, top, 120), Surface.Wall, (16, 96, floor, 104));
            // The garage.
            b.Trim(new(242, 0, -163), new(417, 1, 88), Surface.Concrete, Surface.Concrete);
            b.Box(new(240, 100, -163), new(417, 104, 85), Surface.Planks, Surface.Roof, false);
            Panel(b, new(239.5f, 0, -163.5f), new(254, 100, 85.5f), Surface.Planks, (-92, -16, floor, 100));
            Panel(b, new(408, 0, -163.5f), new(417.5f, 100, 85.5f), Surface.Planks);
            Panel(b, new(254, 0, -163.5f), new(408, 100, -154), Surface.Planks, (296, 364, 0, 94));
            Panel(b, new(254, 0, 77), new(408, 100, 85.5f), Surface.Planks, (264, 396, 0, 84));
            b.Solid(new(-172, 0, -210), new(-88, 10, -169));
            b.Crate(385, 0, 130, 40);
            b.Model("Tyres", new(278, 0, 50), 20, 0.8f);

            b.Thing("Sofa", new(-206, floor, -30), new(92, 38, 38), 90);
            b.Thing("Television", new(18, floor, -70), new(42, 38, 22), 270);
            b.Thing("FloorLamp", new(-205, floor, 84), new(12, 62, 12));
            b.Light(new(-190, 86, 70), 0.6f);
            b.Strip(new(140, top, 0));
            b.Model("Kitchen", new(139, floor, -160));
            b.Solid(new(74, floor, -160), new(204, floor + 36, -134));
            b.Solid(new(102, floor + 62, -160), new(204, floor + 88, -146));
            b.Thing("Fridge", new(214, floor, 100), new(30, 62, 28), 180);
            b.Thing("Dining", new(150, floor, 50), new(64, 30, 38));
            foreach (var s in new[] { -1, 1 }) b.Model("Chair", new(150 + s * 44, floor, 50), -90 * s);
            if (!his)
            {
                b.Model("FrontDoor", new(-31, floor, 124), 100);
                b.Model("Telephone", new(150, floor + 29, 50), 200);
                return;
            }
            // Hasn't unpacked. Hasn't had time.
            b.Crate(-60, floor, 130, 48);
            b.Crate(-205, floor, 130, 40);
            b.Crate(-150, floor, 138, 34);
            b.Model("Parcel", new(-60, floor + 48, -130), 15);
            b.Model("PosterMan", new(-229, 74, 40), 90, 0.7f);
            b.Trim(new(-118, 88, -160), new(-2, 104, -158), Surface.Planks, Surface.Planks);
            b.Words("HOME SWEET HOME", new(-60, 96, -158), Vector3.forward, 9, new(0.95f, 0.88f, 0.7f));
        }

        /// Inside a tall one: one room down, stairs along the back, a bedroom, and a door on to the porch roof. It fits homes.tall.
        static void Tall(LevelBuilder b)
        {
            const float floor = 12, up = 128, top = 230, foot = -62, head = 130;
            b.Box(new(-199, 0, -169), new(199, floor, 109), Surface.Concrete, Surface.Planks, false);
            b.Box(new(-199, top, -169), new(199, top + 6, 109), Surface.Ceiling, Surface.Roof, false);
            b.Box(new(-199, up - 10, -92), new(199, up, 109), Surface.Ceiling, Surface.Carpet, false);
            b.Box(new(-199, up - 10, -169), new(foot, up, -92), Surface.Ceiling, Surface.Carpet, false);
            b.Box(new(head, up - 10, -169), new(199, up, -92), Surface.Ceiling, Surface.Carpet, false);
            Panel(b, new(-199.5f, floor, 100), new(199.5f, up, 109.5f), Surface.Wall, (-34, 34, floor, 104), (91, 153, 45, 99));
            Panel(b, new(-199.5f, up, 100), new(199.5f, top, 109.5f), Surface.Wall, (-34, 34, up, 216));
            Panel(b, new(-199.5f, floor, -169.5f), new(199.5f, top, -160), Surface.Wall, (-154, -86, floor, 104));
            foreach (var s in new[] { -1, 1 }) b.Box(new(s * 199.5f, floor, -160), new(s * 190, top, 100), Surface.Wall, Surface.Wall, false);
            for (var k = 0; k < 8; k++) b.Box(new(foot + 24 * k, floor, -160), new(k < 7 ? foot + 24 * (k + 1) : 190, floor + 14.5f * (k + 1), -92), Surface.Planks, Surface.Carpet, false);
            b.Box(new(foot, up, -92), new(head, up + 32, -88), Surface.Planks, Surface.Planks, false);
            b.Solid(new(-172, 0, -210), new(-88, 10, -169));

            b.Thing("Sofa", new(168, floor, -30), new(92, 38, 38), 270);
            b.Thing("Television", new(70, floor, -76), new(42, 38, 22), 0);
            b.Model("Kitchen", new(-190, floor, 20), 90);
            b.Solid(new(-190, floor, -45), new(-164, floor + 36, 85));
            b.Solid(new(-190, floor + 62, -45), new(-176, floor + 88, 57));
            b.Thing("Dining", new(-80, floor, 20), new(38, 30, 64), 90);
            b.Model("FrontDoor", new(-31, floor, 104), 100);
            b.Strip(new(-60, up - 10, 10));
            b.Thing("Bed", new(-130, up, -110), new(42, 22, 82));
            b.Thing("Nightstand", new(-90, up, -144), new(32, 32, 26));
            b.Thing("Bookcase", new(188, up, 20), new(120, 118, 14), 270);
            b.Thing("FloorLamp", new(-170, up, 76), new(12, 62, 12));
            b.Light(new(-150, up + 62, 60), 0.7f);
        }

        /// What's left of the park round the edges of everything else.
        static void Park(LevelBuilder b)
        {
            foreach (var (x, z, size) in new[] { (-900, 520, 1), (-620, 900, 1.2f), (-1080, 1350, 0.9f), (-760, 1800, 1.1f), (-1120, 2300, 1), (-700, 2750, 1.2f), (-980, 3250, 0.9f), (-820, 3900, 1), (820, 480, 1.1f), (1120, 950, 0.9f), (640, 1420, 1.2f), (1060, 1750, 1), (760, 2250, 1.1f), (1130, 2650, 0.9f), (780, 3150, 1), (420, 420, 1) }) b.Pine(x, -z, size, x);
            foreach (var (x, z, yaw) in new[] { (-560, 1200, 90), (560, 900, 270), (-1180, 1900, 90), (1180, 2200, 270), (-600, 2200, 270), (640, 2900, 90) }) b.Thing("Bench", new(x, 0, z), new(70, 20, 24), yaw);
            b.Trim(new(-40, 0, 270), new(40, 1.2f, 740), Surface.Concrete, Surface.Paving);
            b.Trim(new(-620, 0, 3180), new(-480, 1.2f, 4130), Surface.Concrete, Surface.Paving);
            b.Trim(new(480, 0, 1260), new(560, 1.2f, 3560), Surface.Concrete, Surface.Paving);
        }

        /// The association's office: a hall for being told things in, and the files. And round the side of it, its treasurer.
        static void Office(LevelBuilder b)
        {
            const float floor = 4, high = 150;
            b.Room(-484, 150, floor, high, -3576, -4064, Surface.Planks, Surface.Brick, Surface.Ceiling, new('n', -180, 140, 116), new('f', -180, 140, 116), new('e', -3820));
            b.Room(166, 484, floor, high, -3576, -4064, Surface.Carpet, Surface.Brick, Surface.Ceiling, new('w', -3820), new('e', -3950));
            b.Box(new(-520, 170, 3540), new(520, 186, 4100), Surface.Concrete, Surface.Roof, false);
            b.Words("HOMEOWNERS ASSOCIATION", new(200, 146, 3560), Vector3.back, 26, new(0.85f, 0.78f, 0.6f));
            b.Words("HOMEOWNERS ASSOCIATION", new(200, 146, 4080), Vector3.forward, 26, new(0.85f, 0.78f, 0.6f));
            foreach (var x in new[] { -400, 40, 260, 400 })
            {
                b.Picture("WindowLit", new(x, 84, 3560), Vector3.back, 52);
                b.Picture("WindowLit", new(x, 84, 4080), Vector3.forward, 52);
            }
            // The bylaws, which everybody knows by heart.
            b.Words("BYLAWS\n1. NO BALL GAMES\n2. NO SHEDS\n3. TWO FLAMINGOS\n4. NO SHOOTING, EXCEPT FROM WINDOWS\n5. SEE 4\n9. NO DEAD", new(-484, 92, 3820), Vector3.right, 9, new(0.85f, 0.78f, 0.6f));
            b.Thing("Lectern", new(90, floor, 3900), new(28, 46, 24), 270);
            b.Thing("FlipChart", new(100, floor, 3980), new(34, 66, 30), 270);
            for (var row = 0; row < 3; row++)
                for (var k = 0; k < 4; k++) b.Model("Chair", new(-40 - 70 * row, floor, 3860 + 46 * k), 90);
            b.Strip(new(-180, floor + high, 3700));
            b.Strip(new(-180, floor + high, 3940));
            b.Strip(new(325, floor + high, 3820));
            b.Thing("OfficeDesk", new(300, floor, 3680), new(70, 32, 34), 0);
            b.Thing("OfficeChair", new(300, floor, 3640), new(20, 40, 20), 0);
            for (var k = 0; k < 4; k++) b.Thing("Cabinet", new(468, floor, 3760 + 24 * k), new(22, 54, 28), 270);
            b.Thing("OfficePlant", new(190, floor, 4040), new(24, 50, 24));

            // He's on it.
            b.Trim(new(500, 0, 3620), new(1010, 1, 4080), Surface.Concrete, Surface.Paving);
            b.Model("Buffet", new(900, 0, 3740), 90);
            b.Solid(new(884, 0, 3690), new(916, 31, 3790));
            b.Thing("Barrel", new(880, 0, 3960), new(30, 46, 30), 70);
            b.Light(new(880, 66, 3960), 0.6f);
            foreach (var (x, z, yaw) in new[] { (700, 3730, 120), (690, 3930, 70), (760, 4030, 20), (800, 3660, 160) }) b.Model("Chair", new(x, 1, z), yaw);
            foreach (var (x, z) in new[] { (980, 3640), (1000, 4060) }) b.Model("Flamingo", new(x, 0, z), x);
        }

        // ---- drawn where they used to be, -Z ahead, and moved over ----

        /// Drained, and dug in.
        static void Pool(LevelBuilder b)
        {
            const float deep = -120;
            // The pool: drained, because of what was in it, and since then dug in by the association. Deeper as you go.
            b.Box(V(-1300, deep, -8100), V(-450, -36, -8400), Surface.Cabin, Surface.Paving, false);
            b.Box(V(-1300, -36, -8100), V(-450, -18, -8134), Surface.Cabin, Surface.Paving, false);
            b.Slope(V(-875, deep, -8900), V(-875, -36, -8400), 850, Surface.Paving);
            b.Trim(V(-1300, deep, -8860), V(-450, deep + 1, -9500), Surface.Paving, Surface.Paving);
            for (var x = -1190; x <= -560; x += 126) b.Trim(V(x - 7, deep, -8920), V(x + 7, deep + 1.6f, -9440), Surface.Asphalt, Surface.Asphalt);
            foreach (var (x0, x1, z0, z1) in new[] { (-1390, -360, -8030, -8100), (-1390, -360, -9500, -9580), (-1390, -1300, -8100, -9500), (-450, -360, -8100, -9500) })
            {
                b.Trim(V(x0, 0, z0), V(x1, 1.4f, z1), Surface.Concrete, Surface.Paving);
            }
            foreach (var (x0, x1, z0, z1) in new[] { (-1306, -444, -8094, -8106), (-1306, -444, -9494, -9506), (-1306, -1294, -8100, -9500), (-456, -444, -8100, -9500) }) b.Trim(V(x0, -8, z0), V(x1, 5, z1), Surface.Concrete, Surface.Concrete);
            foreach (var (x, z, yaw) in new[] { (-960, -8960, 180), (-760, -8960, 180), (-1090, -9240, 200), (-560, -9000, 160) })
            {
                b.Model("Barricade", V(x, deep, z), yaw);
                b.Solid(V(x - 78, deep, z + 10), V(x + 78, deep + 52, z - 10), true);
            }
            foreach (var (x, z, size) in new[] { (-1230, -9430, 64), (-1160, -9440, 48), (-520, -9440, 64), (-700, -9180, 64), (-900, -9330, 48) }) b.Crate(x, deep, z, size);
            b.Model("Buffet", V(-880, deep, -9455), 180);
            b.Solid(V(-930, deep, -9440), V(-830, deep + 31, -9470));
            // Diving boards, with somebody's last length still going on under them.
            foreach (var (x, board) in new[] { (-1050, 150), (-720, 64) })
            {
                foreach (var s in new[] { -1, 1 }) b.Box(V(x + s * 26 - 4, 0, -9530), V(x + s * 26 + 4, board + 40, -9538), Surface.Plates);
                b.Box(V(x - 26, board - 6, -9380), V(x + 26, board, -9570), Surface.Planks, Surface.Concrete, false);
                b.StepsUp(x - 26, x + 26, -9570, board, -1);
            }
            b.Model("Lifebuoy", V(-1296, 60, -9000), 90);
            b.Box(V(-1306, 0, -8980), V(-1298, 90, -9020), Surface.Planks);
            foreach (var (x, z, yaw) in new[] { (-1345, -8400, 80), (-1345, -8480, 100), (-1345, -8700, 85), (-400, -8300, 280), (-400, -8560, 260), (-400, -9200, 275), (-1345, -9300, 90) }) b.Model("Chair", V(x, 1, z), yaw);
            foreach (var (x, z) in new[] { (-1100, -8200), (-1020, -8230), (-650, -8210), (-1240, -9100) }) b.Model("Flamingo", V(x, z > -8400 ? -36 : deep, z), x % 7 * 50);
            b.Lamp(-1380, -8300, 250);
            b.Lamp(-380, -9000, 250);
            b.Hang(V(-875, 190, -9560));
        }

        /// The silver band's last.
        static void Concert(LevelBuilder b, System.Random random)
        {
            const float stage = -8800;
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            b.Trim(V(600, 0, stage + 260), V(1100, 1, stage - 260), Surface.Concrete, Surface.Paving);
            b.Model("Bandstand", V(850, 0, stage), 90);
            // Its floor is eight-sided: two boxes and what's left of the corners.
            b.Solid(V(850 - 163, 0, stage + 70), V(850 + 163, 42, stage - 70));
            b.Solid(V(850 - 70, 0, stage + 163), V(850 + 70, 42, stage - 163));
            b.Solid(V(850 - 118, 0, stage + 118), V(850 + 118, 42, stage - 118));
            for (var k = 0; k < 3; k++) b.Solid(V(850 - 184 - 15 * k, 0, stage + 42), V(850 - 160, 33 - 11 * k, stage - 42));
            for (var k = 0; k < 8; k++)
            {
                var a = (22.5f + 45 * k) * Mathf.Deg2Rad;
                float x = 850 + Mathf.Sin(a) * 160, z = stage + Mathf.Cos(a) * 160;
                b.Solid(V(x - 5, 42, z + 5), V(x + 5, 180, z - 5));
            }
            b.Solid(V(850 - 185, 184, stage + 80), V(850 + 185, 214, stage - 80));
            b.Solid(V(850 - 80, 184, stage + 185), V(850 + 80, 214, stage - 185));
            b.Solid(V(850 - 90, 214, stage + 90), V(850 + 90, 262, stage - 90));
            b.Hang(V(850, 180, stage));
            for (var row = 0; row < 4; row++)
                for (var k = -4; k <= 4; k++)
                    if (k != 0 && random.NextDouble() > 0.2) b.Model("Chair", V(560 - 58 * row + Some(-5, 5), 1, stage + 44 * k + Some(-6, 6)), 90 + Some(-14, 14));
        }

        /// The supermarket, and the rest of the shops.
        static void Parade(LevelBuilder b)
        {
            const float road = 190;
            // The parade. First the supermarket: glass gone, lights on, still open.
            const float near = -10050, far = -11050, front = 430, rear = 1330, high = 200;
            b.Trim(V(road + 80, 0, near + 100), V(front, 1.2f, -12500), Surface.Concrete, Surface.Paving);
            b.Trim(V(front, 0, near), V(rear, 1, far), Surface.Concrete, Surface.Paving);
            b.Box(V(front, 0, near), V(rear, high, near - 16), Surface.Brick, Surface.Concrete);
            b.Box(V(front, 0, far + 16), V(rear, high, far), Surface.Brick, Surface.Concrete);
            b.Box(V(rear - 16, 0, near), V(rear, high, -10780), Surface.Brick, Surface.Concrete);
            b.Box(V(rear - 16, 0, -10880), V(rear, high, far), Surface.Brick, Surface.Concrete);
            b.Box(V(rear - 16, 112, -10780), V(rear, high, -10880), Surface.Brick, Surface.Concrete, false);
            b.Box(V(front, 136, near), V(front + 16, high, far), Surface.Brick, Surface.Concrete, false);
            for (var k = 0; k < 5; k++)
            {
                float z = near - 200 * k;
                b.Box(V(front - 2, 0, z), V(front + 18, 136, z - 14), Surface.Brick, Surface.Concrete);
                if (k is 1 or 3) continue; // the doors
                b.Box(V(front, 0, z), V(front + 16, 30, z - 200), Surface.Brick, Surface.Concrete);
                b.Trim(V(front + 6, 30, z - 104), V(front + 10, 136, z - 108), Surface.Plates, Surface.Plates);
            }
            b.Box(V(front - 30, high, near + 14), V(rear + 14, high + 16, far - 14), Surface.Concrete, Surface.Roof, false);
            b.Trim(V(front - 120, 150, near), V(front, 156, far), Surface.Plates, Surface.Plates); // an awning
            for (var z = near - 20; z > far; z -= 240) b.Trim(V(front - 116, 0, z), V(front - 110, 150, z - 6), Surface.Plates, Surface.Plates);
            b.Model("SignMart", V(front - 32, 262, (near + far) / 2), -90);
            for (var k = 0; k < 5; k++)
                foreach (var x in new[] { 740, 1090 }) b.Thing("Shelf", V(x, 1, near - 230 - 165 * k), new(240, 84, 38), k % 2 * 180);
            foreach (var z in new[] { near - 170, near - 500, near - 830 }) foreach (var x in new[] { 560, 915 }) b.Hang(V(x, high - 4, z));
            foreach (var z in new[] { -10160, -10480, -10640, -10940 }) // the tills
            {
                b.Box(V(530, 0, z + 14), V(610, 36, z - 14), Surface.Plates, Surface.Planks);
                b.Box(V(590, 36, z + 10), V(608, 52, z - 10), Surface.Hazard, Surface.Plates);
            }
            foreach (var (x, z, yaw) in new[] { (500, -10560, 20), (380, -10200, 70), (-520, -10420, 40), (-900, -11240, 110) }) b.Model("Cart", V(x, 1, z), yaw, 0.6f);

            // The rest of the row, shut for good, with a storeroom off the lane behind that nobody locked.
            b.Box(V(front, 0, far), V(1160, 270, -12250), Surface.Brick, Surface.Roof);
            b.Box(V(1160, 0, far), V(rear, 270, -11290), Surface.Brick, Surface.Roof);
            b.Box(V(1160, 0, -11430), V(rear, 270, -12250), Surface.Brick, Surface.Roof);
            b.Box(V(1160, 112, -11290), V(rear, 270, -11430), Surface.Brick, Surface.Roof, false);
            b.Box(V(rear - 12, 0, -11290), V(rear, 112, -11326), Surface.Brick, Surface.Roof);
            b.Box(V(rear - 12, 0, -11394), V(rear, 112, -11430), Surface.Brick, Surface.Roof);
            b.Trim(V(1160, 0, -11290), V(rear, 1, -11430), Surface.Concrete, Surface.Concrete);
            b.Crate(1190, 1, -11408, 40);
            b.Crate(1186, 1, -11316, 48);
            b.Model("Parcel", V(1186, 49, -11316), 90);
            b.Trim(V(front - 8, 258, far), V(rear + 8, 276, -12258), Surface.Concrete, Surface.Roof);
            for (var k = 0; k < 4; k++)
            {
                var z = far - 150 - 300 * k;
                b.Picture(k % 2 == 0 ? "Shutter" : "SignPawn", V(front, k % 2 == 0 ? 76 : 180, z), Vector3.left, k % 2 == 0 ? 190 : 170);
                if (k % 2 == 1) b.Picture("Door", V(front, 62, z), Vector3.left, 66);
                b.Picture(k == 0 ? "SignMeat" : k == 2 ? "SignBar" : "WindowLit", V(front, k % 2 == 0 ? 190 : 84, z + (k % 2 == 0 ? 0 : 90)), Vector3.left, k % 2 == 0 ? 170 : 52);
            }
            b.Thing("Dumpster", V(1420, 0, -11100), new(90, 80, 160), 0);
            b.Thing("Dumpster", V(1430, 0, -11900), new(90, 80, 160), 180);
            b.Hang(V(1370, 170, -11360));
            b.Trim(V(rear, 168, -11359), V(1374, 174, -11361), Surface.Plates, Surface.Plates);
            b.Lamp(310, -10250, 250);
            b.Lamp(310, -11600, 250);
        }

        /// Nobody's ever bought it.
        static void ShowHome(LevelBuilder b)
        {
            // The show home, its front wall left off so you can see how happy they are.
            b.Box(V(-1100, 0, -11800), V(-560, 8, -12320), Surface.Concrete, Surface.Planks);
            b.Box(V(-1100, 8, -11800), V(-1084, 150, -12320), Surface.Planks, Surface.Planks);
            foreach (var z in new[] { -11800, -12304 }) b.Box(V(-1084, 8, z), V(-560, 150, z - 16), Surface.Planks, Surface.Planks);
            b.Box(V(-840, 8, -11816), V(-828, 150, -11980), Surface.Planks, Surface.Planks);
            b.Box(V(-1110, 150, -11780), V(-540, 164, -12340), Surface.Planks, Surface.Roof, false);
            b.Slope(V(-545, 160, -12060), V(-830, 290, -12060), 590, Surface.Roof);
            b.Slope(V(-1115, 160, -12060), V(-830, 290, -12060), 590, Surface.Roof);
            foreach (var z in new[] { -11770, -12334 })
                for (var k = 0; k < 8; k++) // its gables
                    b.Trim(V(-830 - 285 * (1 - (k + 1) / 9f), 160 + 14 * k, z), V(-830 + 285 * (1 - (k + 1) / 9f), 174 + 14 * k, z - 10), Surface.Planks, Surface.Planks);
            foreach (var z in new[] { -11900, -12220 }) b.Picture("WindowLit", V(-1084, 84, z), Vector3.right, 60);
            b.Hang(V(-820, 148, -12140));
            b.Box(V(-880, 36, -12080), V(-760, 40, -12200), Surface.Planks, Surface.Concrete, false);
            foreach (var x in new[] { -872, -768 }) foreach (var z in new[] { -12090, -12190 }) b.Trim(V(x - 3, 8, z + 3), V(x + 3, 36, z - 3), Surface.Planks, Surface.Planks);
            // Mother, father and two children, or near enough: they came in a crate.
            foreach (var (x, z, yaw, size) in new[] { (-910, -12140, 90, 0.82f), (-820, -12050, 0, 0.8f), (-820, -12232, 180, 0.6f), (-880, -12232, 180, 0.52f) })
            {
                b.Model("Chair", V(x, 8, z), yaw);
                b.Family(V(x, 8, z), yaw, size);
            }
        }

        /// Mr Stubbs's.
        static void Bunker(LevelBuilder b)
        {
            const float Lot4 = -4740, dug = -110;
            // Somebody was ready for the end of the world, and has asked not to be disturbed until it's over.
            b.Slope(V(-1365, dug, Lot4 - 20), V(-1365, 0, Lot4 + 170), 110, Surface.Concrete);
            b.Box(V(-1310, 0, Lot4 + 180), V(-1290, 26, Lot4 - 30), Surface.Concrete);
            b.Box(V(-1420, 0, Lot4 - 20), V(-1290, 26, Lot4 - 40), Surface.Concrete);
            b.Box(V(-1310, 26, Lot4 + 100), V(-1296, 126, Lot4), Surface.Plates); // the hatch, thrown open
            for (var k = 0; k < 3; k++) b.Box(V(-1420, dug + 26 + 28 * k, Lot4 - 200), V(-1215, dug + 30 + 28 * k, Lot4 - 230), Surface.Planks, Surface.Planks, false);
            foreach (var (x, y, size) in new[] { (-1395, 0, 24), (-1350, 0, 24), (-1300, 0, 22), (-1370, 28, 24), (-1250, 28, 24), (-1330, 56, 22), (-1280, 56, 22) }) b.Model("Crate", V(x, dug + y + 2, Lot4 - 214), x % 4 * 90, size / 64f);
            b.Model("Chair", V(-1225, dug, Lot4 - 90), 250);
            b.Model("Jars", V(-1240, dug, Lot4 - 130), 40);
        }
    }
}
