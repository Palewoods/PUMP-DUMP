using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The light and colour of a level.
    public class Mood
    {
        public Color fog, top, cloud, sun, sky, ground, lamp;
        public float sunPower, stars, wet;
        /// How bright each lamp is.
        public float lampPower = 9;
        /// Which way the sunlight travels.
        public Vector3 sunWay;
        /// The light on what you're holding.
        public Color hands;
    }

    public class Level
    {
        public string name, blurb;
        /// What they're called when they're counted.
        public string toll = "HUNTERS KILLED";
        /// What the place sounds like when nobody's shooting: a clip.
        public string air = "Wind";
        /// Where you start (feet), facing +Z, and where the exit pad's middle is.
        public Vector3 spawn;
        public Vector3? exit;
        /// Who they are, as the kit lists them: 0-3 the firm's hunters (butcher, soldier, docker, fisherman; null for a mix),
        /// 4-6 neighbours, 7 the association, 8 and 9 the staff in their robes: one with a knife, one with a clipboard, who runs.
        public int[] looks;
        /// The way out is open from the start: nobody here has to die.
        public bool flee;
        public Vector3[] hunters, dummies = { };
        /// Guns lying about, waiting for you.
        public (WeaponKind gun, Vector3 at)[] guns = { };
        public Mood mood;
        public System.Action<LevelBuilder> build;
    }

    /// The levels. Kill every hunter and the exit lights up; reach it to clear the level. Training is a
    /// test yard: hunters come back, and there's no exit.
    public static class Levels
    {
        public const int Training = 0, Forest = 1;
        /// The middle of the altar's foot.
        public static readonly Vector3 Altar = V(0, 0, 150);
        const float PitDepth = 320, Catwalk = 384, TowerHeight = 1300;

        /// The west roofs on the way up to the clock tower, each a jump higher: from z, to z, height.
        public static readonly (float near, float far, float height)[] WestRoofs =
        {
            (1000, -400, 240), (-560, -1500, 380), (-1660, -2600, 520), (-2760, -3700, 660), (-3860, -4800, 800), (-4960, -6400, 940),
        };

        public static readonly Level[] All =
        {
            new()
            {
                name = "TRAINING", blurb = "The old test yard. Hunters get back up, dummies to shoot, no exit.",
                spawn = V(0, 1, 0),
                hunters = new[] { V(-600, 0, -1600), V(420, 0, -1900), V(0, 0, -3200), V(-1100, 0, -2400), V(1500, 0, -800), V(-1500, 0, -600), V(900, 0, 700) },
                // The second is on the platform at the top of the 30 degree ramp, the last behind you.
                dummies = new[] { V(-250, 0, -500), V(650, 230.94f, -820), V(-300, 0, 650) },
                mood = new Mood
                {
                    fog = new(0.42f, 0.3f, 0.24f), top = new(0.13f, 0.15f, 0.25f), cloud = new(0.95f, 0.55f, 0.35f), sun = new(1, 0.8f, 0.58f), sunPower = 2.3f, sunWay = V(-0.4f, -1, -0.6f),
                    sky = new(0.42f, 0.42f, 0.52f), ground = new(0.24f, 0.18f, 0.15f), lamp = new(1, 0.8f, 0.5f), hands = Color.white, wet = 0.3f,
                },
                build = BuildTraining,
            },
            new()
            {
                name = "THE FOREST", air = "Night", toll = "STAFF LET GO", blurb = "You died an hour ago. It didn't take. Forty people from head office are about to regret the catering.",
                spawn = V(0, 1, 78), exit = V(0, 0, -6700),
                hunters = new[]
                {
                    V(-52, 0, 182), V(54, 0, 174), V(57, 0, 122), V(-58, 0, 128), V(-120, 0, 40), V(128, 0, 46), V(262, 0, -60), V(-160, 0, -150), V(150, 0, -330),
                    V(Trail(-1000), 0, -1000), V(Trail(-1450) + 50, 0, -1450), V(Trail(-1850), 0, -1850), V(Trail(-2350) - 40, 0, -2350), V(Trail(-2350) + 60, 0, -2420), V(Trail(-3300), 0, -3300), V(Trail(-3750) + 40, 0, -3750),
                    V(-200, 0, -4500), V(260, 0, -4800), V(-20, 0, -5250), V(-430, 102, -5000), V(150, 0, -4950), V(-190, 0, -6250), V(230, 0, -6300), V(40, 0, -6150),
                },
                looks = new[] { 8, 9, 8, 9, 9, 8, 9, 8, 9, 8, 9, 8, 8, 8, 8, 9, 8, 8, 9, 8, 8, 8, 8, 9 },
                mood = new Mood
                {
                    fog = new(0.06f, 0.085f, 0.12f), top = new(0.012f, 0.018f, 0.045f), cloud = new(0.12f, 0.16f, 0.25f), sun = new(0.55f, 0.7f, 1), sunPower = 1.1f, sunWay = V(-0.45f, -0.9f, 0.4f),
                    sky = new(0.17f, 0.22f, 0.34f), ground = new(0.09f, 0.09f, 0.08f), lamp = new(1, 0.62f, 0.3f), lampPower = 3, hands = new(0.95f, 0.9f, 0.85f), wet = 0.4f, stars = 1,
                },
                build = BuildForest,
            },
            new()
            {
                name = "THE SUBURBS", air = "Night", blurb = "Out of the woods, into a nice neighbourhood. You don't have to kill anyone. They'll try to kill you.",
                spawn = V(0, 1, 950), exit = V(0, 0, -7050), flee = true, toll = "RESIDENTS KILLED",
                hunters = new[]
                {
                    V(-660, 12, Lot(0)), V(700, 12, Lot(0)), V(-700, 12, Lot(1)), V(660, 12, Lot(1)), V(-660, 12, Lot(2)), V(-700, 12, Lot(3)), V(660, 12, Lot(3)), V(700, 12, Lot(4)), V(-700, 12, Lot(5)), V(660, 12, Lot(5)),
                    V(-100, 0, -4250), V(-35, 0, -4180), V(35, 0, -4180), V(100, 0, -4250), V(-120, 0, -6640), V(-40, 0, -6640), V(40, 0, -6640), V(120, 0, -6640),
                },
                looks = new[] { 4, 6, 5, 4, 6, 4, 5, 6, 5, 4, 7, 7, 7, 7, 7, 7, 7, 7 },
                guns = new[] { (WeaponKind.Shotgun, V(-450, 0, Lot(0) + 330)) },
                mood = new Mood
                {
                    fog = new(0.76f, 0.6f, 0.54f), top = new(0.26f, 0.38f, 0.62f), cloud = new(1.15f, 0.66f, 0.55f), sun = new(1, 0.76f, 0.55f), sunPower = 2.5f, sunWay = V(0.5f, -0.55f, -0.65f),
                    sky = new(0.72f, 0.7f, 0.8f), ground = new(0.36f, 0.36f, 0.27f), lamp = new(1, 0.8f, 0.5f), hands = Color.white, wet = 0.45f,
                },
                build = BuildSuburbs,
            },
            new()
            {
                name = "THE YARD", toll = "HANDLERS KILLED", blurb = "Where the company sends its parcels from. The parcels are breathing.",
                spawn = V(0, 1, 1000), exit = V(0, 0, -7420),
                hunters = new[]
                {
                    V(-90, 0, -340), V(130, 0, -430), V(60, 0, -1150), V(-700, 0, -1000), V(1030, 204, -800), V(-1010, 204, -1560), V(-200, 0, -2250), V(1050, 0, -2050),
                    V(-225, 0, -3300), V(675, 0, -3150), V(0, 300, -3900), V(-675, 0, -4400), V(450, 158, -4300),
                    V(-560, 64, -5700), V(400, 64, -5900), V(-400, 64, -6350), V(560, 64, -6400),
                    V(-120, 0, -7060), V(560, 0, -7200), V(90, 0, -7330),
                },
                looks = new[] { 2, 3, 2, 2, 3, 3, 2, 2, 2, 2, 3, 2, 3, 2, 3, 2, 2, 2, 3, 2 },
                guns = new[] { (WeaponKind.Revolver, V(168, 0, 150)) },
                mood = new Mood
                {
                    fog = new(0.38f, 0.38f, 0.36f), top = new(0.06f, 0.085f, 0.125f), cloud = new(0.8f, 0.62f, 0.42f), sun = new(1, 0.74f, 0.42f), sunPower = 2.7f, sunWay = V(0.8f, -0.5f, -0.3f),
                    sky = new(0.36f, 0.42f, 0.52f), ground = new(0.2f, 0.19f, 0.17f), lamp = new(1, 0.8f, 0.5f), hands = new(1, 0.97f, 0.92f), wet = 1,
                },
                build = BuildYard,
            },
            new()
            {
                name = "THE ROOFTOPS", blurb = "A city block at night. The way out is the top of the clock tower.",
                spawn = V(0, 1, 700), exit = V(0, TowerHeight + 10, -6600),
                hunters = new[]
                {
                    V(0, 0, -1300), V(-150, 0, -2400), V(150, 0, -4600), V(-1000, 390, -1000), V(-1000, 670, -3200),
                    V(-900, 810, -4300), V(1000, 430, -200), V(1000, 710, -3000), V(1000, 610, -6200), V(-1200, 950, -5400),
                },
                looks = new[] { 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 },
                guns = new[] { (WeaponKind.Rifle, V(-1000, WestRoofs[1].height + 10, -900)) },
                mood = new Mood
                {
                    fog = new(0.11f, 0.13f, 0.24f), top = new(0.015f, 0.02f, 0.06f), cloud = new(0.2f, 0.22f, 0.36f), sun = new(0.6f, 0.72f, 1), sunPower = 1.5f, sunWay = V(-0.3f, -1, 0.35f),
                    sky = new(0.24f, 0.29f, 0.5f), ground = new(0.12f, 0.1f, 0.13f), lamp = new(1, 0.68f, 0.32f), hands = new(0.82f, 0.88f, 1), wet = 1, stars = 1,
                },
                build = BuildRooftops,
            },
            new()
            {
                name = "THE FOUNDRY", air = "Hall", blurb = "Catwalks around a furnace pit. Clear the floor and climb down into the heat.",
                spawn = V(0, 1, 900), exit = V(0, -PitDepth, -2850),
                hunters = new[]
                {
                    V(-1100, 0, -900), V(1100, 0, -900), V(0, 0, -700), V(-500, -PitDepth, -2600), V(500, -PitDepth, -1700), V(-300, -PitDepth, -2900),
                    V(-1640, Catwalk, -2200), V(1640, Catwalk, -2800), V(0, Catwalk, -3680), V(-600, 0, -4300), V(600, 0, -4600), V(0, 0, -4950),
                },
                looks = new[] { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
                guns = new[] { (WeaponKind.Launcher, V(0, 0, -1080)) },
                mood = new Mood
                {
                    fog = new(0.3f, 0.1f, 0.05f), top = new(0.06f, 0.025f, 0.03f), cloud = new(0.9f, 0.25f, 0.08f), sun = new(1, 0.52f, 0.28f), sunPower = 1.7f, sunWay = V(0.25f, -1, -0.3f),
                    sky = new(0.4f, 0.24f, 0.22f), ground = new(0.3f, 0.12f, 0.07f), lamp = new(1, 0.45f, 0.15f), hands = new(1, 0.88f, 0.8f), wet = 0.25f,
                },
                build = BuildFoundry,
            },
        };

        /// The level after this one, or 0.
        public static int Next(int index) => index != Training && index + 1 < All.Length ? index + 1 : 0;

        /// Whether you've got a weapon as a level starts: whatever lies in the levels before it. The knife's
        /// always yours, and training has the lot.
        public static bool Carried(WeaponKind gun, int index) => gun == WeaponKind.Knife || index == Training || System.Array.Exists(All[1..index], level => System.Array.Exists(level.guns, g => g.gun == gun));

        /// Everything that stands still. Hunters, dummies and light are the game's business.
        public static LevelBuilder Build(int index, Transform root)
        {
            var b = new LevelBuilder(root);
            All[index].build(b);
            if (All[index].exit is { } exit) b.Model("ExitPad", exit);
            b.Finish();
            return b;
        }

        /// How far to one side the path through the forest has wandered by `z`.
        static float Trail(float z) => 250 * Mathf.Sin(z / 620) * Mathf.InverseLerp(-500, -1100, z) * Mathf.InverseLerp(-4500, -3900, z);

        /// A clearing with an altar, a path through the pines and over a ravine, the company's camp, and where they parked.
        static void BuildForest(LevelBuilder b)
        {
            const float edge = 1500, back = 900, end = -7100, near = -2600, far = -2920, deep = -260;
            var random = new System.Random(13);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());

            // The ground, in two halves, and the bottom of the ravine between them.
            b.Box(V(-edge - 900, deep - 16, back + 700), V(edge + 900, 0, near), Surface.Dirt, Surface.Grass, false);
            b.Box(V(-edge - 900, deep - 16, far), V(edge + 900, 0, end - 900), Surface.Dirt, Surface.Grass, false);
            b.Box(V(-edge - 900, deep - 16, near), V(edge + 900, deep, far), Surface.Dirt, Surface.Dirt, false);
            foreach (var s in new[] { -1, 1 }) b.Solid(V(s * edge, deep, back), V(s * (edge + 50), 1600, end - 100));
            b.Solid(V(-edge, 0, back), V(edge, 1600, back + 50));
            b.Solid(V(-edge, 0, end - 60), V(edge, 1600, end - 100));
            // Two trees down across it, and a way up each side if you fall in.
            foreach (var (x, size) in new[] { (Trail(-2760), 1f), (Trail(-2760) + 640, 0.9f) })
            {
                b.Model("Log", V(x, -30 * size, (near + far) / 2), 90, size);
                b.Solid(V(x - 21 * size, -30 * size, near + 90), V(x + 21 * size, 20 * size, far - 90));
            }
            b.Slope(V(60, deep, near - 55), V(620, 0, near - 55), 110, Surface.Dirt);
            b.Slope(V(-420, deep, far + 55), V(-980, 0, far + 55), 110, Surface.Dirt);

            // The path: trodden, in overlapping lengths, each a hair higher than the last.
            for (var z = -380f; z > -6900; z -= 130)
            {
                if (z < near + 90 && z > far) continue;
                float x = Trail(z), wide = 74 + 14 * Mathf.Sin(z / 170);
                b.Trim(V(x - wide, 0, z + 85), V(x + wide, 0.4f + 0.35f * (Mathf.RoundToInt(-z / 130) % 2), z - 85), Surface.Dirt, Surface.Dirt);
            }
            for (var i = 0; i < 9; i++) // and everything round the altar, by forty pairs of sensible shoes
            {
                var a = i * 40 * Mathf.Deg2Rad;
                var at = new Vector2(Mathf.Sin(a) * 170, Mathf.Cos(a) * 170 + 20);
                b.Trim(V(at.x - 150, 0, at.y + 130), V(at.x + 150, 0.5f + 0.2f * i, at.y - 130), Surface.Dirt, Surface.Dirt);
            }

            // Pines, wherever nobody has cleared them.
            bool Clear(float x, float z) => new Vector2(x, z + 40).magnitude < 560 || new Vector2(x, z + 4850).magnitude < 780 || (z < -5700 && Mathf.Abs(x) < 620)
                || Mathf.Abs(x - Trail(z)) < 170 || (z < near + 60 && z > far - 60) || (z < near + 160 && z > near && x > 0 && x < 760) || (z > far - 160 && z < far && x < -300 && x > -1100);
            for (var z = back - 40; z > end - 700; z -= 215)
                for (var x = -edge - 450f; x < edge + 500; x += 275)
                {
                    float px = x + Some(-95, 95), pz = z + Some(-85, 85);
                    if (!Clear(px, pz)) b.Pine(px, pz, Some(0.85f, 1.55f), Some(0, 360));
                }
            // Rocks shouldering up through it, to jump off or hide behind.
            foreach (var (x, z, size) in new[] { (-330, -820, 1.5f), (330, -1180, 1.9f), (-200, -1620, 1.3f), (360, -2020, 2.2f), (-420, -2300, 1.7f), (330, -3150, 1.6f), (-330, -3480, 2.1f), (270, -3900, 1.4f), (-560, 180, 1.6f), (540, 330, 1.8f) })
            {
                var at = V(x + Trail(z), -8, z);
                b.Model("Boulder", at, x * 7 % 360, size);
                b.Solid(at + new Vector3(-31, 0, -28) * size, at + new Vector3(31, 48, 28) * size);
            }
            b.Tufts(V(-edge, 0, back), V(edge, 0, near), 2100, 41);
            b.Tufts(V(-edge, 0, far), V(edge, 0, end), 2100, 42);
            b.Tufts(V(-edge, deep, near - 130), V(edge, deep, far + 130), 240, 43);

            void Torch(float x, float z, bool light = true, float y = 0)
            {
                b.Model("Torch", V(x, y, z), x * 13);
                b.Solid(V(x - 3, y, z + 3), V(x + 3, y + 84, z - 3));
                if (light) b.lamps.Add(V(x, y + 92, z));
            }

            // The clearing. The stones were here first; the chairs are from the conference centre.
            b.Model("Altar", Altar);
            b.Solid(Altar + new Vector3(-20, 0, -44), Altar + new Vector3(20, 34, 44));
            for (var i = 0; i < 9; i++)
            {
                if (i == 4) continue; // the way out
                var a = i * 40 * Mathf.Deg2Rad;
                float x = Mathf.Sin(a) * 400, z = Mathf.Cos(a) * 400 + 40, size = 1.5f + 0.35f * Mathf.Sin(i * 2.4f);
                b.Model("Menhir", V(x, -10, z), i * 77, size);
                b.Solid(V(x - 17 * size, -10, z + 13 * size), V(x + 17 * size, 100 * size, z - 13 * size));
            }
            foreach (var (x, z, light) in new[] { (-112, 236, true), (112, 236, false), (-104, 92, false), (104, 92, true), (-300, -220, true), (300, -220, false), (-86, -420, false), (86, -420, true) }) Torch(x, z, light);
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

            // Along the path, one side and then the other.
            for (var i = 0; i < 11; i++)
            {
                var z = -640 - 330 * i;
                if (z < near + 40 && z > far - 40) continue;
                Torch(Trail(z) + (i % 2 == 0 ? 112 : -112), z, i % 2 == 0);
                if (i % 3 == 1) b.Model("Jars", V(Trail(z) + 100, 0, z), 70 * i);
            }

            foreach (var x in new[] { -700, -80, 560 }) Torch(x, x > 0 ? far + 40 : near - 130, true, deep); // so you can see your way out of the ravine

            // The camp: everything a small event needs, delivered by the firm itself.
            b.Containers(-430, -5000, 1, 0);
            b.Containers(480, -4700, 2, 2);
            b.Containers(250, -5330, 1, 1);
            foreach (var (x, y, z, size) in new[] { (-300, 0, -4640, 64), (-362, 0, -4660, 48), (-300, 64, -4640, 48), (120, 0, -4700, 64), (330, 0, -5010, 80), (-60, 0, -5090, 64), (-130, 0, -5070, 48), (60, 0, -5480, 64) }) b.Crate(x, y, z, size);
            b.Lamp(-250, -4420, 230);
            b.Lamp(300, -5120, 230);
            b.Lamp(-240, -5480, 230);
            b.Thing("Barrel", V(200, 0, -4480), new(30, 46, 30));
            b.Thing("Barrel", V(236, 0, -4500), new(30, 46, 30));
            b.Thing("Pallet", V(-180, 0, -5290), new(48, 7, 48), 20);

            // Where they left the cars, and lamps to find them by.
            b.Trim(V(-560, 0, -5850), V(560, 1.6f, -6620), Surface.Asphalt, Surface.Asphalt);
            foreach (var (x, z, paint) in new[] { (-440, -6050, 1), (-300, -6050, 3), (440, -6080, 2), (300, -6450, 0), (-440, -6440, 2) }) b.Car(x, z, paint);
            b.Lamp(-540, -6250, 250);
            b.Lamp(540, -6250, 250);
        }

        /// The middle of each plot along the road, going away.
        static float Lot(int i) => -1300 - 860 * i;

        /// Woods, then one road between twelve company houses, with their back fences and more woods behind.
        static void BuildSuburbs(LevelBuilder b)
        {
            const float road = 190, end = -7300, back = 1500, edge = 2300;
            var random = new System.Random(7);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * road, -16, 1500), V(s * (edge + 100), 0, end - 600), Surface.Grass, Surface.Grass, false);
                b.Trim(V(s * road, 0, -760), V(s * (road + 12), 4, end), Surface.Concrete, Surface.Concrete);
                b.Trim(V(s * (road + 12), 0, -760), V(s * (road + 80), 3, end), Surface.Concrete, Surface.Paving);
                b.Box(V(s * back, 0, -760), V(s * (back + 10), 130, end), Surface.Planks);
                b.Solid(V(s * edge, 0, 1500), V(s * (edge + 50), 1600, end - 100));
                for (var z = -700f; z > end; z -= 290) b.Pine(s * Some(back + 130, back + 300), z + Some(-60, 60), Some(0.85f, 1.35f), Some(0, 360));
                for (var z = -850f; z > end; z -= 290) b.Pine(s * Some(back + 420, back + 700), z + Some(-60, 60), Some(1, 1.5f), Some(0, 360));
            }
            b.Box(V(-road, -16, 1500), V(road, 0, -760), Surface.Grass, Surface.Grass, false);
            // Nobody mows the woods, the foot of a back fence or the strip behind it.
            b.Tufts(V(-1900, 0, 1400), V(1900, 0, -740), 900, 21);
            foreach (var s in new[] { -1, 1 })
            {
                b.Tufts(V(s * (back - 45), 0, -760), V(s * (back - 8), 0, end), 260, 22 + s);
                b.Tufts(V(s * (back + 20), 0, -760), V(s * (back + 500), 0, end), 260, 25 + s);
                b.Tufts(V(s * (road + 86), 0, -800), V(s * (back - 60), 0, end), 330, 28 + s);
            }
            b.Box(V(-road, -16, -760), V(road, 0, end - 600), Surface.Asphalt, Surface.Asphalt, false);
            for (var z = -900; z > end + 300; z -= 200) b.Trim(V(-4, 0, z), V(4, 0.6f, z - 90), Surface.Concrete, Surface.Concrete);
            // The woods you come out of, with a way through.
            b.Solid(V(-edge, 0, 1450), V(edge, 1600, 1500));
            for (var z = 1350f; z > -600; z -= 270)
                for (var x = -2150f; x < 2200; x += 330)
                {
                    float px = x + Some(-90, 90), pz = z + Some(-80, 80);
                    if (Mathf.Abs(px) > 150 + 60 * Mathf.Sin(z / 300)) b.Pine(px, pz, Some(0.8f, 1.4f), Some(0, 360));
                }

            for (var i = 0; i < 6; i++)
                foreach (var s in new[] { -1, 1 })
                {
                    var z = Lot(i);
                    var tall = (i + (s > 0 ? 1 : 0)) % 2 == 1;
                    b.House(tall ? i % 4 < 2 ? "HouseButter" : "HouseBlue" : i % 4 < 2 ? "HouseMint" : "HousePink", s * (tall ? 770 : 750), z, tall);
                    // The path to the door, and the drive.
                    b.Trim(V(s * 270, 0, z + 26), V(s * 562, 1.2f, z - 26), Surface.Concrete, Surface.Paving);
                    if (!tall) b.Trim(V(s * 202, 0, z - s * 330 + 66), V(s * 664, 1, z - s * 330 - 66), Surface.Concrete, Surface.Concrete);
                    var post = z - s * 60;
                    b.Model("Mailbox", V(s * 282, 0, post), s < 0 ? 90 : -90);
                    b.Solid(V(s * 276, 0, post + 6), V(s * 288, 56, post - 6));
                    if (tall)
                        foreach (var along in new[] { -330, -170, 130, 290 })
                        {
                            b.Model("Fence", V(s * 300, 0, z + along), s < 0 ? 90 : -90);
                            b.Solid(V(s * 296, 0, z + along + 80), V(s * 304, 42, z + along - 80));
                        }
                    if (i % 2 == (s > 0 ? 0 : 1))
                        for (var k = 0; k < 3; k++) b.Model("Flamingo", V(s * (400 + 45 * k), 0, z + 150 + 34 * (k % 2)), 40 * k + (s < 0 ? 60 : 240));
                    else b.Pine(s * 430, z + 190 * s, 0.6f, 70 * i);
                    // What keeps one garden out of the next.
                    b.Box(V(s * 960, 0, z - 425), V(s * back, 130, z - 435), Surface.Planks);
                    if (i % 2 == (s > 0 ? 1 : 0)) b.Lamp(s * 262, z - 400, 250);
                }
            foreach (var (x, z, paint) in new[] { (140, -1750, 0), (-140, -2700, 3), (140, -3450, 1), (-140, -5150, 2), (140, -5900, 3) }) b.Car(x, z, paint);
            b.Model("Notice", V(-340, 0, -840), 160);
            b.Solid(V(-390, 0, -834), V(-290, 80, -846));
            b.Lamp(-430, -790, 250);

            // The association's checkpoint, and the gates.
            foreach (var x in new[] { -270, -100, 100, 270 })
            {
                b.Model("Barricade", V(x, 0, -6480), 180);
                b.Solid(V(x - 80, 0, -6472), V(x + 80, 52, -6488), true);
            }
            b.Lamp(-262, -6700, 250);
            b.Lamp(262, -6700, 250);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 240, 0, end), V(s * edge, 220, end - 32), Surface.Brick, Surface.Concrete);
                b.Box(V(s * 180, 0, end + 20), V(s * 250, 290, end - 50), Surface.Brick, Surface.Concrete);
                b.Trim(V(s * 172, 290, end + 28), V(s * 258, 306, end - 58), Surface.Concrete, Surface.Concrete);
            }
            b.Solid(V(-edge, 0, end - 60), V(edge, 1600, end - 100));
            for (var x = -2100f; x < 2200; x += 300) if (Mathf.Abs(x) > 250) b.Pine(x + Some(-60, 60), end - Some(150, 400), Some(1, 1.5f), Some(0, 360));
        }

        static void Ground(LevelBuilder b, float x0, float z0, float x1, float z1, Surface s) =>
            b.Box(V(x0 - 200, -16, z0 + 200), V(x1 + 200, 0, z1 - 200), s, s, false);

        /// Ramps and stairs of every steepness, ledges, corridors for wall-running and floating platforms.
        static void BuildTraining(LevelBuilder b)
        {
            b.Box(V(-6000, -16, 3000), V(6000, 0, -6000), Surface.Concrete, Surface.Paving, false);
            // The last is too steep to walk.
            for (var i = 0; i < 4; i++) b.Ramp(450 + 200 * i, -300, 400, new[] { 15, 30, 40, 55 }[i], 160);
            for (var i = 0; i < 3; i++) b.Stairs(-450 - 200 * i, -300, 8 + 4 * i, 8, 160);
            var ledges = new[] { 12, 18, 20, 24, 32, 48, 64 };
            for (var i = 0; i < ledges.Length; i++) b.Box(V(-588 + 160 * i, 0, 400), V(-492 + 160 * i, ledges[i], 300), Surface.Concrete);
            b.Crate(-150, 0, -650, 48);
            b.Crate(60, 0, -700, 64);
            b.Crate(-40, 0, -900, 96);
            b.Crate(180, 0, -1000, 128);
            // A post every hundred units, to see how fast you are.
            for (var k = 0; k < 14; k++) b.Box(V(258, 0, -100 * k + 2), V(262, 40, -100 * k - 2), Surface.Hazard);
            foreach (var (x, from, to, height) in new[] { (-158, -1400, -5400, 320), (158, -1400, -5400, 320), (700, -1400, -5400, 400), (-900, -1400, -2000, 320), (-1300, -2100, -2700, 320) })
            {
                b.Box(V(x - 8, 0, from), V(x + 8, height, to), Surface.Brick, Surface.Concrete);
                b.Trim(V(x - 12, height - 14, from + 4), V(x + 12, height + 4, to - 4), Surface.Concrete, Surface.Concrete);
            }
            foreach (var (x, y, z, size) in new[] { (-600, 550, -800, 240), (500, 800, -1500, 200), (-1200, 1000, -1700, 260), (0, 1100, -3400, 320), (1300, 650, -2400, 240), (-400, 1400, -4600, 300) })
                b.Box(V(x - size / 2, y, z + size / 2), V(x + size / 2, y + 40, z - size / 2), Surface.Hazard, Surface.Plates, false);
            b.Thing("Barrel", V(330, 0, 160), new(30, 46, 30));
            b.Thing("Tyres", V(-330, 0, 120), new(42, 43, 42));
        }

        /// The company's freight yard: a gate, a maze of containers under a crane, the sidings, the shed where parcels are
        /// sorted, and the tunnel the trains leave by.
        static void BuildYard(LevelBuilder b)
        {
            const float edge = 1500, gate = -150, stones = -2750, shed = -5200, back = -6700, end = -7500, wide = 800, roof = 420;
            var random = new System.Random(17);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());

            // The road in, out of the last of the woods.
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 190, -16, 1500), V(s * 2400, 0, gate + 20), Surface.Grass, Surface.Grass, false);
                b.Trim(V(s * 190, 0, 1500), V(s * 202, 4, gate), Surface.Concrete, Surface.Concrete);
                b.Solid(V(s * 900, 0, 1400), V(s * 950, 1600, gate));
                b.Tufts(V(s * 210, 0, 1350), V(s * 900, 0, gate + 30), 420, 50 + s);
                for (var z = 1380f; z > gate + 150; z -= 210)
                    foreach (var x in new[] { 620, 880, 1180, 1500 }) b.Pine(s * (x + Some(-70, 70)), z + Some(-70, 70), Some(0.85f, 1.5f), Some(0, 360));
            }
            b.Box(V(-190, -16, 1500), V(190, 0, gate + 20), Surface.Asphalt, Surface.Asphalt, false);
            b.Solid(V(-950, 0, 1350), V(950, 1600, 1400));
            for (var x = -900f; x < 1000; x += 260) b.Pine(x + Some(-60, 60), 1430 + Some(0, 60), Some(1, 1.4f), Some(0, 360));
            for (var z = 1300; z > gate; z -= 200) b.Trim(V(-4, 0, z), V(4, 0.6f, z - 90), Surface.Concrete, Surface.Concrete);

            // The gate, its keeper's hut, and the safety record.
            b.Thing("Hut", V(292, 0, 40), new(110, 122, 100), 205);
            b.Thing("Board", V(-330, 0, 60), new(116, 100, 8), 160);
            b.Model("Chair", V(214, 0, 96), 215);
            b.Lamp(-232, 120, 250);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 226, 0, gate + 30), V(s * 282, 240, gate - 30), Surface.Brick, Surface.Concrete);
                b.Trim(V(s * 219, 232, gate + 37), V(s * 289, 246, gate - 37), Surface.Concrete, Surface.Concrete);
                b.Box(V(s * 282, 0, gate + 10), V(s * (edge + 400), 190, gate - 10), Surface.Concrete);
                for (var x = 402; x < edge + 400; x += 240) b.Model("Wire", V(s * x, 190, gate));
                b.Solid(V(s * 282, 190, gate + 6), V(s * (edge + 400), 1600, gate - 6));
            }
            b.Model("Arch", V(0, 246, gate), 180);
            b.Solid(V(-226, 252, gate + 14), V(226, 306, gate - 14), true);
            // A barrier, down. It's for lorries.
            b.Box(V(-196, 0, gate + 60), V(-176, 44, gate + 40), Surface.Plates);
            b.Box(V(-186, 34, gate + 54), V(180, 42, gate + 46), Surface.Hazard, Surface.Hazard, false);

            // What it all stands on, and what hems it in: warehouses, and between them a wall with more of the same behind.
            b.Box(V(-edge - 900, -16, gate + 20), V(edge + 900, 0, stones), Surface.Asphalt, Surface.Asphalt, false);
            b.Box(V(-edge - 900, -16, stones), V(edge + 900, 0, end - 700), Surface.Ballast, Surface.Ballast, false);
            void Side(int s, float from, float to, float height, int seed)
            {
                if (height > 0)
                {
                    b.Box(V(s * edge, 0, from), V(s * (edge + 700), height, to), Surface.Corrugated, Surface.Roof);
                    b.Trim(V(s * (edge - 8), 0, from + 8), V(s * (edge + 700), 44, to - 8), Surface.Concrete, Surface.Concrete, true);
                    b.Trim(V(s * (edge - 14), height - 12, from + 14), V(s * (edge + 4), height + 8, to - 14), Surface.Plates, Surface.Plates);
                    for (var z = from - 60; z > to; z -= 270) b.Trim(V(s * (edge - 9), 44, z + 8), V(s * edge, height - 12, z - 8), Surface.Plates, Surface.Plates);
                    for (var z = from - 195; z > to + 160; z -= 540) b.Picture("Shutter", V(s * (edge - 2), 122, z), Vector3.left * s, 200);
                    var (a, c) = (V(s * edge, 0, from - 40), V(s * edge, 0, to + 40));
                    b.Windows(s > 0 ? c : a, s > 0 ? a : c, Vector3.left * s, height - 90, height - 80, seed);
                }
                else
                {
                    b.Box(V(s * edge, 0, from), V(s * (edge + 16), 190, to), Surface.Concrete);
                    for (var z = from - 120; z > to; z -= 240) b.Model("Wire", V(s * (edge + 8), 190, z), 90);
                    for (var z = from - 330; z > to + 200; z -= 520)
                        for (int k = 0, tall = 2 + random.Next(3); k < tall; k++) b.Model("Container" + new[] { "Red", "Blue", "Green", "Ochre" }[random.Next(4)], V(s * (edge + 170), 102 * k, z), k % 2 * 180);
                }
                b.Solid(V(s * (edge + (height > 0 ? 110 : 8)), height, from), V(s * (edge + 160), 1600, to));
            }
            foreach (var (s, from, to, height) in new[]
            {
                (-1, gate - 10, -1300f, 400f), (-1, -1300f, -2500f, 0f), (-1, -2500f, -4000f, 340f), (-1, -4000f, -5000f, 0f), (-1, -5000f, end, 460f),
                (1, gate - 10, -900f, 0f), (1, -900f, -2100f, 360f), (1, -2100f, -3200f, 0f), (1, -3200f, -4900f, 420f), (1, -4900f, -6000f, 0f), (1, -6000f, end, 380f),
            }) Side(s, from, to, height, Mathf.RoundToInt(-from));
            foreach (var (x, z) in new[] { (-1420f, -620f), (1430f, -1230f), (-1420f, -2700f), (1420f, -3050f), (-1420f, -5080f), (1400f, -6900f), (-1400f, -7050f) })
            {
                b.Model("Mast", V(x, 0, z), x > 0 ? -90 : 90);
                b.Solid(V(x - 18, 0, z + 18), V(x + 18, 440, z - 18), true);
                b.lamps.Add(V(x * 0.95f, 400, z));
            }

            // Two walls of containers, each with a gap, a way over and a way through, not in line.
            foreach (var (x, z, count) in new[] { (-1260, -800, 2), (-770, -800, 3), (-280, -800, 3), (540, -800, 3), (1030, -800, 2), (-1010, -1560, 2), (-520, -1560, 3), (60, -1560, 3), (550, -1560, 2), (1040, -1560, 3) })
                b.Containers(x, z, count, Mathf.Abs(x / 10 + count), true);
            b.Carriage(250, -800);
            b.Carriage(-229, -1560);
            foreach (var (x, z, count) in new[] { (-900, -1180, 1), (-430, -1130, 2), (420, -1210, 1), (1180, -1190, 2), (1400, -1560, 1), (-700, -480, 1), (820, -430, 1), (-1300, -2150, 3), (-840, -2560, 1), (1260, -2300, 2), (700, -1990, 1), (-420, -2060, 2) })
                b.Containers(x, z, count, Mathf.Abs((x + z) / 10));
            foreach (var (x, y, z, size) in new[]
            {
                (1340, 0, -800, 64), (1415, 0, -835, 48), (330, 0, -480, 64), (394, 0, -500, 48), (-90, 0, -640, 64), (880, 0, -690, 64), (820, 0, -1080, 48), (-1230, 0, -1010, 64), (-1230, 64, -1010, 48),
                (120, 0, -1760, 64), (520, 0, -2200, 80), (596, 0, -2230, 64), (-150, 0, -2470, 64), (980, 0, -2560, 64),
            }) b.Crate(x, y, z, size);
            b.Thing("Barrel", V(-240, 0, -330), new(30, 46, 30), 30);
            b.Thing("Barrel", V(-278, 0, -350), new(30, 46, 30), 200);
            b.Thing("Tyres", V(620, 0, -640), new(42, 43, 42));
            b.Thing("Barrel", V(-660, 0, -1420), new(30, 46, 30), 110);
            b.Car(-1050, -420, 1);
            // Today's delivery, waiting for the crane.
            void Cargo(float x, float z, float yaw = 180, float y = 0) => b.Thing("Cargo", V(x, y, z), new(50, 84, 48), yaw);
            foreach (var (x, z, yaw) in new[] { (20, -2010, 174), (100, -2020, 187), (182, -2004, 180), (24, -2110, 180), (-560, -1840, 200), (330, -1240, 165), (-1080, -1900, 150), (900, -1300, 190), (-1330, -420, 160) }) Cargo(x, z, yaw);
            b.Model("Crane", V(0, 0, -2230));
            b.Solid(V(-860, 640, -2170), V(860, 720, -2290), true);
            b.Solid(V(264, 140, -2164), V(396, 380, -2296));
            foreach (var s in new[] { -1, 1 })
                foreach (var z in new[] { -2112, -2348 }) b.Solid(V(s * 850, 0, z + 26), V(s * 790, 620, z - 26), true);
            b.Lamp(-60, -420, 260);
            b.Lamp(-100, -1330, 260);
            b.Lamp(640, -1730, 260);
            b.Lamp(-640, -2380, 260);

            // The sidings: five roads, and trains you can run along the top of.
            foreach (var x in new[] { -900, -450, 0, 450, 900 })
                for (var z = stones - 130; z > (x == 0 ? end + 200 : -4950); z -= 240) b.Model("Track", V(x, 0, z), 90);
            b.Wagon("Boxcar", -900, -3400, 150);
            b.Wagon("Boxcar", -900, -4560, 150, 80, true);
            b.Wagon("Flatcar", -450, -3560, 56, 59);
            b.Wagon("Boxcar", 450, -3300, 150);
            b.Wagon("Flatcar", 450, -4440, 56, 59);
            b.Wagon("Flatcar", 900, -3520, 56, 59);
            foreach (var (x, z, paint) in new[] { (-450, -3315, 1), (450, -4195, 3), (450, -4685, 0), (900, -3765, 2) }) b.Containers(x, z, 1, paint, false, 56);
            Cargo(-450, -3640, 180, 56);
            Cargo(-446, -3740, 172, 56);
            Cargo(900, -3200, 186, 56);
            // The engine, waiting, with its lamps on.
            b.Model("Loco", V(0, 8, -4560), 90);
            b.Solid(V(-59, 0, -4290), V(59, 62, -4830), true);
            b.Solid(V(-37, 62, -4308), V(37, 152, -4712), true);
            b.Solid(V(-60, 62, -4712), V(60, 180, -4816), true);
            b.lamps.Add(V(0, 140, -4290));
            foreach (var (x, y, z, size) in new[] { (-225, 0, -3050, 64), (225, 0, -4080, 64), (690, 0, -4300, 64), (-690, 0, -3100, 48), (-1330, 0, -4450, 80), (1200, 0, -2900, 64), (-240, 0, -4700, 64) }) b.Crate(x, y, z, size);
            b.Containers(1310, -4420, 2, 1);
            b.Containers(-1290, -4900, 1, 2);

            // A footbridge over all of it.
            const float deck = 300, bridge = -3900;
            foreach (var s in new[] { -1, 1 })
            {
                b.Stairs(s * 1250, bridge + 660, deck / 18, 18, 140);
                b.Trim(V(-1180, deck + 38, bridge + s * 46), V(1180, deck + 42, bridge + s * 42), Surface.Plates, Surface.Plates);
                for (var x = -1160; x <= 1160; x += 145) b.Trim(V(x - 2, deck, bridge + s * 46), V(x + 2, deck + 40, bridge + s * 42), Surface.Plates, Surface.Plates);
                b.Trim(V(-1180, deck - 26, bridge + s * 48), V(1180, deck, bridge + s * 40), Surface.Plates, Surface.Plates);
                foreach (var x in new[] { 225, 675 }) b.Pillar(s * x, 0, bridge, deck - 14);
            }
            b.Box(V(-1180, deck - 14, bridge + 46), V(1180, deck, bridge - 46), Surface.Grating, Surface.Grating, false);
            b.Lamp(-225, -3420, 250);
            b.Lamp(675, -4120, 250);

            // The shed. Walls with a door for the train and one each side for people.
            void Wall(float z)
            {
                foreach (var s in new[] { -1, 1 })
                {
                    b.Box(V(s * 210, 0, z + 12), V(s * 520, roof, z - 12), Surface.Corrugated, Surface.Concrete);
                    b.Box(V(s * 660, 0, z + 12), V(s * wide, roof, z - 12), Surface.Corrugated, Surface.Concrete);
                    b.Box(V(s * 520, 150, z + 12), V(s * 660, roof, z - 12), Surface.Corrugated, Surface.Concrete, false);
                    b.Trim(V(s * 200, 0, z + 18), V(s * 216, 300, z - 18), Surface.Hazard, Surface.Hazard);
                    foreach (var x in new[] { 514, 658 }) b.Trim(V(s * x, 0, z + 16), V(s * (x + 8), 156, z - 16), Surface.Plates, Surface.Plates);
                    b.Trim(V(s * 514, 150, z + 16), V(s * 666, 158, z - 16), Surface.Plates, Surface.Plates);
                }
                b.Box(V(-210, 292, z + 12), V(210, roof, z - 12), Surface.Corrugated, Surface.Concrete, false);
                b.Trim(V(-216, 286, z + 18), V(216, 302, z - 18), Surface.Hazard, Surface.Hazard);
            }
            Wall(shed);
            Wall(back);
            b.Model("SignInbound", V(0, 372, shed + 20), 180, 1.7f);
            b.Model("SignOutbound", V(0, 372, back + 20), 180, 1.7f);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * wide, 0, shed + 12), V(s * (wide + 16), roof, back - 12), Surface.Corrugated, Surface.Concrete);
                b.Trim(V(s * (wide - 6), 0, shed), V(s * (wide + 24), 36, back), Surface.Concrete, Surface.Concrete, true);
                // Its roof, in strips, with the glass long gone from the middle.
                b.Box(V(s * 150, roof, shed + 30), V(s * (wide + 34), roof + 16, back - 30), Surface.Corrugated, Surface.Corrugated, false);
                // The platforms, and steps up to them.
                b.Box(V(s * 120, 0, shed - 190), V(s * wide, 64, back + 190), Surface.Concrete);
                b.Trim(V(s * 118, 54, shed - 188), V(s * 130, 66, back + 188), Surface.Hazard, Surface.Hazard);
                b.StepsUp(Mathf.Min(s * 140, s * 780), Mathf.Max(s * 140, s * 780), shed - 190, 64, 1);
                b.StepsUp(Mathf.Min(s * 140, s * 780), Mathf.Max(s * 140, s * 780), back + 190, 64, -1);
                foreach (var z in new[] { -5570, -5950, -6330 })
                {
                    b.Pillar(s * 470, 64, z, roof - 64);
                    b.Hang(V(s * 300, 330, z));
                    b.Trim(V(s * 299, 330, z + 1), V(s * 301, roof - 30, z - 1), Surface.Plates, Surface.Plates);
                }
                // Belts, with what's on them.
                for (var z = -5630; z >= -6110; z -= 240) b.Model("Conveyor", V(s * 300, 64, z), 90);
                b.Solid(V(s * 280, 64, -5510), V(s * 320, 98, -6230), true);
                foreach (var z in new[] { -5560, -5720, -5870, -6060 }) b.Model("Parcel", V(s * 300, 98.6f, z), 90 + (z % 40 == 0 ? 0 : 180));
                b.Model(s < 0 ? "SignInbound" : "SignReturns", V(s * 300, roof - 30, -5480), 180, 1.2f);
                foreach (var (x, z, yaw) in new[] { (600, -5520, 180), (680, -5530, 172), (610, -5640, 186), (700, -5900, 180), (620, -6120, 175), (700, -6130, 190), (650, -6240, 180) }) Cargo(s * x, z, yaw, 64);
                b.Crate(s * 420, 64, -6420, 64);
                b.Crate(s * 200, 64, -5760, 48);
            }
            for (var z = shed; z > back; z -= 380) // between the skylights
                b.Box(V(-150, roof, z + (z == shed ? 30 : 60)), V(150, roof + 16, z - 60), Surface.Corrugated, Surface.Corrugated, false);
            b.Box(V(-150, roof, back + 60), V(150, roof + 16, back - 30), Surface.Corrugated, Surface.Corrugated, false);
            for (var z = shed - 190f; z > back; z -= 190)
            {
                b.Trim(V(-wide, roof - 10, z + 5), V(wide, roof, z - 5), Surface.Plates, Surface.Plates);
                b.Trim(V(-wide, roof - 52, z + 4), V(wide, roof - 44, z - 4), Surface.Plates, Surface.Plates);
                for (var x = -wide; x < wide; x += 100) b.Trim(V(x - 3, roof - 46, z + 3), V(x + 3, roof - 6, z - 3), Surface.Plates, Surface.Plates);
            }
            b.Wagon("Boxcar", 0, -5990, 150);

            // The way out: round the back, to where the line goes into the hill.
            Cargo(-300, -6900);
            Cargo(-390, -6890, 170);
            Cargo(420, -7180, 200);
            b.Containers(700, -7080, 2, 1);
            b.Containers(-760, -7150, 1, 3);
            b.Containers(-1080, -6350, 2, 0);
            b.Containers(1120, -5700, 2, 2);
            b.Containers(1060, -6480, 1, 3);
            foreach (var (x, y, z, size) in new[] { (260, 0, -6960, 64), (324, 0, -6980, 48), (-180, 0, -7240, 64), (-1000, 0, -5500, 64), (1000, 0, -6100, 64), (-1330, 0, -6000, 80) }) b.Crate(x, y, z, size);
            b.Lamp(-210, -6980, 260);
            b.Lamp(-1130, -5750, 260);
            b.Lamp(1300, -6050, 260);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 150, 0, end), V(s * (edge + 700), 560, end - 700), Surface.Brick, Surface.Grass);
                b.Trim(V(s * 142, 0, end + 14), V(s * 190, 262, end - 10), Surface.Concrete, Surface.Concrete, true);
                for (var x = 480; x < edge; x += 420) b.Trim(V(s * (x - 30), 0, end + 26), V(s * (x + 30), 500, end), Surface.Brick, Surface.Concrete, true);
                b.Hang(V(s * 120, 222, end - 60));
            }
            b.Box(V(-150, 240, end), V(150, 560, end - 700), Surface.Brick, Surface.Grass, false);
            b.Trim(V(-196, 240, end + 18), V(196, 284, end - 10), Surface.Concrete, Surface.Concrete);
            b.Trim(V(-edge, 540, end + 16), V(edge, 566, end - 20), Surface.Concrete, Surface.Concrete);
            b.Box(V(-150, 0, end - 420), V(150, 240, end - 440), Surface.Concrete);
            b.Picture("Shutter", V(0, 112, end - 420), Vector3.back, 296);
            b.Solid(V(-edge - 200, 560, end - 60), V(edge + 200, 1600, end - 100));
            for (var x = -1700f; x < 1800; x += 240) b.Model("Pine", V(x + Some(-60, 60), 556, end - Some(150, 500)), Some(0, 360), Some(0.9f, 1.4f));
        }

        /// A solid brick building with a concrete roof, whose top is 10 above `height`.
        static void Building(LevelBuilder b, float xa, float z0, float xb, float z1, float height, int seed)
        {
            float x0 = Mathf.Min(xa, xb), x1 = Mathf.Max(xa, xb);
            b.Box(V(x0, 0, z0), V(x1, height, z1), Surface.Brick, Surface.Roof);
            b.Box(V(x0 - 6, height, z0 + 6), V(x1 + 6, height + 10, z1 - 6), Surface.Concrete, Surface.Roof, false);
            b.Trim(V(x0 - 4, 0, z0 + 4), V(x1 + 4, 26, z1 - 4), Surface.Concrete, Surface.Concrete);
            b.Trim(V(x0 - 4, height - 34, z0 + 4), V(x1 + 4, height - 22, z1 - 4), Surface.Concrete, Surface.Concrete);
            var top = height - 90;
            if (x0 > -1600) b.Windows(V(x0, 0, z1), V(x0, 0, z0), Vector3.left, 200, top, seed);
            if (x1 < 1600) b.Windows(V(x1, 0, z0), V(x1, 0, z1), Vector3.right, 200, top, seed + 1);
            // The end walls stand clear of the roof before, further up.
            b.Windows(V(x0, 0, z0), V(x1, 0, z0), Vector3.back, 200, top, seed + 2);
        }

        /// A street between brick buildings; the roofs climb one after another to the clock tower.
        static void BuildRooftops(LevelBuilder b)
        {
            const float x0 = -1600, z0 = 1000, x1 = 1600, z1 = -7000;
            Ground(b, x0, z0, x1, z1, Surface.Asphalt);
            b.Perimeter(x0, z0, x1, z1, 1600);
            foreach (var s in new[] { -1, 1 }) b.Trim(V(s * 420, 0, z0), V(s * 310, 3, z1), Surface.Concrete, Surface.Paving);
            var seed = 10;
            foreach (var (near, far, height) in WestRoofs) Building(b, -1600, near, -420, far, height, seed += 3);
            foreach (var (near, far, height) in new[] { (1000, -900, 420), (-1060, -2400, 300), (-2560, -3900, 700), (-4060, -5400, 460), (-5560, -7000, 600) })
                Building(b, 420, near, 1600, far, height, seed += 3);

            // Shops along the street.
            foreach (var (x, z, sign) in new[] { (-420, -900, "SignBar"), (420, -350, "SignPawn"), (-420, -2200, "SignMeat"), (420, -3100, "SignBar"), (-420, -4300, "SignPawn"), (420, -4800, "SignMeat"), (-420, -5700, "SignBar") })
            {
                var out_ = x < 0 ? Vector3.right : Vector3.left;
                b.Picture("Door", V(x, 62, z), out_, 66);
                b.Picture("Shutter", V(x, 62, z - 150), out_, 160);
                b.Picture(sign, V(x, 150, z - 90), out_, 130);
                b.Trim(V(x, 172, z + 30), V(x + out_.x * 26, 178, z - 220), Surface.Plates, Surface.Plates);
            }

            // The clock tower closes off the street.
            Building(b, -300, -6300, 300, -6900, TowerHeight, seed + 5);
            b.Model("Clock", V(0, 1160, -6292), 180);
            foreach (var s in new[] { -1, 1 }) b.Trim(V(s * 306, 0, -6294), V(s * 262, TowerHeight, -6306), Surface.Concrete, Surface.Concrete);

            // Up onto the first roof: a dumpster, then a fire-escape landing.
            b.Model("Dumpster", V(-374, 0, 220));
            b.Solid(V(-420, 0, 300), V(-330, 80, 140));
            b.Box(V(-420, 140, 100), V(-320, 160, -60), Surface.Plates, Surface.Grating, false);
            b.Model("Escape", V(-372, 160, 20));
            // On the last west roof: a hut and a tall vent, steps up to the tower.
            var top = WestRoofs[5].height + 10;
            b.Box(V(-1000, top, -6000), V(-700, top + 140, -6300), Surface.Brick, Surface.Roof);
            b.Picture("Door", V(-850, top + 62, -6000), Vector3.back, 66);
            b.Box(V(-640, top, -6060), V(-480, top + 280, -6260), Surface.Plates, Surface.Grating);
            b.Trim(V(-646, top + 262, -6054), V(-474, top + 281, -6266), Surface.Hazard, Surface.Grating);
            // A footbridge over the street.
            b.Box(V(-420, 670, -3200), V(420, 690, -3360), Surface.Plates, Surface.Grating, false);
            foreach (var x in new[] { -330, -165, 0, 165, 330 })
                foreach (var z in new[] { -3203, -3357 }) b.Model("Rail", V(x, 690, z), 90);
            // A billboard on a low roof.
            b.Model("Billboard", V(1000, 310, -1690), 180);
            b.Picture("Billboard", V(1000, 405, -1685.6f), Vector3.back, 586);
            b.Solid(V(700, 310, -1680), V(1300, 500, -1700));

            // What roofs collect, kept to the far side of the way along them.
            foreach (var (name, x, y, z, size, turn) in new[]
            {
                ("Vent", -1350, 250, 300, new Vector3(96, 60, 74), 0), ("Aerial", -1250, 250, -200, new Vector3(20, 130, 20), 0), ("Vent", -1400, 390, -900, new Vector3(96, 60, 74), 90),
                ("WaterTower", -1380, 530, -2150, new Vector3(110, 220, 110), 0), ("Aerial", -1300, 670, -2950, new Vector3(20, 130, 20), 40), ("Vent", -1350, 810, -4550, new Vector3(96, 60, 74), 0),
                ("WaterTower", -1400, 950, -5100, new Vector3(110, 220, 110), 180), ("Vent", 1350, 430, 400, new Vector3(96, 60, 74), 0), ("WaterTower", 1380, 430, -600, new Vector3(110, 220, 110), 90),
                ("Vent", 1350, 710, -3500, new Vector3(96, 60, 74), 0), ("Aerial", 1250, 470, -4400, new Vector3(20, 130, 20), 0), ("WaterTower", 1380, 470, -5000, new Vector3(110, 220, 110), 0), ("Vent", 1300, 610, -5900, new Vector3(96, 60, 74), 90),
            })
                b.Thing(name, V(x, y, z), size, turn);

            foreach (var (x, z, paint) in new[] { (-200, -900, 0), (220, -1900, 1), (-150, -3000, 3), (200, -4200, 2), (-220, -5200, 0), (150, -5900, 1) }) b.Car(x, z, paint);
            var left = true;
            foreach (var z in new[] { 400, -1200, -2800, -4400, -5800 })
            {
                b.Lamp(left ? -380 : 380, z, 260);
                left = !left;
            }
            b.Thing("Barrel", V(370, 0, 120), new(30, 46, 30));
            b.Thing("Tyres", V(370, 0, -1500), new(42, 43, 42));
            b.Crate(-370, 0, -3500, 64);
            b.Crate(360, 0, -5200, 48);
            // The tower's top, lit.
            b.lamps.Add(V(0, TowerHeight + 120, -6600));
        }

        /// Catwalks round the walls, a furnace in a pit in the middle, and the exit down beside it.
        static void BuildFoundry(LevelBuilder b)
        {
            const float x0 = -2400, z0 = 1200, x1 = 2400, z1 = -5200;
            const float px0 = -900, pz0 = -1200, px1 = 900, pz1 = -3200, deep = -PitDepth - 80;
            // The floor in four thick slabs round the pit, and the pit's floor.
            b.Box(V(x0 - 200, deep, z0 + 200), V(x1 + 200, 0, pz0), Surface.Brick, Surface.Paving, false);
            b.Box(V(x0 - 200, deep, pz1), V(x1 + 200, 0, z1 - 200), Surface.Brick, Surface.Paving, false);
            b.Box(V(x0 - 200, deep, pz0), V(px0, 0, pz1), Surface.Brick, Surface.Paving, false);
            b.Box(V(px1, deep, pz0), V(x1 + 200, 0, pz1), Surface.Brick, Surface.Paving, false);
            b.Box(V(px0, deep - 20, pz0), V(px1, -PitDepth, pz1), Surface.Plates, Surface.Plates, false);
            foreach (var (xa, za, xb, zb) in new[] { (px0 - 14, pz0 + 14, px0 + 3, pz1 - 14), (px1 - 3, pz0 + 14, px1 + 14, pz1 - 14), (-380, pz0 + 14, px1 + 14, pz0 - 3), (px0 - 14, pz1 + 3, 380, pz1 - 14) })
                b.Trim(V(xa, -12, za), V(xb, 2, zb), Surface.Hazard, Surface.Hazard);
            b.Perimeter(x0, z0, x1, z1, 1400);
            b.Windows(V(x0, 0, 1000), V(x0, 0, -5000), Vector3.right, 620, 1300, 30);
            b.Windows(V(x1, 0, -5000), V(x1, 0, 1000), Vector3.left, 620, 1300, 31);
            // Roof trusses, right across.
            for (var z = 600; z > -5000; z -= 900)
            {
                b.Box(V(x0, 1340, z + 20), V(x1, 1390, z - 20), Surface.Plates, Surface.Plates, false);
                foreach (var x in new[] { -1200, 1200 }) b.Hang(V(x, 1310, z));
            }
            // Only every other pair is a real light.
            for (var i = b.lamps.Count - 1; i >= 0; i--) if (i / 2 % 2 == 1) b.lamps.RemoveAt(i);

            // Ramps down into the pit from both ends.
            b.Slope(V(-500, -PitDepth, -1840), V(-500, 0, pz0), 240, Surface.Planks);
            b.Slope(V(500, -PitDepth, -2560), V(500, 0, pz1), 240, Surface.Planks);
            // The furnace and its chimney.
            b.Model("Furnace", V(0, -PitDepth, -2200));
            b.Solid(V(-220, -PitDepth, -1980), V(220, 300, -2420));
            b.Solid(V(-140, 300, -2060), V(140, 420, -2340));
            b.Box(V(-100, 418, -2100), V(100, 1390, -2300), Surface.Plates, Surface.Plates, false);
            foreach (var y in new[] { 560, 820, 1080 }) b.Trim(V(-108, y, -2092), V(108, y + 22, -2308), Surface.Hazard, Surface.Plates);
            b.lamps.Add(V(-420, -190, -2200));
            b.lamps.Add(V(420, -190, -2200));
            b.lamps.Add(V(0, -190, -2660));
            b.lamps.Add(V(0, -190, -1760));

            // Catwalks round three sides, stairs up at the near ends, and the pillars holding them up.
            foreach (var x in new[] { -1640, 1640 })
            {
                b.Stairs(x, 0, 16, (int)(Catwalk / 16), 160);
                b.Box(V(x - 80, Catwalk - 20, -928), V(x + 80, Catwalk, -3600), Surface.Plates, Surface.Grating, false);
                foreach (var z in new[] { -1700, -2600, -3500 }) b.Pillar(x, 0, z, Catwalk - 20);
                var s = Mathf.Sign(x);
                for (var z = -1010; z > -3560; z -= 164) b.Model("Rail", V(x - s * 77, Catwalk, z));
                b.Hang(V(x, Catwalk + 230, -1500));
                b.Hang(V(x, Catwalk + 230, -2900));
                b.Trim(V(x - 1, Catwalk + 230, -1499), V(x + 1, 1390, -1501), Surface.Plates, Surface.Plates);
                b.Trim(V(x - 1, Catwalk + 230, -2899), V(x + 1, 1390, -2901), Surface.Plates, Surface.Plates);
                for (var z = 700; z > -4800; z -= 300) b.Model("Pipes", V(s * 2376, 210, z), s > 0 ? -90 : 90);
            }
            b.Box(V(-1720, Catwalk - 20, -3600), V(1720, Catwalk, -3760), Surface.Plates, Surface.Grating, false);
            for (var x = -1460; x < 1500; x += 164) b.Model("Rail", V(x, Catwalk, -3757), 90);
            foreach (var x in new[] { -800, 0, 800 }) b.Pillar(x, 0, -3680, Catwalk - 20);

            // Hanging platforms, up high for the hook.
            foreach (var (x, y, z) in new[] { (-700, 950, -2200), (1200, 800, -4400), (-1200, 800, -400) })
            {
                b.Box(V(x - 150, y, z + 150), V(x + 150, y + 30, z - 150), Surface.Hazard, Surface.Plates, false);
                foreach (var (sx, sz) in new[] { (-1, -1), (1, -1), (-1, 1), (1, 1) }) b.Trim(V(x + sx * 140 - 2, y + 30, z + sz * 140 + 2), V(x + sx * 140 + 2, 1390, z + sz * 140 - 2), Surface.Plates, Surface.Plates);
            }
            // Low walls near the start, crates, and two long walls at the back for wall-running.
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 1400, 0, -600), V(s * 600, 160, -640), Surface.Brick, Surface.Concrete);
                b.Trim(V(s * 1406, 150, -594), V(s * 594, 164, -646), Surface.Concrete, Surface.Concrete);
                b.Box(V(s * 1020, 0, -3900), V(s * 980, 400, -5000), Surface.Brick, Surface.Concrete);
                b.Trim(V(s * 1026, 388, -3894), V(s * 974, 404, -5006), Surface.Concrete, Surface.Concrete);
            }
            b.Crate(-900, 0, 200, 96);
            b.Crate(1000, 0, 100, 96);
            b.Crate(-1100, 0, -4200, 96);
            b.Crate(900, 0, -4700, 64);
            b.Crate(0, 0, -4600, 96);
            b.Thing("Cart", V(-420, 0, 300), new(100, 60, 70), 30);
            b.Thing("Cart", V(700, 0, -950), new(100, 60, 70), 100);
            b.Thing("Cart", V(-650, -PitDepth, -2450), new(100, 60, 70), 60);
            b.Thing("Barrel", V(560, 0, 330), new(30, 46, 30));
            b.Thing("Barrel", V(600, 0, 300), new(30, 46, 30), 90);
            b.Thing("Barrel", V(-1250, 0, -4450), new(30, 46, 30), 200);
        }
    }
}
