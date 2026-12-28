using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The light and colour of a level.
    public class Mood
    {
        public Color fog, top, cloud, sun, sky, ground, lamp;
        public float sunPower, stars, wet;
        /// Which way the sunlight travels.
        public Vector3 sunWay;
        /// The light on what you're holding.
        public Color hands;
    }

    public class Level
    {
        public string name, blurb;
        /// What the place sounds like when nobody's shooting: a clip.
        public string air = "Wind";
        /// Where you start (feet), facing +Z, and where the exit pad's middle is.
        public Vector3 spawn;
        public Vector3? exit;
        /// Who they are, as the kit lists them: 0-3 the firm's hunters (null for a mix), 4-6 neighbours, 7 the association.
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
        public const int Training = 0;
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
                name = "THE SUBURBS", air = "Night", blurb = "Out of the woods, into a nice neighbourhood. You don't have to kill anyone. They'll try to kill you.",
                spawn = V(0, 1, 950), exit = V(0, 0, -7050), flee = true,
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
                name = "THE YARD", blurb = "A rail yard at dusk. Stacks of containers, a loading shed, and the gate out.",
                spawn = V(0, 1, 800), exit = V(0, 0, -6900),
                hunters = new[]
                {
                    V(-950, 0, -1400), V(950, 0, -1800), V(0, 0, -2400), V(-1250, 204, -2700), V(-400, 0, -4300),
                    V(300, 0, -4600), V(0, 444, -4400), V(1300, 64, -4000), V(-600, 0, -5950), V(900, 0, -5950),
                },
                guns = new[] { (WeaponKind.Revolver, V(0, 0, 400)) },
                mood = new Mood
                {
                    fog = new(0.4f, 0.21f, 0.18f), top = new(0.1f, 0.08f, 0.2f), cloud = new(1.3f, 0.45f, 0.22f), sun = new(1, 0.6f, 0.36f), sunPower = 2.4f, sunWay = V(0.6f, -0.55f, -0.5f),
                    sky = new(0.36f, 0.3f, 0.46f), ground = new(0.22f, 0.14f, 0.13f), lamp = new(1, 0.78f, 0.45f), hands = new(1, 0.95f, 0.9f), wet = 1,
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

        static void BuildYard(LevelBuilder b)
        {
            const float x0 = -1800, z0 = 1200, x1 = 1800, z1 = -7200;
            Ground(b, x0, z0, x1, z1, Surface.Asphalt);
            b.Perimeter(x0, z0, x1, z1, 500);
            // The yard is hemmed in by warehouses.
            b.Windows(V(x0, 0, 1100), V(x0, 0, -7100), Vector3.right, 250, 330, 1);
            b.Windows(V(x1, 0, -7100), V(x1, 0, 1100), Vector3.left, 250, 330, 2);
            for (var z = -900f; z > -7000; z -= 1500)
            {
                b.Picture("Shutter", V(x0, 90, z), Vector3.right, 240);
                b.Picture("Shutter", V(x1, 90, z - 400), Vector3.left, 240);
            }

            // The lot you start in: a wall across with a gate in the middle, wired along the top.
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 1800, 0, -380), V(s * 220, 240, -420), Surface.Brick, Surface.Concrete);
                b.Trim(V(s * 1800, 236, -374), V(s * 220, 246, -426), Surface.Concrete, Surface.Concrete);
                b.Box(V(s * 260, 0, -360), V(s * 200, 300, -440), Surface.Concrete);
                b.Trim(V(s * 266, 292, -354), V(s * 194, 306, -446), Surface.Concrete, Surface.Concrete);
                for (var x = 380; x < 1800; x += 240) b.Model("Wire", V(s * x, 246, -400));
            }
            b.Crate(-900, 0, 400, 64);
            b.Crate(-800, 0, 300, 48);
            b.Crate(1000, 0, 200, 96);
            b.Crate(1000, 96, 200, 48);
            b.Thing("Barrel", V(-330, 0, -330), new(30, 46, 30), 30);
            b.Thing("Barrel", V(-372, 0, -325), new(30, 46, 30), 200);
            b.Thing("Tyres", V(420, 0, -310), new(42, 43, 42));
            b.Thing("Pallet", V(700, 0, 300), new(50, 14, 50), 20);
            b.Car(-1300, 300, 1);
            b.Lamp(-300, -300, 260);
            b.Lamp(300, -300, 260);

            // Containers: four rows with lanes between.
            foreach (var (x, stacks) in new[]
            {
                (-1250, new[] { (-900, 2), (-1500, 1), (-2100, 3), (-2700, 2) }), (-650, new[] { (-1100, 1), (-1900, 2), (-2900, 1) }),
                (650, new[] { (-800, 2), (-1600, 1), (-2400, 2), (-3000, 3) }), (1250, new[] { (-1200, 3), (-2000, 1), (-2800, 2) }),
            })
                for (var i = 0; i < stacks.Length; i++) b.Containers(x, stacks[i].Item1, stacks[i].Item2, i + Mathf.Abs(x / 300));
            b.Crate(0, 0, -1300, 48);
            b.Crate(-120, 0, -1360, 48);
            b.Crate(150, 0, -2000, 64);
            b.Crate(-100, 0, -2700, 48);
            b.Crate(80, 0, -3100, 64);
            b.Thing("Pallet", V(-480, 0, -1500), new(50, 14, 50), 70);
            b.Thing("Barrel", V(500, 0, -2050), new(30, 46, 30), 110);
            b.Thing("Tyres", V(-520, 0, -2350), new(42, 43, 42), 40);
            // The gantry crane straddles the middle rows; you can hook its beam.
            b.Model("Crane", V(0, 0, -2230));
            b.Solid(V(-860, 640, -2170), V(860, 720, -2290));
            foreach (var s in new[] { -1, 1 })
                foreach (var z in new[] { -2080, -2380 }) b.Solid(V(s * 850, 0, z + 18), V(s * 800, 640, z - 18));

            // The loading shed: a roof on iron pillars, crates underneath.
            b.Box(V(-900, 420, -3800), V(900, 444, -5000), Surface.Hazard, Surface.Roof, false);
            foreach (var x in new[] { -870, -290, 290, 870 })
                foreach (var z in new[] { -3830, -4970 }) b.Pillar(x, 0, z, 420);
            for (var x = -600; x <= 600; x += 600) b.Trim(V(x - 10, 396, -3810), V(x + 10, 420, -4990), Surface.Plates, Surface.Plates);
            b.Hang(V(-300, 390, -4400));
            b.Hang(V(300, 390, -4400));
            b.Crate(-500, 0, -4100, 96);
            b.Crate(-500, 96, -4100, 48);
            b.Crate(-380, 0, -4130, 64);
            b.Crate(450, 0, -4500, 96);
            b.Crate(560, 0, -4560, 48);
            b.Crate(-200, 0, -4700, 64);
            b.Thing("Barrel", V(-790, 0, -4500), new(30, 46, 30));
            b.Thing("Barrel", V(-790, 0, -4540), new(30, 46, 30), 140);
            b.Thing("Pallet", V(120, 0, -4050), new(50, 14, 50), 8);
            // A ramp beside the shed, to jump across onto its roof.
            b.Ramp(-1200, -3700, 520, 30, 160);
            b.Lamp(-600, -3700, 300);
            b.Lamp(600, -3700, 300);

            // The loading dock along the east side.
            b.Box(V(900, 0, -3600), V(1700, 64, -5200), Surface.Concrete);
            b.Trim(V(896, 50, -3596), V(1704, 65, -5204), Surface.Hazard, Surface.Concrete);
            b.StepsUp(1000, 1600, -3600, 64, 1);
            b.Crate(1500, 64, -4400, 96);
            b.Crate(1200, 64, -4900, 64);
            b.Thing("Cart", V(1550, 64, -3900), new(100, 60, 70), 80);

            // Low walls to hide behind, then the tracks and two boxcars.
            foreach (var (from, to) in new[] { (-1500, -700), (-300, 300), (700, 1500) })
            {
                b.Box(V(from, 0, -5600), V(to, 120, -5640), Surface.Brick, Surface.Concrete);
                b.Trim(V(from - 5, 112, -5595), V(to + 5, 124, -5645), Surface.Concrete, Surface.Concrete);
            }
            foreach (var line in new[] { -6150, -6550 })
            {
                for (var x = -1680; x <= 1680; x += 240) b.Model("Track", V(x, 0, line));
                foreach (var z in new[] { line + 50, line - 50 }) b.Solid(V(-1800, 0, z + 6), V(1800, 8, z - 6));
            }
            b.Model("Boxcar", V(-1000, 8, -6150));
            b.Solid(V(-1500, 0, -6070), V(-500, 150, -6230));
            b.Model("Boxcar", V(1000, 8, -6550), 180);
            b.Solid(V(500, 0, -6470), V(1500, 150, -6630));
            b.Lamp(-200, -6900, 320);
            b.Lamp(200, -6900, 320);
            b.Picture("Shutter", V(0, 120, z1), Vector3.back, 320);
            b.Picture("SignMeat", V(0, 270, z1), Vector3.back, 190);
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
