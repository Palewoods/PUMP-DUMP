using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The forest the company hires for its retreats, all the way round the altar you woke up on. The car park's straight
    /// ahead and its gate shuts behind Tom Morrow. What opens it again is round the edge: the camp to the west, over a ravine;
    /// the quarry, down behind you; the retreat to the east. Everything here but what's moved over whole is where it is: x
    /// across, z ahead. What happens is in Departure.
    public static class Woods
    {
        const float Edge = 4300, South = -4400, North = 5300, Fence = 3340;
        /// The ravine and the quarry's terrace and floor.
        const float Deep = -260, West = -1900, East = -1580, Shelf = -150, Pit = -300, Rim = -6500, Lip = -8300;
        /// How far the camp, the quarry and the retreat are from where they're drawn.
        static readonly Vector3 Camp = new(-3000, 0, -3150), Quarry = new(0, 0, -10300), Retreat = new(3100, 0, -9000);
        /// Where you'd be if you were past the gate, where yours is parked, and the big wooden man.
        public static readonly Vector3 Road = new(0, 0, 3640), Yours = new(228, 0, 2760), Man = new(3100, 0, 900);

        public static readonly Lock[] Needs =
        {
            new()
            {
                piece = Piece.Hand, whose = "THE CATERER", hint = "HE HAS A CABIN PAST THE CAMP, WEST OF HERE. YOU CAN SMELL IT", dead = "THE GENERATOR'S IN THE QUARRY. YOU CAN HEAR IT NOT RUNNING",
                at = new(-4010, 0, 2250), gate = new(0, 0, Fence + 7), wide = 240, high = 130, power = new(150, Pit, -2580),
                ambush = new[] { (8, new Vector3(-3710, 0, 2470)), (8, new(-3710, 0, 2030)), (8, new(-3630, 0, 2250)), (9, new(-3950, 0, 2560)), (8, new(-3950, 0, 1940)), (9, new(-3480, 0, 2230)) },
            },
            new()
            {
                piece = Piece.Power, whose = "POWER", at = new(150, Pit, -2580),
                ambush = new[] { (8, new Vector3(-700, Shelf, -2700)), (9, new(700, Shelf, -3300)), (8, new(-60, Pit, -2480)), (8, new(150, Pit, -3560)), (9, new(400, Shelf, -2100)), (8, new(-540, Pit, -2260)) },
            },
            new()
            {
                piece = Piece.Keys, whose = "SOMEBODY'S CAR KEYS", at = new(3100, 0, 1190),
                ambush = new[] { (8, new Vector3(2460, 0, 900)), (8, new(3740, 0, 900)), (9, new(2460, 0, 1500)), (8, new(3740, 0, 1500)), (9, new(3100, 0, 1900)), (8, new(2900, 0, 380)) },
            },
        };

        public static readonly Clue Receipt = new()
        {
            at = new(0, 42, -150), title = "ON THE ALTAR: A RECEIPT", words = "ONE (1) LESTER DAY, DELIVERED. PAID FOR WITH A FAVOUR, TO SOMEBODY ON HANDSHAKE CLOSE, MORROW HEIGHTS",
        };
        public static readonly Clue[] Clues =
        {
            Receipt,
            new() { at = new(-128, 60, 372), title = "TONIGHT'S AGENDA", words = "7:00 SACRIFICE. 7:15 COFFEE. 8:00 TRUST FALLS. 9:00 MR. MORROW LEAVES, AND THE GATE IS SHUT. 10:00 BONFIRE. NOBODY GOES HOME BEFORE THE BONFIRE" },
            new() { at = new(3100, 50, 1250), title = "A BOWL OF KEYS", words = "KEYS IN THE BOWL, PLEASE. YOU'LL GET THEM BACK WHEN YOU HIT YOUR TARGETS" },
            new() { at = new(150, Pit + 50, -2626), title = "ON THE GENERATOR", words = "RUNS THE GATE, THE LIGHTS AND THE COFFEE. DO NOT TURN OFF THE COFFEE" },
            new() { at = new(-2730, 40, -1380), title = "EMPLOYEE OF THE MONTH", words = "THIS ONE SAYS L. DAY (TEMP). THEY DUG IT FOR TUESDAY AND NOBODY GOT ROUND TO IT" },
            new() { at = new(1770, 90, 3100), title = "TRUST FALL", words = "FALLERS THIS YEAR: 31. CATCHERS THIS YEAR: 0" },
        };

        /// Whoever's left, once they've lit him.
        static readonly (int look, Vector3 at)[] Late =
        {
            (8, new(-430, 0, 2560)), (9, new(330, 0, 3240)), (8, new(-140, 0, 2560)), (8, new(140, 0, 2990)), (9, new(-430, 0, 3240)), (8, new(-900, 0, 2860)), (8, new(900, 0, 3000)), (9, new(0, 0, 3220)),
        };
        static readonly (int look, Vector3 at)[] People =
        {
            // Round the altar: the opening has them where it wants them.
            (8, V(-52, 0, 182)), (9, V(54, 0, 174)), (8, V(57, 0, 122)), (9, V(-58, 0, 128)), (9, V(-120, 0, 40)), (8, V(128, 0, 46)), (9, V(262, 0, -60)), (8, V(-160, 0, -150)), (9, V(150, 0, -330)),
            // On the way to the cars, and seeing him off.
            (8, new(-40, 0, 1000)), (9, new(110, 0, 1450)), (8, new(60, 0, 1900)), (8, new(-230, 0, 2700)), (9, new(200, 0, 3020)), (8, new(130, 0, 2710)),
            // West: the ravine, and the camp, one of them on top of it.
            (9, new(-1000, 0, 2760)), (8, new(-2120, 0, 2420)), (8, new(-3200, 0, 1350)), (9, new(-2740, 0, 1650)), (8, new(-3020, 0, 2100)), (9, new(-3430, 102, 1850)), (8, new(-2850, 0, 1800)),
            // South, past the employees of the month.
            (8, new(-3180, 0, 300)), (9, new(-2960, 0, -700)), (8, new(-2690, 0, -1260)), (9, new(-2900, 0, -1700)), (8, new(-2350, 0, -2300)), (9, new(-1500, 0, -3560)), (8, new(-860, 0, -4080)),
            // The quarry: along the terrace, and among the stones.
            (8, new(-720, Shelf, -3150)), (9, new(-720, Shelf, -2400)), (8, new(720, Shelf, -3050)), (8, new(200, Pit, -3150)), (9, new(-60, Pit, -2740)), (8, new(330, Pit, -2600)), (8, new(-380, Pit, -2400)), (9, new(120, Pit, -2350)),
            // Between there and the clearing, and east.
            (8, new(800, 0, -1300)), (9, new(450, 0, -950)), (8, new(1700, 0, -1450)), (9, new(2600, 0, -1000)),
            // The retreat.
            (8, new(2480, 0, 300)), (9, new(3720, 0, 300)), (9, new(2980, 0, 560)), (8, new(3250, 0, 620)), (8, new(2800, 0, 900)), (8, new(3420, 0, 950)), (9, new(2480, 0, 1560)), (8, new(3660, 0, 1440)), (8, new(3000, 0, 1400)), (9, new(3230, 0, 1500)),
            // And falling about in front of the tower.
            (8, new(2880, 0, 2300)), (9, new(1950, 0, 2980)), (8, new(1500, 0, 2930)), (9, new(1770, 150, 3170)),
        };
        /// Which of them those are who wait for the bonfire.
        public static (int from, int to) Last => (People.Length, People.Length + Late.Length);

        /// Trodden, and lit by somebody with a lot of torches.
        static readonly Vector2[][] Paths =
        {
            new Vector2[] { new(0, 360), new(-50, 800), new(110, 1350), new(70, 1900), new(0, 2540) },
            new Vector2[] { new(-540, 2880), new(-1050, 2760), new(-1500, 2500), new(-1990, 2500), new(-2450, 2250), new(-3000, 1900) },
            new Vector2[] { new(-3080, 1980), new(-3300, 2190), new(-3560, 2250), new(-3800, 2250) },
            new Vector2[] { new(-3000, 1500), new(-3150, 900), new(-3200, 200), new(-2900, -700), new(-2600, -1500), new(-2350, -2300), new(-1750, -3250), new(-1350, -3900), new(-760, -4080), new(-720, -3800) },
            new Vector2[] { new(720, -2010), new(820, -1600), new(760, -1250), new(400, -900), new(150, -430), new(120, -260) },
            new Vector2[] { new(790, -1400), new(1600, -1500), new(2450, -1150), new(2950, -500), new(3100, 240) },
            new Vector2[] { new(3100, 1900), new(2850, 2400), new(2200, 2850), new(1200, 2950), new(540, 2900) },
        };

        /// All along them, every `step`: where, which way they're going, and how many that makes.
        static IEnumerable<(Vector2 at, Vector2 way, int k)> Along(Vector2[] path, float step)
        {
            var k = 0;
            var left = 0f;
            for (var i = 1; i < path.Length; i++)
            {
                var way = (path[i] - path[i - 1]).normalized;
                var far = Vector2.Distance(path[i], path[i - 1]);
                for (; left < far; left += step) yield return (path[i - 1] + way * left, way, k++);
                left -= far;
            }
        }

        static float Off(Vector2 at, Vector2[] path)
        {
            var least = float.PositiveInfinity;
            for (var i = 1; i < path.Length; i++)
            {
                var along = path[i] - path[i - 1];
                least = Mathf.Min(least, Vector2.Distance(at, path[i - 1] + along * Mathf.Clamp01(Vector2.Dot(at - path[i - 1], along) / along.sqrMagnitude)));
            }
            return least;
        }

        static readonly Mood Night = new()
        {
            fog = new(0.06f, 0.085f, 0.12f), top = new(0.012f, 0.018f, 0.045f), cloud = new(0.12f, 0.16f, 0.25f), sun = new(0.55f, 0.7f, 1), sunPower = 1.1f, sunWay = V(-0.45f, -0.9f, 0.4f),
            sky = new(0.17f, 0.22f, 0.34f), ground = new(0.09f, 0.09f, 0.08f), lamp = new(1, 0.62f, 0.3f), lampPower = 3, hands = new(0.95f, 0.9f, 0.85f), wet = 0.4f, stars = 1,
        };
        /// By the light of sixty feet of Tom Morrow.
        public static readonly Mood Bonfire = new()
        {
            fog = new(0.17f, 0.085f, 0.06f), top = new(0.03f, 0.016f, 0.03f), cloud = new(0.42f, 0.19f, 0.1f), sun = new(1, 0.62f, 0.42f), sunPower = 1.1f, sunWay = V(-0.45f, -0.9f, 0.4f),
            sky = new(0.3f, 0.2f, 0.2f), ground = new(0.12f, 0.08f, 0.06f), lamp = new(1, 0.62f, 0.3f), lampPower = 3, hands = new(1, 0.88f, 0.78f), wet = 0.4f, stars = 0.3f,
        };

        public static Level Level() => new()
        {
            name = "THE FOREST", air = "Night", toll = "STAFF LET GO", errand = Departure.Begin, blurb = "You've been dead since last week. It didn't take. Everybody from head office is about to regret the catering.",
            spawn = V(0, 1, 78), exit = Yours, way = null, leave = "HANDSHAKE CLOSE, THEN. TAKE THE OCHRE ONE", done = "YOU BORROWED A CAR",
            stops = new Vector3[]
            {
                new(0, 1, 760), new(90, 1, 1620), new(0, 1, 2680), new(-2080, 1, 2480), new(-2960, 1, 1560), new(-3180, 1, 60), new(-2620, 1, -1420), new(-760, 1, -4060), new(-700, Shelf + 2, -2700),
                new(790, 1, -1700), new(3060, 1, 60), new(2980, 1, 2150), new(1300, 1, 2940),
            },
            hunters = People.Concat(Late).Select(p => p.at).ToArray(), looks = People.Concat(Late).Select(p => p.look).ToArray(),
            // In a hole in the ravine's wall, and an old working in the quarry's.
            hearts = new Vector3[] { new(-1530, Deep, 660), new(-330, Pit, -1870) },
            locks = Needs, mood = Night, build = Build,
        };

        static void Build(LevelBuilder b)
        {
            var random = new System.Random(13);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());

            b.Ground(new(-Edge - 900, Pit - 40, South - 700), new(Edge + 900, 0, North + 700), Surface.Dirt, Surface.Grass,
                (new(West, Deep, -1000), new(East, 0, 3200)), (new(East, Deep, 600), new(East + 90, Deep + 104, 720)),
                (new(-800, Shelf, -3800), new(800, 0, -2000)), (new(-600, Pit, -3600), new(600, Shelf, -2200)), (new(-385, Pit, -2200), new(-275, Pit + 100, -1800)),
                (new(-2760, -46, -1530), new(-2700, 0, -1420)));
            foreach (var s in new[] { -1, 1 }) b.Solid(new(s * Edge, Pit, South - 50), new(s * (Edge + 50), 1600, North + 50));
            b.Solid(new(-Edge, 0, South), new(Edge, 1600, South - 50));
            b.Solid(new(-Edge, 0, North), new(Edge, 1600, North + 50));
            // Two trees down across the ravine, and a way up each side if you fall in.
            foreach (var (z, size) in new[] { (2500, 1f), (1040, 0.9f) })
            {
                b.Model("Log", new((West + East) / 2, -30 * size, z), 0, size);
                b.Solid(new(West - 90, -30 * size, z - 21 * size), new(East + 90, 20 * size, z + 21 * size));
            }
            b.Slope(new(East - 55, Deep, 1900), new(East - 55, 0, 1340), 110, Surface.Dirt);
            b.Slope(new(West + 55, Deep, 2700), new(West + 55, 0, 3200), 110, Surface.Dirt);
            b.Slope(new(West + 55, Deep, 200), new(West + 55, 0, -360), 110, Surface.Dirt);

            foreach (var path in Paths)
                foreach (var (at, _, k) in Along(path, 100))
                {
                    if (at.x > West - 90 && at.x < East + 90 && at.y > -1000) continue;
                    var wide = 78 + 12 * Mathf.Sin(k * 0.8f);
                    b.Trim(new(at.x - wide, 0, at.y - wide), new(at.x + wide, 0.4f + 0.3f * (k % 3), at.y + wide), Surface.Dirt, Surface.Dirt);
                }

            // Pines, wherever nobody has cleared them.
            bool Clear(float x, float z)
            {
                bool Box(float px, float pz, float wide, float deep) => Mathf.Abs(x - px) < wide && Mathf.Abs(z - pz) < deep;
                bool Round(float px, float pz, float far) => new Vector2(x - px, z - pz).magnitude < far;
                return Round(0, 40, 560) || Round(-3000, 1700, 760) || Box(-3950, 2250, 320, 340) || Box(0, 2900, 700, 520) || Box(0, 4300, 190, 1100) || Mathf.Abs(z - Fence) < 85
                    || Box(0, -2900, 900, 990) || Round(3100, 900, 960) || Box(-1740, 1100, 230, 2170) || Box(1800, 3080, 330, 260) || Round(-2750, -1500, 330) || Paths.Any(path => Off(new(x, z), path) < 170);
            }
            for (var z = South - 420; z < North + 500; z += 255)
                for (var x = -Edge - 420; x < Edge + 500; x += 310)
                {
                    float px = x + Some(-110, 110), pz = z + Some(-100, 100);
                    if (!Clear(px, pz)) b.Pine(px, -pz, Some(0.85f, 1.55f), Some(0, 360));
                }
            // Rocks shouldering up through it, to jump off or hide behind.
            foreach (var (x, z, size) in new[] { (-330, 820, 1.5f), (390, 1180, 1.9f), (-170, 1620, 1.3f), (400, 2020, 2.2f), (-560, -180, 1.6f), (-1120, 2480, 1.7f), (-2300, 2600, 1.5f), (-3480, 620, 2.1f), (-2860, -40, 1.6f), (-3240, -900, 1.8f),
                (-2150, -1900, 1.7f), (-2250, -3100, 2.2f), (-1250, -3500, 1.4f), (1150, -1250, 1.9f), (1900, -1750, 1.5f), (2250, -780, 2.1f), (3340, -420, 1.6f), (2560, 2250, 1.8f), (1150, 2640, 1.4f), (560, -620, 1.7f) })
            {
                Vector3 at = new(x, -8, z);
                b.Model("Boulder", at, Mathf.Abs(x * 7) % 360, size);
                b.Solid(at + new Vector3(-31, 0, -28) * size, at + new Vector3(31, 48, 28) * size);
            }
            foreach (var (x0, z0, x1, z1, count) in new[] { (East, -1900f, Edge, 2450f, 3600), (-Edge, -1000f, West, 3300f, 2100), (-Edge, South, -850, -1000f, 1700), (850, South, Edge, -1900f, 900), (-1500, 2450f, -600, 3300f, 200), (650, 2450f, Edge, 3300f, 900), (-900, -1950f, East + 700, -1000f, 150) })
                b.Tufts(new(x0, 0, z0), new(x1, 0, z1), count, (int)(x0 + z1));
            b.Tufts(new(West, Deep, -1000), new(East, Deep, 3200), 260, 43);

            void Torch(float x, float z, bool light = true, float y = 0)
            {
                b.Model("Torch", new(x, y, z), x * 13);
                b.Solid(new(x - 3, y, z - 3), new(x + 3, y + 84, z + 3));
                if (light) b.Light(new(x, y + 92, z));
            }
            foreach (var (x, z, facing, words) in new[] { (-590, 2985, Vector3.right, "CAMP"), (590, 2985, Vector3.left, "RETREAT"), (210, -470, Vector3.forward, "QUARRY"), (110, 2470, Vector3.forward, "CEREMONY\nQUARRY"), (700, -1160, Vector3.back, "CEREMONY"), (-2860, 1380, Vector3.forward, "QUARRY") })
            {
                b.Box(new(x - 3, 0, z - 3), new(x + 3, 84, z + 3), Surface.Planks);
                var side = Vector3.Cross(Vector3.up, facing) * 40;
                b.Trim(new Vector3(x, 62, z) - side + facing * 3, new Vector3(x, 90, z) + side + facing * 5, Surface.Planks, Surface.Planks);
                b.Words(words, new Vector3(x, 76, z) + facing * 5, facing, words.Contains('\n') ? 9 : 12, new(0.85f, 0.78f, 0.6f));
            }
            foreach (var path in Paths)
                foreach (var (at, way, k) in Along(path, 420))
                {
                    var side = at + new Vector2(way.y, -way.x) * (k % 2 == 0 ? 112 : -112);
                    if (k == 0 || side.x > West - 20 && side.x < East + 20 && side.y > -1000) continue;
                    Torch(side.x, side.y, k % 2 == 1);
                    if (k % 4 == 3) b.Model("Jars", new(side.x, 0, side.y - 24), 70 * k);
                }
            foreach (var z in new[] { -500, 660, 1620, 2950 }) Torch(z == 660 ? East - 40 : West + 130, z, true, Deep); // so you can see your way out of the ravine

            Clearing(b, random, Torch);
            CarPark(b);
            Tents(b, Torch);
            Graves(b);
            b.shift = Quarry;
            Stones(b);
            b.shift = Retreat;
            Bonding(b, random);
            b.shift = Vector3.zero;
            foreach (var (x, z, light) in new[] { (2970, 800, true), (3230, 800, true), (2970, 1010, false), (3230, 1010, true), (2990, 260, false), (3210, 260, true), (2990, 1720, true), (3210, 1720, false) }) Torch(x, z, light);
            Trust(b);
        }

        /// The stones were here first; the chairs are from the conference centre.
        static void Clearing(LevelBuilder b, System.Random random, System.Action<float, float, bool, float> torch)
        {
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            for (var i = 0; i < 9; i++) // trodden by forty pairs of sensible shoes
            {
                var a = i * 40 * Mathf.Deg2Rad;
                Vector2 at = new(Mathf.Sin(a) * 170, Mathf.Cos(a) * 170 + 20);
                b.Trim(V(at.x - 150, 0, at.y + 130), V(at.x + 150, 0.5f + 0.2f * i, at.y - 130), Surface.Dirt, Surface.Dirt);
            }
            b.Model("Altar", Levels.Altar);
            b.Solid(Levels.Altar + new Vector3(-20, 0, -44), Levels.Altar + new Vector3(20, 34, 44));
            b.Trim(Receipt.at + new Vector3(-5, -8, -7), Receipt.at + new Vector3(5, -7.6f, 7), Surface.Concrete, Surface.Concrete);
            for (var i = 0; i < 9; i++)
            {
                if (i == 4) continue; // the way out
                var a = i * 40 * Mathf.Deg2Rad;
                float x = Mathf.Sin(a) * 400, z = Mathf.Cos(a) * 400 + 40, size = 1.5f + 0.35f * Mathf.Sin(i * 2.4f);
                b.Model("Menhir", V(x, -10, z), i * 77, size);
                b.Solid(V(x - 17 * size, -10, z + 13 * size), V(x + 17 * size, 100 * size, z - 13 * size));
            }
            foreach (var (x, z, light) in new[] { (-112, 236, true), (112, 236, false), (-104, 92, false), (104, 92, true), (-300, -220, true), (300, -220, false), (-86, -420, false), (86, -420, true) }) torch(x, -z, light, 0);
            for (var row = 0; row < 4; row++)
                for (var seat = 0; seat < 10; seat++)
                {
                    var x = (seat < 5 ? -1 : 1) * (62 + 31 * (seat % 5));
                    if (random.NextDouble() < 0.12) continue;
                    b.Model("Chair", V(x + Some(-4, 4), 0, -90 - 62 * row + Some(-5, 5)), 180 + Some(-14, 14));
                }
            b.Model("Buffet", V(330, 0, -70), -82);
            b.Solid(V(314, 0, -20), V(346, 31, -120));
            b.Model("Agenda", V(-128, 0, -372), 160);
            foreach (var (x, z) in new[] { (-40, 226), (44, 232), (-66, 70), (70, 66), (-36, -60), (38, -64), (-40, -190), (36, -200), (-46, -330), (48, -340) }) b.Model("Jars", V(x, 0, z), x * 11);
        }

        /// Where they left the cars, and the only way out of here that isn't on foot.
        static void CarPark(LevelBuilder b)
        {
            var pale = new Color(0.85f, 0.78f, 0.6f);
            b.Trim(new(-560, 0, 2500), new(560, 1.6f, Fence), Surface.Asphalt, Surface.Asphalt);
            b.Trim(new(-130, 0, Fence), new(130, 1.5f, North + 500), Surface.Asphalt, Surface.Asphalt);
            b.Barrier(-Fence, -Edge, Edge, Needs[0], 170, Surface.Planks, Surface.Planks);
            for (var x = -4180; x < Edge; x += 240) b.Model("Wire", new(x, 170, Fence + 7));
            b.Box(new(-170, 236, Fence - 2), new(170, 284, Fence + 12), Surface.Planks, Surface.Planks);
            foreach (var s in new[] { -1, 1 }) b.Trim(new(s * 150 - 6, 170, Fence), new(s * 150 + 6, 240, Fence + 10), Surface.Plates, Surface.Plates);
            b.Words("DRIVE SAFELY\nYOU ARE A COMPANY ASSET", new(0, 260, Fence - 2), Vector3.back, 17, pale);
            foreach (var (x, z, paint) in new[] { (-440, 2720, 0), (-300, 2720, 2), (440, 2760, 2), (300, 2760, 3), (-440, 3110, 0), (-300, 3110, 2), (440, 3120, 0) }) b.Car(x, -z, paint);
            b.Lamp(-540, -2900, 250);
            b.Lamp(540, -2900, 250);
            b.Lamp(-190, -3290, 250);
            b.Lamp(190, -4200, 250);
        }

        /// Everything a small event needs, delivered by the firm itself; and where the food comes from.
        static void Tents(LevelBuilder b, System.Action<float, float, bool, float> torch)
        {
            b.shift = Camp;
            b.Containers(-430, -5000, 1, 0);
            b.Containers(480, -4700, 2, 2);
            b.Containers(250, -5330, 1, 1);
            foreach (var (x, y, z, size) in new[] { (-300, 0, -4640, 64), (-362, 0, -4660, 48), (-300, 64, -4640, 48), (120, 0, -4700, 64), (330, 0, -5010, 80), (-60, 0, -5150, 64), (-130, 0, -5130, 48), (60, 0, -5480, 64) }) b.Crate(x, y, z, size);
            b.Lamp(-250, -4420, 230);
            b.Lamp(300, -5120, 230);
            b.Lamp(-240, -5480, 230);
            b.Thing("Barrel", V(200, 0, -4480), new(30, 46, 30));
            b.Thing("Barrel", V(236, 0, -4500), new(30, 46, 30));
            b.Thing("Pallet", V(-180, 0, -5290), new(48, 7, 48), 20);
            b.shift = Vector3.zero;

            b.Cabin(-3950, -2250, 1);
            torch(-3740, 2170, true, 0);
            torch(-3740, 2330, false, 0);
            b.Model("Buffet", new(-4090, 1, 2250), -90);
            b.Solid(new(-4106, 0, 2200), new(-4074, 31, 2300));
            foreach (var (x, z) in new[] { (-4066, 2190), (-4060, 2316), (-3750, 2380), (-3770, 2120) }) b.Model("Jars", new(x, 1, z), x * 7);
            b.Thing("Barrel", new(-3750, 0, 2490), new(30, 46, 30), 40);
        }

        /// The employees of the month, in order, and one they never got round to.
        static void Graves(LevelBuilder b)
        {
            var pale = new Color(0.7f, 0.66f, 0.56f);
            var months = new[] { "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV" };
            for (var i = 0; i < months.Length; i++)
            {
                float x = -2970 + 120 * (i % 4) + (i >= 8 ? 0 : 6), z = -1680 + 150 * (i / 4);
                if (Mathf.Abs(x + 2730) < 50 && z > -1560 && z < -1380) continue;
                b.Trim(new(x - 24, 0, z - 50), new(x + 24, 7, z + 42), Surface.Dirt, Surface.Dirt);
                b.Trim(new(x - 16, 0, z - 40), new(x + 16, 11, z + 32), Surface.Dirt, Surface.Dirt);
                b.Box(new(x - 17, 0, z + 54), new(x + 17, 40, z + 59), Surface.Planks, Surface.Planks);
                b.Words(months[i], new(x, 28, z + 54), Vector3.back, 9, pale);
            }
            b.Box(new(-2750, 0, -1408), new(-2710, 46, -1403), Surface.Planks, Surface.Planks);
            b.Words("L. DAY\n(TEMP)", new(-2730, 30, -1408), Vector3.back, 7, pale);
            b.Trim(new(-2690, 0, -1540), new(-2630, 20, -1440), Surface.Dirt, Surface.Dirt); // what came out of it
            b.Trim(new(-2680, 0, -1520), new(-2642, 30, -1460), Surface.Dirt, Surface.Dirt);
            b.Lamp(-2520, 1560, 230);
        }

        /// The quarry. The firm has always made its own ancient stones: cut, stood up to weather, and sent out on pallets.
        static void Stones(LevelBuilder b)
        {
            b.Slope(V(-720, Shelf, Rim - 460), V(-720, 0, Rim), 160, Surface.Dirt);
            b.Slope(V(-60, Pit, -7420), V(-600, Shelf, -7420), 150, Surface.Dirt);
            b.Slope(V(60, Pit, -7820), V(600, Shelf, -7820), 150, Surface.Dirt);
            b.Slope(V(720, Shelf, Lip + 460), V(720, 0, Lip), 160, Surface.Dirt);
            b.Trim(V(-600, Pit, Rim - 200), V(600, Pit + 1, Lip + 200), Surface.Ballast, Surface.Ballast);
            foreach (var (x0, z0, x1, z1) in new[] { (-800, Rim, 800, Rim - 200), (-800, Lip + 200, 800, Lip), (-800, Rim - 200, -600, Lip + 200), (600, Rim - 200, 800, Lip + 200) })
                b.Trim(V(x0, Shelf, z0), V(x1, Shelf + 1, z1), Surface.Ballast, Surface.Ballast);
            void Stone(float x, float z, float size, int turn, float y = Pit, bool pallet = true)
            {
                if (pallet) b.Model("Pallet", V(x, y, z), turn);
                b.Model("Menhir", V(x, y + (pallet ? 5 : -10), z), turn, size);
                b.Solid(V(x - 17 * size, y, z + 13 * size), V(x + 17 * size, y + 100 * size, z - 13 * size));
            }
            for (var row = 0; row < 3; row++) // finished, in ranks, all the same
                for (var k = 0; k < 6; k++)
                    if (row != 1 || k != 3) Stone(-500 + 110 * k, -6820 - 150 * row, 1.25f, 180);
            Stone(-330, Lip + 278, 1.9f, 20, Pit, false); // the one nobody's collected, and what's behind it
            // Being cut: blocks out of the face, a belt to carry them, and a crate of chisels.
            foreach (var (x, z, wide, high) in new[] { (420, -6800, 190, 120), (500, -6990, 150, 70), (300, -6760, 90, 60), (-470, -7700, 170, 110), (-520, -7880, 120, 60), (470, -8010, 190, 140), (260, -8040, 130, 80) })
                b.Box(V(x - wide / 2, Pit, z + wide * 0.4f), V(x + wide / 2, Pit + high, z - wide * 0.4f), Surface.Concrete, Surface.Concrete);
            for (var x = 0; x <= 360; x += 240) b.Model("Conveyor", V(x, Pit, -7230), 0);
            b.Solid(V(-120, Pit, -7210), V(480, Pit + 34, -7250), true);
            Stone(420, -7230, 0.8f, 90, Pit + 34, false);
            b.Crate(-30, Pit, -8020, 64);
            b.Crate(40, Pit, -8040, 48);
            b.Model("Cart", V(180, Pit, -7480), 30);
            b.Thing("Barrel", V(-560, Pit, -7060), new(30, 46, 30));
            b.Thing("Hut", V(-440, 0, Rim + 130), new(110, 122, 100), 200);
            b.Thing("Board", V(-560, 0, Rim + 260), new(116, 100, 8), 160);
            foreach (var (x, y, z) in new[] { (-560f, Shelf, -6640f), (560f, Shelf, -8160f), (20f, Pit, -7050f), (-200f, Pit, -7650f), (400f, Pit, -7600f) })
            {
                b.Model("Mast", V(x, y, z), x > 0 ? -90 : 90, 0.6f);
                b.Solid(V(x - 11, y, z + 11), V(x + 11, y + 264, z - 11), true);
                b.Light(V(x, y + 244, z));
            }
            b.Model("Jars", V(-360, Pit, Lip - 130), 0);
            // What runs everything, when it does.
            b.Thing("Generator", V(150, Pit, -7640), new(130, 78, 62));
            b.Thing("Barrel", V(55, Pit, -7650), new(30, 46, 30), 70);
        }

        /// The retreat: cabins in a ring, folding chairs, and sixty feet of Tom Morrow in the middle, holding out a hand.
        /// Everybody who missed their targets is inside him. There's to be a bonfire.
        static void Bonding(LevelBuilder b, System.Random random)
        {
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            for (var i = 0; i < 9; i++)
            {
                var a = i * 40 * Mathf.Deg2Rad;
                b.Trim(V(Mathf.Sin(a) * 260 - 230, 0, -9900 + Mathf.Cos(a) * 260 + 230), V(Mathf.Sin(a) * 260 + 230, 0.5f + 0.2f * i, -9900 + Mathf.Cos(a) * 260 - 230), Surface.Dirt, Surface.Dirt);
            }
            b.Trim(V(-90, 0, -9240), V(90, 0.4f, -10900), Surface.Dirt, Surface.Dirt);
            const float tall = 1.35f;
            b.Model("Effigy", V(0, 0, -9900), 180, tall);
            foreach (var s in new[] { -1, 1 }) b.Solid(V(s * 12 * tall, 0, -9900 + 30 * tall), V(s * 64 * tall, 236 * tall, -9900 - 30 * tall));
            b.Solid(V(-90 * tall, 236 * tall, -9900 + 42 * tall), V(90 * tall, 430 * tall, -9900 - 42 * tall));
            foreach (var s in new[] { -1, 1 })
                foreach (var z in new[] { -9300, -9900, -10500 }) b.Cabin(s * 640, z, -s);
            for (var row = 0; row < 3; row++)
                for (var k = -5; k <= 5; k++)
                {
                    var a = k * 10 * Mathf.Deg2Rad;
                    var from = 250 + 62 * row;
                    if (k != 0 && random.NextDouble() > 0.15) b.Model("Chair", V(Mathf.Sin(a) * from + Some(-4, 4), 0, -9900 + Mathf.Cos(a) * from), k * 10 + Some(-12, 12));
                }
            foreach (var s in new[] { -1, 1 }) // so everybody can see his face
            {
                b.Model("Mast", V(s * 330, 0, -9590), 180 - s * 38, 1.25f);
                b.Solid(V(s * 330 - 22, 0, -9568), V(s * 330 + 22, 550, -9612), true);
                b.Light(V(s * 290, 560, -9630));
            }
            b.Model("Agenda", V(-170, 0, -9420), 160);
            b.Model("Buffet", V(300, 0, -10240), 8);
            b.Solid(V(250, 0, -10224), V(350, 31, -10256));
            // The bowl.
            b.Model("Buffet", V(0, 0, -10262), 0);
            b.Solid(V(-50, 0, -10246), V(50, 31, -10278));
            foreach (var (x, z, size) in new[] { (-130, -10010, 64), (-194, -10060, 48), (140, -10060, 48) }) b.Crate(x, 0, z, size);
            foreach (var (x, z) in new[] { (-420, -9620), (410, -9600), (-410, -10200), (430, -10190), (-90, -9640), (95, -9650) }) b.Model("Jars", V(x, 0, z), x * 11);
        }

        /// Team building: you stand on the edge with your back to everybody, and let go.
        static void Trust(LevelBuilder b)
        {
            b.Box(new(1690, 0, 3110), new(1850, 150, 3230), Surface.Planks, Surface.Planks);
            b.Slope(new(2120, 0, 3180), new(1850, 150, 3180), 80, Surface.Planks);
            foreach (var x in new[] { 1694, 1846 }) b.Box(new(x - 4, 150, 3222), new(x + 4, 260, 3230), Surface.Planks);
            b.Box(new(1686, 226, 3220), new(1854, 262, 3228), Surface.Planks, Surface.Planks);
            b.Words("TRUST FALL", new(1770, 244, 3220), Vector3.back, 20, new(0.85f, 0.78f, 0.6f));
            b.Trim(new(1700, 0, 3030), new(1840, 3, 3106), Surface.Concrete, Surface.Concrete); // the mat's on order
            for (var k = 0; k < 7; k++) b.Model("Chair", new(1560 + 66 * k, 0, 2830 - 6 * (k % 3)), 180 + 9 * (k - 3));
            b.Thing("Tyres", new(1620, 0, 3170), new(42, 43, 42));
            b.Lamp(1560, -3240, 230);
        }
    }
}
