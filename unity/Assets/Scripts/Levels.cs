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
        /// And how far it reaches; and where the fog starts and has covered everything.
        public float lampRange = 1400, near = 500, far = 4800;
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
        /// 4-6 neighbours, 7 the association, 8 and 9 the staff in their robes: one with a knife, one with a clipboard, who runs;
        /// 10 a sailor, 11 a deckhand, 12 the doctor; 13 and 14 the company's police, with a gun and with a shield, 15 a ticket
        /// inspector, and 16 and 17 people on their way home, who run.
        public int[] looks;
        /// Which way they start out facing, in degrees, where that's been decided.
        public float[] yaws;
        /// What's shut, in the order you come to it.
        public Lock[] locks = { };
        public Vector3[] hunters, dummies = { };
        /// Guns lying about, waiting for you.
        public (WeaponKind gun, Vector3 at)[] guns = { };
        /// The odd weapons, hidden.
        public (string odd, Vector3 at)[] secrets = { };
        /// Spare hearts, hidden too: each makes you a little harder to kill, until you start again.
        public Vector3[] hearts = { };
        /// Crates of rockets.
        public Vector3[] rockets = { };
        /// Where you come back to, in the order you get to them. You've got to one once you're as far along as it is.
        public Vector3[] stops = { };
        /// There's what you wake up with in the City, too.
        public int Hidden => secrets.Length + hearts.Length + (city ? 1 : 0);
        public Mood mood;
        public System.Action<LevelBuilder> build;
        /// What stands at the way out (nothing, if it's part of the place already), what you're told once it's open, and what it says when you've taken it.
        public string way = "ExitPad", leave = "THERE'S THE WAY OUT", done = "YOU GOT OUT";
        /// The loudspeakers: how far along each announcement comes, and what it says.
        public (float z, string words)[] calls = { };
        /// There's a train to catch, and somebody to leave alone: see City and Customer.
        public bool city;
        /// What you're there to do, where it's a place to go round and not along: see Errand.
        public System.Func<Transform, Errand> errand;
        /// It goes up: see Tower.
        public bool tower;
        /// Rain, lightning, and a floor that jumps with the thunder.
        public bool storm;
    }

    /// The levels. Get through every gate and the exit lights up; reach it to clear the level. Nobody has to die for it, which
    /// won't stop them. Training is a test yard: hunters come back, and there's no exit.
    public static partial class Levels
    {
        public const int Training = 0, Forest = 1;
        /// The middle of the altar's foot.
        public static readonly Vector3 Altar = V(0, 0, 150);
        /// The steering wheel's foot, as the levels are drawn (-Z ahead).
        static readonly Vector3 Helm = new(0, 360, -5690);

        public static readonly Level[] All = System.Array.ConvertAll(new Level[]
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
            Woods.Level(),
            Heights.Level(),
            Freight.Level(),
            new()
            {
                stops = new[] { V(8, 1, -100), V(165, 1, -1090), V(237, 1, -1790), V(660, 1, -2490), V(425, 1, -3890), V(53, 1, -5290), V(0, 1, -6100), V(-282, -419, -7390), V(-90, -419, -8250), V(-112, 1, -9300), V(-67, 1, -10190), V(0, 1, -10700) },
                name = "THE SHIP", air = "Storm", toll = "CREW KILLED", blurb = "The Good Morrow, bound for wherever Tom Morrow is going. You're not on the manifest. Fight your way to the wheel.",
                spawn = V(0, 1, 1010), exit = V(Helm.x, Helm.y, Helm.z - Aft), way = "Helm", leave = "NOBODY'S STEERING. TAKE THE WHEEL", done = "THE SHIP IS YOURS", storm = true,
                hunters = new[]
                {
                    V(-330, 0, 330), V(260, 0, 250), V(60, 0, -60), V(-600, 204, -330), V(200, 204, -400), V(-250, 0, -640), V(690, 0, -640), V(820, 0, -1100), V(-120, 0, -1000), V(300, 0, -1240), V(-150, 0, -1600), V(60, 0, -1950),
                    V(-120, -360, -2730), V(300, -360, -2730), V(-300, 0, -2850), V(-380, -360, -3080), V(300, -360, -3400),
                    V(-200, 0, -3780), V(300, 0, -4200), V(-150, 0, -4500), V(-300, 102, -4560), V(-100, 8, -4960), V(30, 0, -5200), V(-820, 0, -5000),
                    // The crew's quarters, right aft.
                    V(-200, 0, -10800), V(200, 0, -11300), V(250, 180, -10800), V(-200, 180, -10760), V(-250, 360, -11250), V(-300, 360, -10800), V(300, 360, -10700),
                    // The deck cargo, then down among the engine, where the doctor and two colleagues look after it.
                    V(0, 0, -5600), V(620, 0, -5900), V(0, 0, -6180), V(-260, -420, -7330), V(300, -420, -7760), V(-60, -420, -7900), V(-630, -199, -7450), V(630, -199, -7700), V(430, -420, -7000), V(-430, -420, -8150),
                    V(-200, 0, -8790), V(0, 0, -9500), V(-620, 0, -9450), V(250, 0, -10250), V(-300, 0, -10250),
                },
                looks = new[] { 11, 10, 22, 10, 10, 11, 10, 10, 22, 11, 10, 22, 11, 10, 10, 22, 11, 22, 10, 11, 10, 22, 11, 10, 22, 10, 11, 10, 10, 22, 10, 11, 10, 22, 12, 12, 12, 11, 10, 22, 11, 10, 22, 10, 12, 11 },
                guns = new[] { (WeaponKind.Rifle, V(-100, 8, -330)) },
                secrets = new[] { ("Harpoon", V(0, 0, 1290)) },
                // One at the bottom of the hold; one on the gallery over the engine, where the doctor left it.
                locks = new Lock[]
                {
                    new()
                    {
                        piece = Piece.Hand, whose = "THE FIRST MATE", hint = "HE WENT DOWN INTO THE HOLD TO COUNT THEM. HE WAS COUNTED", at = V(560, -360, -3060), gate = V(50, 0, -5357), wide = 150, high = 130,
                        ambush = new[] { (22, V(60, -360, -2950)), (10, V(-200, 0, -2850)), (10, V(460, 0, -2850)), (11, V(-430, -360, -2900)), (22, V(100, -360, -3580)), (10, V(740, 0, -3500)) },
                    },
                    new()
                    {
                        piece = Piece.Eye, whose = "THE HELMSMAN", hint = "THE DOCTOR HAS IT. ENGINE ROOM, UP ON THE GALLERY", at = V(-630, -199, -7960), gate = V(0, 0, -10507), wide = 120, high = 118,
                        ambush = new[] { (22, V(-630, -199, -7200)), (10, V(300, -199, -7910)), (11, V(-200, -420, -8200)), (10, V(180, -420, -7850)), (22, V(-200, 0, -8790)), (10, V(620, 0, -9450)), (12, V(250, 0, -9500)) },
                    },
                },
                hearts = new[] { V(790, -420, -8350) },
                calls = new[]
                {
                    (0f, "GOOD EVENING, CREW. TOM MORROW HERE. WE SEEM TO HAVE BROUGHT HIM WITH US"),
                    (1500f, "A REMINDER THAT CARGO IS NOT TO BE ENGAGED IN CONVERSATION"),
                    (2900f, "IF YOU ARE IN THE HOLD, PLEASE DON'T COUNT THEM. WE'VE HAD COMPLAINTS"),
                    (4200f, "OVERTIME IS NOT PAID FOR DYING. IT'S IN THE HANDBOOK"),
                    (6350f, "ENGINE ROOM STAFF ARE REMINDED THAT SHE CAN HEAR YOU"),
                    (7900f, "ANYBODY FEELING WELL SHOULD REPORT TO THE DOCTOR AT ONCE"),
                    (10450f, "THERE IS ONE LIFEBOAT. THERE WAS ONE LIFEBOAT. GOODNIGHT, EVERYBODY"),
                },
                mood = new Mood
                {
                    fog = new(0.13f, 0.16f, 0.19f), top = new(0.025f, 0.032f, 0.045f), cloud = new(0.17f, 0.2f, 0.25f), sun = new(0.62f, 0.74f, 0.92f), sunPower = 1.7f, sunWay = V(-0.4f, -1, -0.5f),
                    sky = new(0.42f, 0.49f, 0.58f), ground = new(0.17f, 0.185f, 0.2f), lamp = new(1, 0.78f, 0.52f), lampPower = 6.5f, hands = new(0.85f, 0.9f, 1), wet = 1,
                },
                build = BuildShip,
            },
            City(),
            MorrowsTower(),
        }, Manned);

        /// With everybody who's lying in wait added on the end.
        static Level Manned(Level level)
        {
            foreach (var plan in level.locks)
            {
                plan.first = level.hunters.Length;
                System.Array.Resize(ref level.hunters, plan.first + plan.ambush.Length);
                System.Array.Resize(ref level.looks, level.hunters.Length);
                for (var i = 0; i < plan.ambush.Length; i++) (level.looks[plan.first + i], level.hunters[plan.first + i]) = plan.ambush[i];
            }
            return level;
        }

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
            if (All[index].exit is { } exit && All[index].way != null) b.Model(All[index].way, exit);
            b.Finish();
            return b;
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
            foreach (var (x, y, z, size) in new[] { (-600, 150, -800, 240), (430, 150, -1500, 200), (-1100, 150, -1100, 260), (0, 150, -3400, 220), (1300, 150, -2400, 240), (-500, 150, -4600, 300) })
                b.Box(V(x - size / 2, y, z + size / 2), V(x + size / 2, y + 40, z - size / 2), Surface.Hazard, Surface.Plates, false);
            b.Thing("Barrel", V(330, 0, 160), new(30, 46, 30));
            b.Thing("Tyres", V(-330, 0, 120), new(42, 43, 42));
        }

        /// Half her width, where the bow starts to narrow and how long it takes, where the hold is, the house, and the stern.
        const float Beam = 900, Shoulder = 500, Prow = 920, HoldFrom = -2050, HoldTo = -3650, Deep = 360, House = -5500, HouseEnd = -6600, Storey = 180;
        /// How much further aft the house stands than it's drawn, the stern, and the engine room between two hatches.
        const float Aft = 5000, Stern = -12150, Engines = -6300, EnginesEnd = -8700, Bilge = 420, Stuffy = 700;

        /// The Good Morrow, bow to stern: the foredeck, stacks of containers, down through an open hold and up again, under
        /// her crane, more stacks, down again to the engine that drives her, and up through the crew's quarters to the wheel.
        static void BuildShip(LevelBuilder b)
        {
            const float side = 640;
            b.Sea(V(-7000, -420, 5200), V(7000, -420, -16500), 1, 330, new Vector4(Beam, -Shoulder, Prow, -Stern));

            // The hull, solid but for the hold.
            b.Box(V(-Beam, -520, Shoulder), V(Beam, 0, HoldFrom), Surface.Hull, Surface.Deck, false);
            b.Ground(V(-Beam, -520, HoldTo), V(Beam, 0, Stern), Surface.Hull, Surface.Deck,
                (V(-Stuffy, -Bilge, Engines), V(Stuffy, -24, EnginesEnd)), (V(-150, -24, Engines), V(150, 0, Engines - 700)), (V(-150, -24, EnginesEnd + 700), V(150, 0, EnginesEnd)),
                (V(Stuffy, -Bilge, -8290), V(Stuffy + 150, -Bilge + 110, -8420)));
            foreach (var s in new[] { -1, 1 }) b.Box(V(s * side, -520, HoldFrom), V(s * Beam, 0, HoldTo), Surface.Hull, Surface.Deck, false);
            b.Box(V(-side, -520, HoldFrom), V(side, -Deep, HoldTo), Surface.Hull, Surface.Deck, false);
            b.Bow(Beam, Shoulder, Prow, -520, 46);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * (Beam - 14), 0, Shoulder), V(s * Beam, 46, Stern), Surface.Hull, Surface.Hull, false);
                b.Trim(V(s * (Beam - 20), 46, Shoulder), V(s * (Beam + 5), 51, Stern), Surface.Planks, Surface.Planks);
                b.Trim(V(s * Beam, -28, Shoulder), V(s * (Beam + 7), -16, Stern), Surface.Hull, Surface.Hull);
                for (var z = Shoulder - 60; z > Stern; z -= 160) b.Trim(V(s * (Beam - 34), 0, z + 3), V(s * (Beam - 14), 40, z - 3), Surface.Hull, Surface.Hull);
                b.Solid(V(s * Beam, 0, Shoulder), V(s * (Beam + 60), 2200, Stern));
                // Where it's safe to walk, somebody thought.
                b.Trim(V(s * 742, 0, -90), V(s * 748, 0.7f, House - Aft), Surface.Hazard, Surface.Hazard);
            }
            b.Box(V(-Beam, 0, Stern), V(Beam, 46, Stern - 14), Surface.Hull, Surface.Hull, false);
            b.Solid(V(-Beam, 0, Stern), V(Beam, 2200, Stern - 60));

            // The foredeck, and the wall that keeps the sea off the cargo.
            foreach (var s in new[] { -1, 1 })
            {
                b.Thing("Windlass", V(s * 270, 0, 800), new(236, 84, 96));
                b.Thing("Bitts", V(s * 640, 0, 640), new(84, 40, 38), 90);
                b.Thing("Bitts", V(s * 790, 0, 330), new(84, 40, 38), 90);
                b.Thing("Cowl", V(s * 420, 0, 430), new(34, 92, 34), 180);
                for (var k = 0; k < 6; k++) // swept back from the middle
                {
                    float x = 130 + 100 * k, z = 190 - 22 * k;
                    b.Box(V(s * x, 0, z + 6), V(s * (x + 100), 104, z - 6), Surface.Hull, Surface.Hull);
                    b.Trim(V(s * x, 104, z + 9), V(s * (x + 100), 109, z - 9), Surface.Hazard, Surface.Hazard);
                    b.Trim(V(s * (x + 96), 0, z - 6), V(s * (x + 100), 90, z - 40), Surface.Hull, Surface.Hull);
                }
            }
            b.Model("Foremast", V(0, 0, 420), 180);
            b.Solid(V(-24, 0, 444), V(24, 660, 396), true);
            b.Light(V(0, 396, 380));
            b.Light(V(0, 560, 380));

            // The cargo. Across a bay, a figure is how many high, c one that's open at both ends, and a dot a way through.
            var bays = 0;
            void Bay(float z, string stacks)
            {
                bays++;
                for (var i = 0; i < stacks.Length; i++)
                {
                    float x = (i - (stacks.Length - 1) / 2) * 100;
                    if (stacks[i] == 'c') b.Carriage(x, z);
                    else if (stacks[i] != '.') b.Containers(x, z, stacks[i] - '0', (i * 3 + bays) % 4);
                }
                // What it's all lashed down to.
                foreach (var end in new[] { z + 250, z - 250 }) b.Trim(V(-750, 0, end + 6), V(750, 3, end - 6), Surface.Plates, Surface.Plates);
            }
            Bay(-330, ".233.1c..233.2.");
            Bay(-930, "23.c33.1..3c.21");
            Bay(-1530, ".3321..33.c.331");
            Bay(-4500, "3.c21..33.1.c32");
            Bay(-5090, ".33..3c..2.321.");
            foreach (var (x, y, z, size) in new[]
            {
                (-300, 0, -200, 64), (-300, 0, -262, 48), (60, 0, -480, 64), (-690, 0, -640, 64), (110, 0, -1090, 64), (110, 0, -1026, 48), (-120, 0, -760, 64), (470, 0, -1230, 64), (-250, 0, -1880, 80), (-170, 0, -1890, 64), (610, 0, -1920, 64),
                (-560, -360, -2830, 64), (-200, -360, -2170, 64), (-196, -296, -2170, 48), (160, -360, -2860, 80), (580, -360, -2790, 64), (-640, 0, -3790, 64), (560, 0, -3800, 80), (-100, 0, -4180, 64), (-560, 0, -4640, 48), (-290, 0, -4960, 64), (120, 0, -5240, 64), (700, 0, -5160, 64),
            }) b.Crate(x, y, z, size);
            void Cargo(float x, float y, float z, float yaw) => b.Thing("Cargo", V(x, y, z), new(50, 84, 48), yaw);
            Cargo(330, 0, -1880, 170);
            Cargo(400, 0, -1870, 190);
            Cargo(-420, 0, -4960, 165);

            // A bulkhead, where the crew's end begins.
            b.Barrier(-5350, -Beam + 14, Beam - 14, All[4].locks[0], 320, Surface.Hull, Surface.Hull);
            foreach (var x in new[] { -560, 560 }) b.Picture("Door", V(x, 62, -5350), Vector3.back, 66);

            // The hold: three of its covers are off and one has fallen in. Forty, standing, and nobody has been down to look.
            foreach (var z in new[] { HoldFrom + 7, HoldTo - 7 }) b.Trim(V(-side - 14, 0, z + 7), V(side + 14, 9, z - 7), Surface.Hazard, Surface.Hazard);
            foreach (var s in new[] { -1, 1 }) b.Trim(V(s * side, 0, HoldFrom), V(s * (side + 14), 9, HoldTo), Surface.Hazard, Surface.Hazard);
            b.Slope(V(-430, -Deep, HoldFrom - 700), V(-430, 0, HoldFrom), 220, Surface.Deck);
            b.Slope(V(430, -Deep, HoldTo + 700), V(430, 0, HoldTo), 220, Surface.Deck);
            b.Box(V(-side, -18, -2790), V(side, 0, -2910), Surface.Plates, Surface.Grating, false);
            foreach (var s in new[] { -1, 1 })
            {
                foreach (var z in new[] { -2796, -2904 }) b.Trim(V(-side, 0, z + 2), V(side, 5, z - 2), Surface.Plates, Surface.Plates);
                b.Pillar(s * 200, -Deep, -2850, Deep - 18);
                for (var z = HoldFrom - 100; z > HoldTo; z -= 200) b.Trim(V(s * (side - 16), -Deep, z + 6), V(s * side, 0, z - 6), Surface.Hull, Surface.Hull);
                foreach (var z in new[] { -2300, -3300 }) b.Hang(V(s * 600, -70, z));
                b.Hang(V(s * 330, -22, -2850));
            }
            foreach (var (x, z, count) in new[] { (-60, -2420, 2), (40, -2420, 3), (140, -2420, 1), (330, -2420, 3), (570, -2420, 2), (-570, -3290, 3), (-470, -3290, 1), (-270, -3290, 2), (0, -3290, 3), (100, -3290, 2) }) b.Containers(x, z, count, Mathf.Abs(x / 10 + count) % 4, false, -Deep);
            foreach (var (x, z, yaw) in new[] { (230, -2290, 180), (236, -2360, 172), (224, -2440, 187), (232, -2520, 180), (460, -2300, 200), (466, -2420, 175), (-160, -3150, 180), (-150, -3230, 168), (-166, -3320, 184), (-80, -3420, 180), (-370, -3200, 192), (-376, -3300, 180), (200, -3480, 178), (-240, -2700, 150) }) Cargo(x, -Deep, z, yaw);
            foreach (var s in new[] { -1, 1 }) b.Pillar(s * 130, 0, HoldFrom + 40, 200);
            b.Trim(V(-140, 200, HoldFrom + 46), V(140, 212, HoldFrom + 34), Surface.Plates, Surface.Plates);
            b.Model("SignHold", V(0, 200, HoldFrom + 40), 180, 1.2f);

            // Her crane, with a load still on it.
            const float crane = -3990;
            b.Model("Crane", V(0, 0, crane));
            b.Solid(V(-860, 640, crane + 60), V(860, 720, crane - 60), true);
            b.Solid(V(264, 140, crane + 66), V(396, 380, crane - 66));
            foreach (var s in new[] { -1, 1 })
            {
                foreach (var z in new[] { crane + 118, crane - 118 }) b.Solid(V(s * 850, 0, z + 26), V(s * 790, 620, z - 26), true);
                b.Trim(V(s * 814, 0, HoldTo - 30), V(s * 826, 5, House + 40), Surface.Plates, Surface.Plates);
            }
            foreach (var (x, z) in new[] { (-866, -40), (866, -640), (-866, -1240), (866, -1840), (-866, -2700), (866, -3300), (-866, -4300), (866, -4800), (-866, -5380), (866, -6000), (-866, -6600), (866, -7200), (-866, -8000), (866, -8600), (-866, -9200), (866, -9800), (-866, -10380) }) b.Lamp(x, z, 230);
            foreach (var (x, z) in new[] { (-700, -1840), (700, -3730), (690, -4210) }) b.Thing("Cowl", V(x, 0, z), new(34, 92, 34), x < 0 ? 150 : 200);

            BuildEngines(b, Bay);
            b.along = Aft;
            BuildHouse(b);
            b.along = 0;
        }

        /// Between the last of the cargo and the house: boxcars lashed down on deck, a hatch, and under it the engine, which is
        /// a heart. The casing over it shuts off the deck, so there's no other way aft.
        static void BuildEngines(LevelBuilder b, System.Action<float, string> bay)
        {
            foreach (var s in new[] { -1, 1 })
            {
                for (var z = -5480; z >= -6200; z -= 240) b.Model("Track", V(s * 480, 0, z), 90);
                b.Wagon("Boxcar", s * 480, -5850, 150, 80, s > 0);
                foreach (var z in new[] { -5450, -5850, -6250 }) b.Trim(V(s * 400, 0, z + 5), V(s * 560, 9, z - 5), Surface.Plates, Surface.Plates);
            }
            b.Containers(-190, -5760, 2, 1);
            b.Containers(200, -5990, 1, 3);
            foreach (var (x, y, z, size) in new[] { (80, 0, -5480, 64), (-90, 0, -6120, 48), (-740, 0, -6160, 64), (720, 0, -6700, 80), (-640, 0, -7150, 64), (-700, 0, -8100, 64), (620, 0, -8250, 64), (330, 0, -8780, 64), (-60, 0, -9400, 64), (110, 0, -10280, 64), (-560, 0, -10330, 80) }) b.Crate(x, y, z, size);
            foreach (var (x, z) in new[] { (420, -6700), (-420, -7000), (-420, -8300), (440, -8500), (0, -7240), (0, -7780) }) b.Thing("Cowl", V(x, 0, z), new(34, 92, 34), x < 0 ? 150 : 200);
            bay(-9110, "2.c31..13.2.c.3");
            bay(-9890, ".3.23.c3..31.2.");

            // The casing, with her second funnel on it. Nobody gets round it, or over.
            const float casing = 400;
            b.Box(V(-Beam + 14, 0, -7350), V(Beam - 14, casing, -7650), Surface.Cabin, Surface.Deck);
            b.Trim(V(-Beam + 14, casing - 6, -7340), V(Beam - 14, casing + 4, -7660), Surface.Hull, Surface.Hull);
            b.Solid(V(-Beam, casing, -7360), V(Beam, 2200, -7640));
            b.Model("Funnel", V(0, casing, -7500), 180, 1.2f);
            foreach (var (z, face) in new[] { (-7350, Vector3.back), (-7650, Vector3.forward) })
            {
                foreach (var x in new[] { -500, 500 }) b.Picture("Door", V(x, 62, z), face, 66);
                for (var x = -780; x <= 780; x += 120) b.Picture(x % 360 == 0 ? "WindowDark" : "WindowLit", V(x, 250, z), face, 44);
            }

            // The hatches, and what's down them.
            foreach (var (z, end) in new[] { (Engines, Engines - 700), (EnginesEnd + 700, EnginesEnd) })
            {
                foreach (var s in new[] { -1, 1 })
                {
                    b.Trim(V(s * 150, 0, z), V(s * 164, 9, end), Surface.Hazard, Surface.Hazard);
                    b.Pillar(s * 176, 0, (z == Engines ? Engines : EnginesEnd) + 26, 200);
                }
                var shut = z == Engines ? end : z; // the end you'd fall in at
                b.Trim(V(-164, 0, shut + 7), V(164, 9, shut - 7), Surface.Hazard, Surface.Hazard);
                b.Trim(V(-190, 200, (z == Engines ? Engines : EnginesEnd) + 32), V(190, 212, (z == Engines ? Engines : EnginesEnd) + 20), Surface.Plates, Surface.Plates);
            }
            b.Model("SignEngine", V(0, 200, Engines + 26), 180, 1.2f);
            b.Slope(V(0, -Bilge, Engines - 700), V(0, 0, Engines), 220, Surface.Deck);
            b.Slope(V(0, -Bilge, EnginesEnd + 700), V(0, 0, EnginesEnd), 220, Surface.Deck);
            const float heart = -7500, walk = -Bilge + 221;
            Engine.Put(b.root, V(0, -Bilge, heart));
            b.Solid(V(-150, -Bilge, heart + 130), V(150, -Bilge + 34, heart - 130));
            b.Solid(V(-124, -Bilge + 34, heart + 112), V(124, -24, heart - 112), true);
            b.Solid(V(-80, -Bilge + 34, heart + 162), V(80, -Bilge + 98, heart + 112), true);
            b.Solid(V(-262, -Bilge, heart + 110), V(-184, -60, heart + 32), true); // the hoses down the sides
            b.Solid(V(186, -Bilge, heart - 44), V(264, -60, heart - 122), true);
            foreach (var s in new[] { -1, 1 })
            {
                // Galleries, and a way across behind it.
                b.Stairs(s * 630, -6480, 17, 13, 120, -Bilge);
                b.Box(V(s * 565, walk - 10, -7056), V(s * Stuffy, walk, -8080), Surface.Grating, Surface.Grating, false);
                foreach (var y in new[] { 18, 38 }) b.Trim(V(s * 565, walk + y, -7056), V(s * 569, walk + y + 3, -7860), Surface.Plates, Surface.Plates);
                for (var z = -7060; z >= -7860; z -= 100) b.Trim(V(s * 565, walk, z + 2), V(s * 569, walk + 40, z - 2), Surface.Plates, Surface.Plates);
                foreach (var z in new[] { -7200, -7560, -7920 }) b.Trim(V(s * 572, -Bilge, z + 5), V(s * 582, walk - 10, z - 5), Surface.Plates, Surface.Plates);
                b.Trim(V(0, walk + 38, -7866), V(s * 567, walk + 41, -7863), Surface.Plates, Surface.Plates);
                b.Pillar(s * 300, -Bilge, -7910, 211);
                // Boilers, and what goes between them and everything else.
                foreach (var z in new[] { -6620, -8355 })
                {
                    b.Model("Furnace", V(s * 420, -Bilge, z), 180, 0.55f);
                    b.Solid(V(s * 420 - 90, -Bilge, z + 90), V(s * 420 + 90, -110, z - 90), true);
                    b.Light(V(s * 420, -Bilge + 60, z + 150));
                }
                for (var z = -6500; z > EnginesEnd; z -= 300) b.Trim(V(s * (Stuffy - 14), -Bilge, z + 6), V(s * Stuffy, -24, z - 6), Surface.Hull, Surface.Hull);
                for (var z = -7000; z > EnginesEnd + 100; z -= 420) b.Model("Pipes", V(s * (Stuffy - 26), -120, z), 90);
                foreach (var z in new[] { -6900, -7500, -8080 }) b.Hang(V(s * 380, -34, z));
                // Where the doctor's patients wait.
                foreach (var z in new[] { -7250, -7700 })
                {
                    b.Box(V(s * 390 - 26, -Bilge + 30, z + 50), V(s * 390 + 26, -Bilge + 35, z - 50), Surface.Plates, Surface.Concrete, false);
                    foreach (var x in new[] { -20, 20 }) foreach (var end in new[] { -44, 44 }) b.Trim(V(s * 390 + x - 2, -Bilge, z + end + 2), V(s * 390 + x + 2, -Bilge + 30, z + end - 2), Surface.Plates, Surface.Plates);
                    b.Model("Parcel", V(s * 390, -Bilge + 35, z), 90);
                    b.Model("Jars", V(s * 390 + 60, -Bilge, z + 20), z);
                }
            }
            b.Box(V(-565, walk - 10, -7863), V(565, walk, -7957), Surface.Grating, Surface.Grating, false);
            b.Hang(V(0, -34, -7090));
            b.Crate(-330, -Bilge, -6900, 64);
            b.Crate(250, -Bilge, -8080, 64);
            b.Thing("Barrel", V(-560, -Bilge, -8240), new(30, 46, 30), 40);
            foreach (var (x, y, z, yaw) in new[] { (270, -Bilge, -6980, 180), (330, -Bilge, -6860, 170), (-640, 0f, -8850, 160), (560, 0f, -10330, 190) }) b.Thing("Cargo", V(x, y, z), new(50, 84, 48), yaw);
        }

        /// Where the crew live, and on top of it the bridge. Two floors indoors, with a stair at the back of each.
        static void BuildHouse(LevelBuilder b)
        {
            const float wide = 620, wall = 14, front = House, back = HouseEnd, middle = -6000, foot = -6110, head = -6410, bridge = 2 * Storey, bridgeEnd = -5960;
            // Walls with doorways in them: each (from, to), 118 high.
            void Wall(float z, float y, float high, params (float from, float to)[] doors)
            {
                var x = -wide;
                foreach (var (from, to) in doors)
                {
                    b.Box(V(x, y, z), V(from, y + high, z - wall), Surface.Cabin, Surface.Cabin, false);
                    b.Box(V(from, y + 118, z), V(to, y + high, z - wall), Surface.Cabin, Surface.Cabin, false);
                    foreach (var jamb in new[] { from, to }) b.Trim(V(jamb - 4, y, z + 3), V(jamb + 4, y + 122, z - wall - 3), Surface.Hull, Surface.Hull);
                    b.Trim(V(from, y + 116, z + 3), V(to, y + 122, z - wall - 3), Surface.Hull, Surface.Hull);
                    x = to;
                }
                b.Box(V(x, y, z), V(wide, y + high, z - wall), Surface.Cabin, Surface.Cabin, false);
            }
            // A floor above `y`, with a hole for the stair, and the stair.
            void Stair(float x0, float x1, float y)
            {
                float low = y + Storey - 14, high = y + Storey;
                b.Box(V(-wide - 16, low, front + 16), V(wide + 16, high, foot), Surface.Cabin, y > 0 ? Surface.Deck : Surface.Planks, false);
                b.Box(V(-wide - 16, low, head), V(wide + 16, high, back - 16), Surface.Cabin, y > 0 ? Surface.Deck : Surface.Planks, false);
                b.Box(V(-wide - 16, low, foot), V(x0, high, head), Surface.Cabin, y > 0 ? Surface.Deck : Surface.Planks, false);
                b.Box(V(x1, low, foot), V(wide + 16, high, head), Surface.Cabin, y > 0 ? Surface.Deck : Surface.Planks, false);
                for (var k = 0; k < 10; k++)
                    b.Box(V(x0, y, foot - 30 * k), V(x1, y + 18 * (k + 1), foot - 30 * (k + 1)), Surface.Cabin, Surface.Grating, false);
                foreach (var x in new[] { x0, x1 }) // a rail round the hole
                {
                    b.Trim(V(x - 2, high + 36, foot), V(x + 2, high + 40, head), Surface.Plates, Surface.Plates);
                    for (var z = foot; z >= head; z -= 90) b.Trim(V(x - 2, high, z + 2), V(x + 2, high + 36, z - 2), Surface.Plates, Surface.Plates);
                }
                b.Trim(V(x0, high + 36, foot + 2), V(x1, high + 40, foot - 2), Surface.Plates, Surface.Plates);
            }
            Stair(380, 580, 0);
            Stair(-580, -380, Storey);
            for (var k = 0; k < 2; k++)
            {
                var y = k * Storey;
                // One way in, and it's locked.
                if (k == 0) Wall(front, y, Storey - 14, (-60, 60));
                else Wall(front, y, Storey - 14);
                Wall(middle, y, Storey - 14, (-340, -230), (230, 340));
                Wall(back + wall, y, Storey - 14);
                foreach (var s in new[] { -1, 1 })
                {
                    b.Box(V(s * wide, y, front), V(s * (wide - wall), y + Storey - 14, back), Surface.Cabin, Surface.Cabin, false);
                    b.Trim(V(s * (wide + 16), y + Storey - 20, front + 18), V(s * (wide + 20), y + Storey + 3, back - 18), Surface.Hull, Surface.Hull);
                    for (var z = front - 110; z > back; z -= 170) b.Picture((Mathf.RoundToInt(z) / 10 + k) % 3 == 0 ? "WindowDark" : "WindowLit", V(s * wide, y + 96, z), Vector3.right * s, 44);
                    for (var x = 130; x < wide; x += 100)
                        if (k == 0 && x is > 300 and < 460) b.Picture("Door", V(s * 390, 62, front), Vector3.back, 66);
                        else b.Picture((x / 10 + k) % 4 == 0 ? "WindowDark" : "WindowLit", V(s * x, y + 96, front), Vector3.back, 44);
                }
                b.Trim(V(-wide - 20, y + Storey - 20, front + 20), V(wide + 20, y + Storey + 3, front + 16), Surface.Hull, Surface.Hull);
            }
            // Nobody gets round the sides of it.
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * wide, 0, back + 60), V(s * (Beam - 14), Storey - 14, back + 46), Surface.Cabin, Surface.Cabin, false);
                b.Solid(V(s * (wide + 16), Storey - 14, back + 60), V(s * Beam, 2200, back + 46));
                b.Picture("Door", V(s * 760, 62, back + 60), Vector3.back, 66);
                b.Model("Lifebuoy", V(s * 240, 72, front + 1), 180);
                b.Model("Lifebuoy", V(s * 850, 90, back + 61), 180);
            }
            // Nor up on to its roof from outside, and down the stairs.
            b.Solid(V(-wide - 30, bridge, front + 30), V(wide + 30, 2200, front + 20));
            foreach (var s in new[] { -1, 1 }) b.Solid(V(s * (wide + 20), bridge, front + 30), V(s * (wide + 30), 2200, back + 46));
            b.Model("SignBridge", V(0, 182, front + 24), 180);
            b.Model("Nameplate", V(0, 300, front + 3), 180, 0.6f);

            // The mess, and the bunks over it.
            foreach (var (x, z) in new[] { (-330, -5700), (-130, -5700), (130, -5700), (330, -5700), (-330, -5880), (330, -5880) })
            {
                b.Box(V(x - 60, 26, z + 17), V(x + 60, 32, z - 17), Surface.Planks, Surface.Planks, false);
                b.Box(V(x - 6, 0, z + 6), V(x + 6, 26, z - 6), Surface.Plates, Surface.Plates, false);
                foreach (var s in new[] { -1, 1 }) b.Box(V(x - 56, 0, z + s * 34 + 6), V(x + 56, 16, z + s * 34 - 6), Surface.Plates, Surface.Planks, false);
            }
            b.Containers(-300, -6300, 1, 2);
            b.Crate(-120, 0, -6480, 64);
            b.Crate(120, 0, -6130, 64);
            b.Thing("Barrel", V(-560, 0, -6100), new(30, 46, 30), 40);
            b.Thing("Barrel", V(560, 0, -5560), new(30, 46, 30), 200);
            foreach (var s in new[] { -1, 1 })
                foreach (var x in new[] { 150, 330, 510 })
                    foreach (var y in new[] { Storey + 14, Storey + 74 })
                    {
                        b.Box(V(s * x - 20, y, front - 24), V(s * x + 20, y + 6, front - 104), Surface.Plates, Surface.Planks, false);
                        b.Trim(V(s * x - 18, y + 6, front - 26), V(s * x + 18, y + 12, front - 100), Surface.Concrete, Surface.Concrete);
                        foreach (var z in new[] { front - 24, front - 104 }) b.Trim(V(s * x - 22, Storey, z + 2), V(s * x - 18, Storey + 90, z - 2), Surface.Plates, Surface.Plates);
                    }
            b.Box(V(-7, Storey, middle - wall), V(7, bridge - 14, back + wall), Surface.Cabin, Surface.Cabin, false);
            b.Crate(200, Storey, -6200, 48);
            b.Crate(-120, Storey, -6480, 64);
            foreach (var (x, y, z) in new[] { (-200, 160, -5780), (200, 160, -5780), (0, 160, -6300), (480, 160, -5560), (0, 340, -5780), (300, 340, -6250), (-300, 340, -6250), (0, 516, -5800) }) b.Hang(V(x, y, z));

            // The bridge: a roof on posts, with the glass long gone. One wheel, and nobody at it.
            foreach (var (low, high) in new[] { (0f, 42f), (128f, 156f) })
            {
                b.Box(V(-wide, bridge + low, front), V(wide, bridge + high, front - wall), Surface.Cabin, Surface.Hull, false);
                foreach (var s in new[] { -1, 1 }) b.Box(V(s * wide, bridge + low, front), V(s * (wide - wall), bridge + high, bridgeEnd), Surface.Cabin, Surface.Hull, false);
            }
            for (var x = -wide; x <= wide - 20; x += 122) b.Box(V(x, bridge + 42, front), V(x + 10, bridge + 128, front - wall), Surface.Cabin, Surface.Cabin, false);
            foreach (var s in new[] { -1, 1 })
                for (var z = front; z > bridgeEnd; z -= 112) b.Box(V(s * wide, bridge + 42, z), V(s * (wide - wall), bridge + 128, z - 10), Surface.Cabin, Surface.Cabin, false);
            Wall(bridgeEnd, bridge, 156, (-440, -340), (-60, 60), (340, 440));
            b.Box(V(-wide - 40, bridge + 156, front + 40), V(wide + 40, bridge + 170, bridgeEnd - 30), Surface.Cabin, Surface.Deck, false);
            b.Trim(V(-wide - 44, bridge + 150, front + 44), V(wide + 44, bridge + 160, front + 38), Surface.Hull, Surface.Hull);
            b.Thing("Console", V(0, bridge, front - 44), new(300, 46, 32));
            foreach (var s in new[] { -1, 1 }) b.Thing("Aerial", V(s * 420, bridge + 170, -5760), new(20, 130, 20), 30);
            b.Solid(V(-22, bridge, Helm.z + 24), V(22, bridge + 70, Helm.z - 24));

            // The deck behind it, with one lifeboat too few.
            b.Model("Funnel", V(170, bridge, -6330), 180);
            b.Solid(V(75, bridge, -6210), V(265, bridge + 300, -6450), true);
            b.Model("Lifeboat", V(wide + 6, bridge, -6240));
            b.Model("Davits", V(-wide - 6, bridge, -6240), 180);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * (wide + 14), bridge, bridgeEnd), V(s * (wide + 8), bridge + 40, back - 14), Surface.Cabin, Surface.Hull, false);
                b.Solid(V(s * (wide + 16), bridge + 40, bridgeEnd), V(s * (wide + 60), 2200, back));
                b.Thing("Cowl", V(s * 540, bridge, -6520), new(34, 92, 34), 180 + s * 30);
            }
            b.Box(V(-wide - 14, bridge, back - 8), V(wide + 14, bridge + 40, back - 14), Surface.Cabin, Surface.Hull, false);
            b.Solid(V(-wide - 60, bridge + 40, back - 14), V(wide + 60, 2200, back - 60));
        }
    }
}
