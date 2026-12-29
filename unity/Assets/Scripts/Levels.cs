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
        /// 4-6 neighbours, 7 the association, 8 and 9 the staff in their robes: one with a knife, one with a clipboard, who runs;
        /// 10 a sailor, 11 a deckhand.
        public int[] looks;
        /// The way out is open from the start: nobody here has to die.
        public bool flee;
        public Vector3[] hunters, dummies = { };
        /// Guns lying about, waiting for you.
        public (WeaponKind gun, Vector3 at)[] guns = { };
        /// The odd weapons, hidden: each stands in for the usual one of its kind.
        public (WeaponKind gun, Vector3 at)[] secrets = { };
        /// Spare hearts, hidden too: each makes you a little harder to kill, until you start again.
        public Vector3[] hearts = { };
        public int Hidden => secrets.Length + hearts.Length;
        public Mood mood;
        public System.Action<LevelBuilder> build;
        /// What stands at the way out, what you're told once it's open, and what it says when you've taken it.
        public string way = "ExitPad", leave = "THEY'RE ALL DEAD. GET OUT", done = "YOU GOT OUT";
        /// The loudspeakers: how far along each announcement comes, and what it says.
        public (float z, string words)[] calls = { };
        /// Rain, lightning, and a floor that jumps with the thunder.
        public bool storm;
    }

    /// The levels. Kill every hunter and the exit lights up; reach it to clear the level. Training is a
    /// test yard: hunters come back, and there's no exit.
    public static class Levels
    {
        public const int Training = 0, Forest = 1;
        /// The middle of the altar's foot.
        public static readonly Vector3 Altar = V(0, 0, 150);
        /// The steering wheel's foot, as the levels are drawn (-Z ahead).
        static readonly Vector3 Helm = new(0, 360, -5690);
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
                name = "THE FOREST", air = "Night", toll = "STAFF LET GO", blurb = "You died an hour ago. It didn't take. Everybody from head office is about to regret the catering.",
                spawn = V(0, 1, 78), exit = V(0, 0, -13300), leave = "NOBODY LEFT WHO'LL TRY IT. GET OUT",
                hunters = new[]
                {
                    V(-52, 0, 182), V(54, 0, 174), V(57, 0, 122), V(-58, 0, 128), V(-120, 0, 40), V(128, 0, 46), V(262, 0, -60), V(-160, 0, -150), V(150, 0, -330),
                    V(Trail(-1000), 0, -1000), V(Trail(-1450) + 50, 0, -1450), V(Trail(-1850), 0, -1850), V(Trail(-2350) - 40, 0, -2350), V(Trail(-2350) + 60, 0, -2420), V(Trail(-3300), 0, -3300), V(Trail(-3750) + 40, 0, -3750),
                    V(-200, 0, -4500), V(260, 0, -4800), V(-20, 0, -5250), V(-430, 102, -5000), V(150, 0, -4950), V(-190, 0, -12850), V(230, 0, -12900), V(40, 0, -12750),
                    // The quarry: along the terrace, and among the stones.
                    V(-720, -150, -7150), V(-720, -150, -7900), V(720, -150, -7250), V(-250, -300, -7060), V(200, -300, -7150), V(-60, -300, -7560), V(330, -300, -7700), V(-380, -300, -7900), V(120, -300, -7950),
                    // The staff retreat.
                    V(Trail(-8550), 0, -8550), V(-620, 0, -9300), V(620, 0, -9300), V(-120, 0, -9560), V(150, 0, -9620), V(-300, 0, -9900), V(320, 0, -9950), V(-620, 0, -10500), V(560, 0, -10440), V(-90, 0, -10350), V(100, 0, -10500),
                    V(Trail(-11300), 0, -11300), V(Trail(-11700) + 40, 0, -11700), V(Trail(-12100), 0, -12100),
                },
                looks = new[] { 8, 9, 8, 9, 9, 8, 9, 8, 9, 8, 9, 8, 8, 8, 8, 9, 8, 8, 9, 8, 8, 8, 8, 9, 8, 9, 8, 8, 9, 8, 8, 9, 8, 8, 8, 9, 9, 8, 8, 8, 9, 8, 8, 9, 8, 9, 8 },
                hearts = new[] { V(-700, -260, -2470), V(-330, -300, -8430) },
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
                spawn = V(0, 1, 950), exit = V(0, 0, -13450), flee = true, toll = "RESIDENTS KILLED",
                hunters = new[]
                {
                    V(-660, 12, Lot(0)), V(700, 12, Lot(0)), V(-700, 12, Lot(1)), V(660, 12, Lot(1)), V(-660, 12, Lot(2)), V(-700, 12, Lot(3)), V(660, 12, Lot(3)), V(700, 12, Lot(4)), V(-700, 12, Lot(5)), V(660, 12, Lot(5)),
                    V(-100, 0, -4250), V(-35, 0, -4180), V(35, 0, -4180), V(100, 0, -4250), V(-120, 0, -13040), V(-40, 0, -13040), V(40, 0, -13040), V(120, 0, -13040),
                    V(-660, 12, Lot(6)), V(700, 12, Lot(6)), V(-700, 12, Lot(7)), V(660, 12, Lot(7)),
                    // Dug in at the pool, and at the concert.
                    V(-600, -36, -8280), V(-1000, -120, -9050), V(-820, -120, -9250), V(-600, -120, -9100), V(-900, 0, -9660), V(850, 40, -8800), V(700, 0, -8500), V(1050, 0, -9100),
                    // Shopping.
                    V(860, 1, -10190), V(1200, 1, -10530), V(560, 1, -10700), V(1180, 1, -10998), V(-600, 0, -10500), V(-1000, 0, -10900), V(1415, 0, -11500), V(-640, 8, -12080),
                },
                looks = new[] { 4, 6, 5, 4, 6, 4, 5, 6, 5, 4, 7, 7, 7, 7, 7, 7, 7, 7, 6, 4, 5, 6, 7, 7, 7, 7, 7, 5, 4, 6, 5, 6, 4, 7, 4, 7, 7, 6 },
                hearts = new[] { V(-1290, -110, Lot(4) - 150), V(1250, 0, -11360) },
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
                name = "THE YARD", toll = "HANDLERS KILLED", blurb = "Where the company sends its parcels from. The parcels are breathing. Tom Morrow is leaving by sea.",
                spawn = V(0, 1, 1000), exit = V(0, 0, -12600), leave = "SHE'S CASTING OFF. GET ABOARD", done = "YOU MADE THE BOAT",
                hunters = new[]
                {
                    V(-90, 0, -340), V(130, 0, -430), V(60, 0, -1150), V(-700, 0, -1000), V(1030, 204, -800), V(-1010, 204, -1560), V(-200, 0, -2250), V(1050, 0, -2050),
                    V(-225, 0, -3300), V(675, 0, -3150), V(0, 300, -3900), V(-675, 0, -4400), V(450, 158, -4300),
                    V(-560, 64, -10900), V(400, 64, -11100), V(-400, 64, -11550), V(560, 64, -11600),
                    V(-120, 0, -12270), V(560, 0, -12400), V(90, 0, -12530),
                    // Returns, and up on its catwalks.
                    V(-600, 0, -5700), V(610, 0, -5900), V(200, 0, -6420), V(-1000, 0, -6650), V(-1390, 198, -6700), V(1390, 198, -6900), V(0, 198, -6500), V(1000, 0, -7080),
                    // Round the basin, some of them fishing.
                    V(-400, 0, -8000), V(700, 0, -8200), V(60, 0, -8750), V(-800, 0, -9300), V(500, 0, -9560), V(1100, 0, -9250), V(900, 0, -9800),
                },
                looks = new[] { 2, 3, 2, 2, 3, 3, 2, 2, 2, 2, 3, 2, 3, 2, 3, 2, 2, 2, 3, 2, 2, 3, 2, 2, 3, 2, 3, 2, 3, 2, 2, 3, 2, 2, 3 },
                guns = new[] { (WeaponKind.Revolver, V(168, 0, 150)) },
                secrets = new[] { (WeaponKind.Revolver, V(-1425, 0, -2150)) },
                hearts = new[] { V(-1050, -140, -9150) },
                mood = new Mood
                {
                    fog = new(0.38f, 0.38f, 0.36f), top = new(0.06f, 0.085f, 0.125f), cloud = new(0.8f, 0.62f, 0.42f), sun = new(1, 0.74f, 0.42f), sunPower = 2.7f, sunWay = V(0.8f, -0.5f, -0.3f),
                    sky = new(0.36f, 0.42f, 0.52f), ground = new(0.2f, 0.19f, 0.17f), lamp = new(1, 0.8f, 0.5f), hands = new(1, 0.97f, 0.92f), wet = 1,
                },
                build = BuildYard,
            },
            new()
            {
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
                looks = new[] { 11, 10, 11, 10, 10, 11, 10, 10, 11, 11, 10, 11, 11, 10, 10, 11, 11, 11, 10, 11, 10, 11, 11, 10, 11, 10, 11, 10, 10, 11, 10, 11, 10, 11, 12, 12, 12, 11, 10, 11, 11, 10, 11, 10, 12, 11 },
                guns = new[] { (WeaponKind.Rifle, V(-100, 8, -330)) },
                secrets = new[] { (WeaponKind.Knife, V(0, 0, 1290)) },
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
            new()
            {
                name = "THE ROOFTOPS", blurb = "You parked the ship in the middle of the city. Nobody has complained yet. The way out is the top of the clock tower.",
                spawn = V(0, 1, 700), exit = V(0, TowerHeight + 10, -6600),
                hunters = new[]
                {
                    V(0, 0, -1300), V(-150, 0, -2400), V(150, 0, -4600), V(-1000, 390, -1000), V(-1000, 670, -3200),
                    V(-900, 810, -4300), V(1000, 430, -200), V(1000, 710, -3000), V(1000, 610, -6200), V(-1200, 950, -5400),
                },
                looks = new[] { 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 },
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
            if (All[index].exit is { } exit) b.Model(All[index].way, exit);
            b.Finish();
            return b;
        }

        /// How far to one side the path through the forest has wandered by `z`.
        static float Trail(float z) => 250 * Mathf.Sin(z / 620) * Mathf.InverseLerp(-500, -1100, z) * Mathf.InverseLerp(-4500, -3900, z)
            // Round to the quarry's way in, from its way out, and on to the cars.
            - 720 * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-5700, -6400, z)) * (z > -7400 ? 1 : 0) + 720 * Mathf.SmoothStep(1, 0, Mathf.InverseLerp(-8380, -8900, z)) * (z < -7400 ? 1 : 0)
            + 260 * Mathf.Sin((z + 10900) / 450) * Mathf.InverseLerp(-10900, -11200, z) * Mathf.InverseLerp(-12400, -12000, z);

        /// A clearing with an altar, a path through the pines and over a ravine, the company's camp, the quarry where it
        /// gets its ancient stones, a staff retreat round a likeness of the chairman, and where they parked.
        static void BuildForest(LevelBuilder b)
        {
            const float edge = 1500, back = 900, end = -13700, near = -2600, far = -2920, deep = -260, rim = -6500, lip = -8300, shelf = -150, pit = -300;
            var random = new System.Random(13);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());

            // The ground, in two halves, and the bottom of the ravine between them. There's a hole in the ravine's near wall,
            // behind you as you cross, and an old working in the quarry's far one.
            b.Ground(V(-edge - 900, deep - 16, back + 700), V(edge + 900, 0, near), Surface.Dirt, Surface.Grass, (V(-760, deep, near + 210), V(-640, deep + 104, near)));
            b.Box(V(-edge - 900, deep - 16, far), V(edge + 900, 0, rim + 300), Surface.Dirt, Surface.Grass, false);
            b.Box(V(-edge - 900, deep - 16, lip - 300), V(edge + 900, 0, end - 900), Surface.Dirt, Surface.Grass, false);
            b.Ground(V(-edge - 900, pit - 40, rim + 300), V(edge + 900, 0, lip - 300), Surface.Concrete, Surface.Grass,
                (V(-800, shelf, rim), V(800, 0, lip)), (V(-600, pit, rim - 200), V(600, shelf, lip + 200)), (V(-385, pit, lip + 200), V(-275, pit + 100, lip - 200)));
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
            for (var z = -380f; z > -13500; z -= 130)
            {
                if (z < near + 90 && z > far || z < rim + 70 && z > lip - 60 || z < -9300 && z > -10800) continue;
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
            bool Clear(float x, float z) => new Vector2(x, z + 40).magnitude < 560 || new Vector2(x, z + 4850).magnitude < 780 || (z < -12300 && Mathf.Abs(x) < 620)
                || (Mathf.Abs(x) < 900 && z < rim + 90 && z > lip - 90) || new Vector2(x, z + 9900).magnitude < 960
                || Mathf.Abs(x - Trail(z)) < 170 || (z < near + 60 && z > far - 60) || (z < near + 160 && z > near && x > 0 && x < 760) || (z > far - 160 && z < far && x < -300 && x > -1100);
            for (var z = back - 40; z > end - 700; z -= 215)
                for (var x = -edge - 450f; x < edge + 500; x += 275)
                {
                    float px = x + Some(-95, 95), pz = z + Some(-85, 85);
                    if (!Clear(px, pz)) b.Pine(px, pz, Some(0.85f, 1.55f), Some(0, 360));
                }
            // Rocks shouldering up through it, to jump off or hide behind.
            foreach (var (x, z, size) in new[] { (-330, -820, 1.5f), (330, -1180, 1.9f), (-200, -1620, 1.3f), (360, -2020, 2.2f), (-420, -2300, 1.7f), (330, -3150, 1.6f), (-330, -3480, 2.1f), (270, -3900, 1.4f), (-560, 180, 1.6f), (540, 330, 1.8f),
                (-420, -5950, 1.8f), (330, -8480, 1.7f), (-330, -11250, 1.9f), (320, -11600, 1.5f), (-300, -12050, 2.1f) })
            {
                var at = V(x + Trail(z), -8, z);
                b.Model("Boulder", at, x * 7 % 360, size);
                b.Solid(at + new Vector3(-31, 0, -28) * size, at + new Vector3(31, 48, 28) * size);
            }
            b.Tufts(V(-edge, 0, back), V(edge, 0, near), 2100, 41);
            b.Tufts(V(-edge, 0, far), V(edge, 0, rim), 1750, 42);
            b.Tufts(V(-edge, 0, lip), V(edge, 0, end), 2500, 44);
            foreach (var s in new[] { -1, 1 }) b.Tufts(V(s * 820, 0, rim), V(s * edge, 0, lip), 500, 45 + s);
            b.Tufts(V(-edge, deep, near - 130), V(edge, deep, far + 130), 240, 43);

            void Torch(float x, float z, bool light = true, float y = 0)
            {
                b.Model("Torch", V(x, y, z), x * 13);
                b.Solid(V(x - 3, y, z + 3), V(x + 3, y + 84, z - 3));
                if (light) b.Light(V(x, y + 92, z));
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

            // The quarry. The firm has always made its own ancient stones: cut, stood up to weather, and sent out on pallets.
            b.Slope(V(-720, shelf, rim - 460), V(-720, 0, rim), 160, Surface.Dirt);
            b.Slope(V(-60, pit, -7420), V(-600, shelf, -7420), 150, Surface.Dirt);
            b.Slope(V(60, pit, -7820), V(600, shelf, -7820), 150, Surface.Dirt);
            b.Slope(V(720, shelf, lip + 460), V(720, 0, lip), 160, Surface.Dirt);
            b.Trim(V(-600, pit, rim - 200), V(600, pit + 1, lip + 200), Surface.Ballast, Surface.Ballast);
            foreach (var (x0, z0, x1, z1) in new[] { (-800, rim, 800, rim - 200), (-800, lip + 200, 800, lip), (-800, rim - 200, -600, lip + 200), (600, rim - 200, 800, lip + 200) })
                b.Trim(V(x0, shelf, z0), V(x1, shelf + 1, z1), Surface.Ballast, Surface.Ballast);
            void Stone(float x, float z, float size, int turn, float y = pit, bool pallet = true)
            {
                if (pallet) b.Model("Pallet", V(x, y, z), turn);
                b.Model("Menhir", V(x, y + (pallet ? 5 : -10), z), turn, size);
                b.Solid(V(x - 17 * size, y, z + 13 * size), V(x + 17 * size, y + 100 * size, z - 13 * size));
            }
            for (var row = 0; row < 3; row++) // finished, in ranks, all the same
                for (var k = 0; k < 6; k++)
                    if (row != 1 || k != 3) Stone(-500 + 110 * k, -6820 - 150 * row, 1.25f, 180);
            Stone(-330, lip + 262, 1.9f, 20, pit, false); // the one nobody's collected, and what's behind it
            // Being cut: blocks out of the face, a belt to carry them, and a crate of chisels.
            foreach (var (x, z, wide, high) in new[] { (420, -6800, 190, 120), (500, -6990, 150, 70), (300, -6760, 90, 60), (-470, -7700, 170, 110), (-520, -7880, 120, 60), (470, -8010, 190, 140), (260, -8040, 130, 80) })
                b.Box(V(x - wide / 2, pit, z + wide * 0.4f), V(x + wide / 2, pit + high, z - wide * 0.4f), Surface.Concrete, Surface.Concrete);
            for (var x = -120; x <= 360; x += 240) b.Model("Conveyor", V(x, pit, -7230), 0);
            b.Solid(V(-240, pit, -7210), V(480, pit + 34, -7250), true);
            Stone(420, -7230, 0.8f, 90, pit + 34, false);
            b.Crate(-30, pit, -8020, 64);
            b.Crate(40, pit, -8040, 48);
            b.Model("Cart", V(180, pit, -7480), 30);
            b.Thing("Barrel", V(-560, pit, -7060), new(30, 46, 30));
            b.Thing("Hut", V(-440, 0, rim + 130), new(110, 122, 100), 200);
            b.Thing("Board", V(-560, 0, rim + 260), new(116, 100, 8), 160);
            foreach (var (x, y, z) in new[] { (-560f, shelf, -6640f), (560f, shelf, -8160f), (20f, pit, -7050f), (-200f, pit, -7650f), (400f, pit, -7600f) })
            {
                b.Model("Mast", V(x, y, z), x > 0 ? -90 : 90, 0.6f);
                b.Solid(V(x - 11, y, z + 11), V(x + 11, y + 264, z - 11), true);
                b.Light(V(x, y + 244, z));
            }

            // The retreat: cabins in a ring, folding chairs, and sixty feet of Tom Morrow in the middle, holding out a hand.
            // Everybody who missed their targets is inside him. There's to be a bonfire.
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
            foreach (var (x, z, light) in new[] { (-130, -9800, true), (130, -9800, true), (-130, -10010, false), (130, -10010, true), (-110, -9260, false), (110, -9260, true), (-110, -10720, true), (110, -10720, false) }) Torch(x, z, light);
            foreach (var s in new[] { -1, 1 }) // so everybody can see his face
            {
                b.Model("Mast", V(s * 330, 0, -9590), 180 - s * 38, 1.25f);
                b.Solid(V(s * 330 - 22, 0, -9568), V(s * 330 + 22, 550, -9612), true);
                b.Light(V(s * 290, 560, -9630));
            }
            b.Model("Agenda", V(-170, 0, -9420), 160);
            b.Model("Buffet", V(300, 0, -10240), 8);
            b.Solid(V(250, 0, -10224), V(350, 31, -10256));
            foreach (var (x, z, size) in new[] { (-60, -9990, 64), (-124, -10040, 48), (70, -10060, 48) }) b.Crate(x, 0, z, size);
            foreach (var (x, z) in new[] { (-420, -9620), (410, -9600), (-410, -10200), (430, -10190), (-90, -9640), (95, -9650) }) b.Model("Jars", V(x, 0, z), x * 11);
            foreach (var z in new[] { -8560, -8900, -11150, -11480, -11810, -12140 }) Torch(Trail(z) + (z % 100 == 0 ? 112 : -112), z);
            // In the hole in the ravine, somebody has been getting out of all this for years.
            b.Model("Chair", V(-722, deep, near + 150), 150);
            b.Model("Jars", V(-668, deep, near + 170), 30);
            b.Model("Jars", V(-670, pit, lip - 60), 0);

            // Where they left the cars, and lamps to find them by.
            b.along = 6600;
            b.Trim(V(-560, 0, -5850), V(560, 1.6f, -6620), Surface.Asphalt, Surface.Asphalt);
            foreach (var (x, z, paint) in new[] { (-440, -6050, 1), (-300, -6050, 3), (440, -6080, 2), (300, -6450, 0), (-440, -6440, 2) }) b.Car(x, z, paint);
            b.Lamp(-540, -6250, 250);
            b.Lamp(540, -6250, 250);
            b.along = 0;
        }

        /// The middle of each plot along the road, going away.
        static float Lot(int i) => -1300 - 860 * i;

        /// Woods, then one road between sixteen company houses with back fences and more woods behind, the pool and
        /// the park, the shops, and the association's checkpoint.
        static void BuildSuburbs(LevelBuilder b)
        {
            const float road = 190, end = -13700, back = 1500, edge = 2300, deep = -120, dug = -110;
            var random = new System.Random(7);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            foreach (var s in new[] { -1, 1 })
            {
                if (s > 0) b.Box(V(road, -16, 1500), V(edge + 100, 0, end - 600), Surface.Grass, Surface.Grass, false);
                else // with a swimming pool in it, and what somebody has been digging behind the fifth house
                    b.Ground(V(-edge - 100, -140, 1500), V(-road, 0, end - 600), Surface.Cabin, Surface.Grass,
                        (V(-1300, deep, -8100), V(-450, 0, -9500)), (V(-1420, dug, Lot(4) + 170), V(-1310, 0, Lot(4) - 20)), (V(-1420, dug, Lot(4) - 20), V(-1200, -8, Lot(4) - 230)));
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
                b.Tufts(V(s * (back - 45), 0, -760), V(s * (back - 8), 0, end), 480, 22 + s);
                b.Tufts(V(s * (back + 20), 0, -760), V(s * (back + 500), 0, end), 480, 25 + s);
                b.Tufts(V(s * (road + 86), 0, -800), V(s * (back - (s < 0 ? 320 : 60)), 0, Lot(7) - 440), 340, 28 + s);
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

            for (var i = 0; i < 8; i++)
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
            foreach (var (x, z, paint) in new[] { (140, -1750, 0), (-140, -2700, 3), (140, -3450, 1), (-140, -5150, 2), (140, -5900, 3), (-140, -7000, 0), (-140, -8700, 1), (140, -9700, 2) }) b.Car(x, z, paint);
            b.Model("Notice", V(-340, 0, -840), 160);
            b.Solid(V(-390, 0, -834), V(-290, 80, -846));
            b.Lamp(-430, -790, 250);

            // Somebody was ready for the end of the world, and has asked not to be disturbed until it's over.
            b.Slope(V(-1365, dug, Lot(4) - 20), V(-1365, 0, Lot(4) + 170), 110, Surface.Concrete);
            b.Box(V(-1310, 0, Lot(4) + 180), V(-1290, 26, Lot(4) - 30), Surface.Concrete);
            b.Box(V(-1420, 0, Lot(4) - 20), V(-1290, 26, Lot(4) - 40), Surface.Concrete);
            b.Box(V(-1310, 26, Lot(4) + 100), V(-1296, 126, Lot(4)), Surface.Plates); // the hatch, thrown open
            for (var k = 0; k < 3; k++) b.Box(V(-1420, dug + 26 + 28 * k, Lot(4) - 200), V(-1215, dug + 30 + 28 * k, Lot(4) - 230), Surface.Planks, Surface.Planks, false);
            foreach (var (x, y, size) in new[] { (-1395, 0, 24), (-1350, 0, 24), (-1300, 0, 22), (-1370, 28, 24), (-1250, 28, 24), (-1330, 56, 22), (-1280, 56, 22) }) b.Model("Crate", V(x, dug + y + 2, Lot(4) - 214), x % 4 * 90, size / 64f);
            b.Model("Chair", V(-1225, dug, Lot(4) - 90), 250);
            b.Model("Jars", V(-1240, dug, Lot(4) - 130), 40);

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
            b.Thing("SignHome", V(-320, 0, -11780), new(150, 120, 8), 180);
            b.Lamp(-1380, -8300, 250);
            b.Lamp(-380, -9000, 250);
            b.Hang(V(-875, 190, -9560));
            // The changing rooms.
            b.Box(V(-1390, 0, -9700), V(-480, 150, -9860), Surface.Brick, Surface.Roof);
            b.Trim(V(-1400, 140, -9690), V(-470, 154, -9870), Surface.Concrete, Surface.Roof);
            b.Trim(V(-877, 189, -9559), V(-873, 260, -9561), Surface.Plates, Surface.Plates);
            b.Trim(V(-877, 254, -9559), V(-873, 260, -9720), Surface.Plates, Surface.Plates);
            foreach (var x in new[] { -1200, -640 }) b.Picture("Door", V(x, 62, -9700), Vector3.back, 66);
            foreach (var x in new[] { -1040, -900, -780 }) b.Picture("WindowDark", V(x, 84, -9700), Vector3.back, 44);

            // The park, and the silver band's last concert.
            const float stage = -8800;
            b.Trim(V(270, 0, stage + 40), V(700, 1.2f, stage - 40), Surface.Concrete, Surface.Paving);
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
            foreach (var (x, z, size) in new[] { (420, -8150, 0.9f), (1300, -8300, 1.2f), (1220, -8580, 1), (1330, -9150, 1.1f), (1080, -9420, 0.9f), (460, -9480, 1), (760, -8180, 1.1f), (820, -9560, 1.2f) }) b.Pine(x, z, size, x);
            b.Tufts(V(290, 0, Lot(7) - 440), V(back - 60, 0, -9900), 160, 61);
            b.Lamp(290, -8300, 250);
            b.Lamp(290, -9300, 250);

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

            // Its car park.
            b.Trim(V(-1400, 0, -10000), V(-road, 1.6f, -11500), Surface.Asphalt, Surface.Asphalt);
            for (var z = -10150; z >= -11350; z -= 150)
                foreach (var x in new[] { -1250, -660 }) b.Trim(V(x - 90, 0, z + 3), V(x + 90, 2.2f, z - 3), Surface.Concrete, Surface.Concrete);
            foreach (var (x, z, paint) in new[] { (-1250, -10325, 2), (-1250, -10775, 0), (-660, -10225, 3), (-660, -10825, 1), (-660, -11275, 2), (-1000, -11200, 1) }) b.Car(x, z, paint);
            foreach (var x in new[] { -950, -300 }) b.Lamp(x, x == -950 ? -10600 : -11100, 260);
            b.Thing("Barrel", V(-380, 0, -10080), new(30, 46, 30));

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
            b.Model("Flamingo", V(-420, 0, -11900), 60);
            b.Model("Flamingo", V(-460, 0, -11950), 200);
            b.Model("Mailbox", V(-282, 0, -12000), 90);

            // The association's checkpoint, and the gates.
            b.along = 6400;
            foreach (var x in new[] { -270, -100, 100, 270 })
            {
                b.Model("Barricade", V(x, 0, -6480), 180);
                b.Solid(V(x - 80, 0, -6472), V(x + 80, 52, -6488), true);
            }
            b.Lamp(-262, -6700, 250);
            b.Lamp(262, -6700, 250);
            b.along = 0;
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
            foreach (var (x, y, z, size) in new[] { (-600, 150, -800, 240), (430, 150, -1500, 200), (-1100, 150, -1100, 260), (0, 150, -3400, 220), (1300, 150, -2400, 240), (-500, 150, -4600, 300) })
                b.Box(V(x - size / 2, y, z + size / 2), V(x + size / 2, y + 40, z - size / 2), Surface.Hazard, Surface.Plates, false);
            b.Thing("Barrel", V(330, 0, 160), new(30, 46, 30));
            b.Thing("Tyres", V(-330, 0, 120), new(42, 43, 42));
        }

        /// The company's freight yard: a gate, a maze of containers under a crane, the sidings, the warehouse for what's been
        /// sent back, a canal basin, the shed where parcels are sorted, and the quay.
        static void BuildYard(LevelBuilder b)
        {
            const float edge = 1500, gate = -150, stones = -2750, shed = -5200, back = -6700, end = -7500, wide = 800, roof = 420;
            // Between the sidings and the shed, and how much further on that puts the shed.
            const float returns = -5300, returned = -7500, near = -8500, far = -9000, basin = -10150, bed = -140, more = 5200;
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
            // A barrier, down, for all the good it did the last lorry.
            b.Box(V(-196, 0, gate + 60), V(-176, 44, gate + 40), Surface.Plates);
            b.Box(V(-186, 34, gate + 54), V(84, 42, gate + 46), Surface.Hazard, Surface.Hazard, false);

            // What it all stands on, and what hems it in: warehouses, and between them a wall with more of the same behind.
            b.Box(V(-edge - 900, -16, gate + 20), V(edge + 900, 0, stones), Surface.Asphalt, Surface.Asphalt, false);
            b.Box(V(-edge - 900, -16, stones), V(edge + 900, 0, returns), Surface.Ballast, Surface.Ballast, false);
            b.Box(V(-edge - 900, -16, returns), V(edge + 900, 0, returned), Surface.Concrete, Surface.Concrete, false);
            b.Ground(V(-edge - 900, bed - 20, returned), V(edge + 900, 0, basin), Surface.Brick, Surface.Paving, (V(-edge, bed, near), V(edge, 0, far)), (V(-1110, bed, far), V(-990, -44, far - 210)));
            b.Box(V(-edge - 900, -16, basin), V(edge + 900, 0, end - more), Surface.Ballast, Surface.Ballast, false);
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
                (-1, gate - 10, -1300f, 400f), (-1, -1300f, -2500f, 0f), (-1, -2500f, -4000f, 340f), (-1, -4000f, -5000f, 0f), (-1, -5000f, returned, 620f), (-1, returned, basin, 0f), (-1, basin, end - more, 460f),
                (1, gate - 10, -900f, 0f), (1, -900f, -2100f, 360f), (1, -2100f, -3200f, 0f), (1, -3200f, -5000f, 420f), (1, -5000f, returned, 620f), (1, returned, -11200f, 0f), (1, -11200f, end - more, 380f),
            }) Side(s, from, to, height, Mathf.RoundToInt(-from));
            foreach (var (x, z) in new[] { (-1420f, -620f), (1430f, -1230f), (-1420f, -2700f), (1420f, -3050f), (-1420f, -5080f), (-1420f, -7700f), (1420f, -8300f), (-1420f, -9400f), (1420f, -9900f), (1400f, -12100f), (-1400f, -12250f) })
            {
                b.Model("Mast", V(x, 0, z), x > 0 ? -90 : 90);
                b.Solid(V(x - 18, 0, z + 18), V(x + 18, 440, z - 18), true);
                b.Light(V(x * 0.95f, 400, z));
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
            // Behind the tall stack, where the lids get nailed down, and where the nail gun was left.
            Cargo(-1452, -2245, 172);
            Cargo(-1400, -2325, 190);
            b.Crate(-1456, 0, -2070, 48);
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
                for (var z = stones - 130; z > (x == 0 ? -6900 - more : -4950); z -= 240) b.Model("Track", V(x, 0, z), 90);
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
            b.Light(V(0, 140, -4290));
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

            // Walls with a door for the train and one each side for people.
            void Wall(float z, float half, float top)
            {
                foreach (var s in new[] { -1, 1 })
                {
                    b.Box(V(s * 210, 0, z + 12), V(s * 520, top, z - 12), Surface.Corrugated, Surface.Concrete);
                    b.Box(V(s * 660, 0, z + 12), V(s * half, top, z - 12), Surface.Corrugated, Surface.Concrete);
                    b.Box(V(s * 520, 150, z + 12), V(s * 660, top, z - 12), Surface.Corrugated, Surface.Concrete, false);
                    b.Trim(V(s * 200, 0, z + 18), V(s * 216, 300, z - 18), Surface.Hazard, Surface.Hazard);
                    foreach (var x in new[] { 514, 658 }) b.Trim(V(s * x, 0, z + 16), V(s * (x + 8), 156, z - 16), Surface.Plates, Surface.Plates);
                    b.Trim(V(s * 514, 150, z + 16), V(s * 666, 158, z - 16), Surface.Plates, Surface.Plates);
                }
                b.Box(V(-210, 292, z + 12), V(210, top, z - 12), Surface.Corrugated, Surface.Concrete, false);
                b.Trim(V(-216, 286, z + 18), V(216, 302, z - 18), Surface.Hazard, Surface.Hazard);
            }

            // Returns: nobody was in, or they weren't what was ordered. Racks up to the roof, and a chain that never stops.
            const float lid = 540, walk = 198;
            Wall(returns, edge, lid);
            Wall(returned, edge, lid);
            b.Model("SignReturns", V(0, 372, returns + 20), 180, 1.7f);
            b.Model("SignReturns", V(0, 470, returns - 700), 180, 1.7f);
            foreach (var s in new[] { -1, 1 }) // a roof with a strip of sky down each side
            {
                b.Box(V(0, lid, returns + 30), V(s * 560, lid + 16, returned - 30), Surface.Corrugated, Surface.Corrugated, false);
                b.Box(V(s * 680, lid, returns + 30), V(s * edge, lid + 16, returned - 30), Surface.Corrugated, Surface.Corrugated, false);
                b.Solid(V(s * 560, lid, returns + 30), V(s * 680, lid + 16, returned - 30));
            }
            for (var z = returns - 200; z > returned; z -= 200)
            {
                b.Trim(V(-edge, lid - 10, z + 5), V(edge, lid, z - 5), Surface.Plates, Surface.Plates);
                b.Trim(V(-edge, lid - 52, z + 4), V(edge, lid - 44, z - 4), Surface.Plates, Surface.Plates);
                for (var x = -edge; x < edge; x += 150) b.Trim(V(x - 3, lid - 46, z + 3), V(x + 3, lid - 6, z - 3), Surface.Plates, Surface.Plates);
            }
            void Rack(float x, float from, float to)
            {
                foreach (var y in new[] { 14, 150, 286 })
                {
                    b.Box(V(x - 48, y - 6, from), V(x + 48, y, to), Surface.Plates, Surface.Grating, false);
                    foreach (var s in new[] { -1, 1 }) b.Trim(V(x + s * 46, y - 12, from + 1), V(x + s * 50, y + 1, to - 1), Surface.Hazard, Surface.Hazard);
                    for (var z = from - 30; z > to + 20; z -= 44)
                        if (random.NextDouble() < 0.4) b.Model("Parcel", V(x + Some(-4, 4), y, z + Some(-4, 4)), Some(-6, 6) + random.Next(2) * 180);
                }
                foreach (var s in new[] { -1, 1 })
                    for (var z = from; z >= to; z -= (from - to) / 3) b.Box(V(x + s * 44, 0, z + 4), V(x + s * 52, 330, z - 4), Surface.Plates, Surface.Plates, false);
            }
            foreach (var s in new[] { -1, 1 })
            {
                foreach (var x in new[] { 440, 800, 1130 })
                {
                    Rack(s * x, -5620, -6220);
                    Rack(s * x, -6780, -7320);
                }
                // Up the sides, and across the middle.
                b.Stairs(s * 1390, -5560, walk / 11, 11, 180);
                b.Box(V(s * 1300, walk - 12, -6072), V(s * edge, walk, -7360), Surface.Grating, Surface.Grating, false);
                for (var z = -6300; z > -7360; z -= 260) b.Trim(V(s * 1300, walk - 60, z + 5), V(s * edge, walk - 12, z - 5), Surface.Plates, Surface.Plates);
                b.Trim(V(s * 1298, walk + 36, -6072), V(s * 1302, walk + 40, -6440), Surface.Plates, Surface.Plates);
                b.Trim(V(s * 1298, walk + 36, -6560), V(s * 1302, walk + 40, -7360), Surface.Plates, Surface.Plates);
                foreach (var z in new[] { -6440, -6560 }) b.Trim(V(0, walk + 36, z + 2), V(s * 1300, walk + 40, z - 2), Surface.Plates, Surface.Plates);
                for (var x = 60; x < 1300; x += 150) foreach (var z in new[] { -6440, -6560 }) b.Trim(V(s * x - 2, walk, z + 2), V(s * x + 2, walk + 38, z - 2), Surface.Plates, Surface.Plates);
                b.Pillar(s * 620, 0, -6500, walk - 12);
                // The chain's rail, and lamps down the rows.
                b.Trim(V(s * 246, 398, -5440), V(s * 254, 410, -7360), Surface.Plates, Surface.Plates);
                foreach (var z in new[] { -5700, -6350, -6900 })
                {
                    b.Trim(V(s * 248, 410, z + 2), V(s * 252, lid - 10, z - 2), Surface.Plates, Surface.Plates);
                    foreach (var x in new[] { 120, 965 })
                    {
                        b.Hang(V(s * x, 430, z));
                        b.Trim(V(s * x - 1, 430, z + 1), V(s * x + 1, lid - 10, z - 1), Surface.Plates, Surface.Plates);
                    }
                }
                foreach (var (x, z, yaw) in new[] { (330, -5420, 180), (420, -5430, 168), (960, -5500, 190), (960, -6640, 180), (290, -6660, 172), (620, -7100, 184) }) Cargo(s * x, z, yaw);
                b.Crate(s * 960, 0, -6200, 64);
                b.Crate(s * 620, 0, -5800, 64);
            }
            foreach (var z in new[] { -5444, -7356 }) b.Trim(V(-250, 398, z + 4), V(250, 410, z - 4), Surface.Plates, Surface.Plates);
            b.Box(V(-1300, walk - 12, -6440), V(1300, walk, -6560), Surface.Grating, Surface.Grating, false);
            Chain.Put(b.root, 22, V(-250, 396, -5440), V(-250, 396, -7360), V(250, 396, -7360), V(250, 396, -5440));

            // The basin. Everybody fishes here, though nothing they've caught yet has been a fish.
            b.Sea(V(-edge, bed + 38, near), V(edge, bed + 38, far), 0.03f, 0, Vector4.zero);
            foreach (var s in new[] { -1, 1 })
            {
                var bank = s > 0 ? near : far; // the coping, one side at a time
                b.Trim(V(-edge, -14, bank + s * 40), V(edge, 1.2f, bank - s * 5), Surface.Concrete, Surface.Concrete);
                b.Trim(V(s * (edge - 8), bed, near), V(s * edge, 60, far), Surface.Planks, Surface.Hazard);
                foreach (var x in new[] { -1200, -330, 330, 800 }) b.Thing("Bitts", V(x, 0, bank + s * 80), new(84, 40, 38), 180);
            }
            b.Slope(V(-500, bed, near - 45), V(-960, 0, near - 45), 90, Surface.Concrete);
            b.Slope(V(560, bed, far + 45), V(1020, 0, far + 45), 90, Surface.Concrete);
            b.Box(V(-150, -18, near), V(150, 0, far), Surface.Plates, Surface.Planks, false);
            foreach (var s in new[] { -1, 1 })
            {
                b.Trim(V(s * 146, -40, near), V(s * 158, 14, far), Surface.Plates, Surface.Plates);
                foreach (var z in new[] { -8640, -8860 }) b.Pillar(s * 110, bed, z, -18 - bed);
            }
            foreach (var (x, z, yaw) in new[] { (430, -8625, 90), (-420, -8850, -90), (1170, -8720, 90) })
            {
                b.Model("Barge", V(x, bed + 38, z), yaw);
                b.Solid(V(x - 225, bed, z + 72), V(x + 225, bed + 76, z - 72), true);
                var cabin = x - Mathf.Sign(yaw) * 196;
                b.Solid(V(cabin - 25, bed + 76, z + 46), V(cabin + 25, bed + 122, z - 46), true);
            }
            foreach (var (x, z, s) in new[] { (-700, near + 60, 1), (-620, near + 64, 1), (980, near + 60, 1), (-300, far - 60, -1), (260, far - 64, -1) })
            {
                b.Model("Chair", V(x, 0, z), s > 0 ? 0 : 180);
                b.Trim(V(x + 22, 40, z + 4), V(x + 24, 42, z - s * 120), Surface.Planks, Surface.Planks);
                b.Trim(V(x + 22.6f, bed + 40, z - s * 118), V(x + 23.2f, 41, z - s * 118.6f), Surface.Concrete, Surface.Concrete);
                b.Model("Jars", V(x - 30, 0, z), x);
            }
            foreach (var (x, z, count) in new[] { (-900, -7900, 2), (-1200, -8100, 1), (560, -7850, 1), (1150, -7900, 3), (350, -9500, 2), (-600, -9700, 3), (-1150, -9750, 2), (1200, -9500, 1), (760, -9750, 2) }) b.Containers(x, z, count, Mathf.Abs((x + z) / 10));
            // Waiting to be loaded, in the order they were ordered.
            for (var row = 0; row < 3; row++)
                for (var k = 0; k < 5; k++) Cargo(-420 + 74 * k, -9240 - 96 * row, 180 + Some(-8, 8));
            foreach (var (x, y, z, size) in new[] { (260, 0, -7760, 64), (324, 0, -7780, 48), (-300, 0, -7900, 64), (900, 0, -9150, 64), (-1330, 0, -9250, 80), (150, 0, -10000, 64) }) b.Crate(x, y, z, size);
            b.Car(-560, -8180, 2);
            foreach (var (x, z) in new[] { (-220, -8300), (230, -9150), (-1000, -9080), (1300, -8400) }) b.Lamp(x, z, 260);

            // The shed.
            b.along = more;
            Wall(shed, wide, roof);
            Wall(back, wide, roof);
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

            // The way out: the quay. The lines stop, and she's tied up at the end of them with steam up.
            Cargo(-300, -6900);
            Cargo(-390, -6890, 170);
            Cargo(420, -7180, 200);
            b.Containers(700, -7080, 2, 1);
            b.Containers(-760, -7150, 1, 3);
            b.Containers(-1080, -6350, 2, 0);
            b.Containers(1120, -5700, 2, 2);
            b.Containers(1060, -6480, 1, 3);
            foreach (var (x, y, z, size) in new[] { (260, 0, -6960, 64), (324, 0, -6980, 48), (-180, 0, -7140, 64), (-1000, 0, -5500, 64), (1000, 0, -6100, 64), (-1330, 0, -6000, 80) }) b.Crate(x, y, z, size);
            b.Lamp(-210, -6980, 260);
            b.Lamp(-1130, -5750, 260);
            b.Lamp(1300, -6050, 260);
            const float ship = end - 330, rail = 470;
            b.Trim(V(-edge - 900, 0, -7230), V(edge + 900, 1, end), Surface.Concrete, Surface.Concrete);
            b.Box(V(-edge - 900, -300, end + 30), V(edge + 900, 3, end - 6), Surface.Concrete, Surface.Hazard, false);
            b.Box(V(-70, 0, -7010), V(70, 40, -7040), Surface.Plates, Surface.Hazard);
            b.Sea(V(-6500, -120, end + 20), V(6500, -120, end - 4200), 0.12f, 0, Vector4.zero);
            foreach (var x in new[] { -1150, -480, 480, 1150 }) b.Thing("Bitts", V(x, 0, end + 60), new(84, 40, 38), 180);
            b.Model("Gangway", V(0, 0, end + 4), 180);
            b.Picture("Door", V(0, 246, ship), Vector3.back, 72);
            b.Light(V(0, 330, ship + 40));
            // The Good Morrow, side on: what you can see of her.
            b.Box(V(-3400, -300, ship), V(2700, rail, ship - 1500), Surface.Hull, Surface.Deck, false);
            b.Trim(V(-3400, rail - 30, ship + 7), V(2700, rail - 18, ship), Surface.Hull, Surface.Hull);
            b.Trim(V(-3400, rail, ship + 5), V(2700, rail + 6, ship - 20), Surface.Planks, Surface.Planks);
            for (var x = -3300; x < 2700; x += 220) b.Picture(x / 20 % 3 == 0 ? "WindowDark" : "WindowLit", V(x, 330, ship), Vector3.back, 34);
            b.Model("Nameplate", V(-760, 230, ship + 4), 180, 1.3f);
            for (var x = -2900; x < 1500; x += 500)
                for (int k = 0, tall = 1 + random.Next(4); k < tall; k++) b.Model("Container" + new[] { "Red", "Blue", "Green", "Ochre" }[random.Next(4)], V(x, rail + 102 * k, ship - 110), k % 2 * 180 + 90);
            foreach (var (x0, x1, low, high) in new[] { (1560f, 2560f, 0f, 180f), (1600f, 2520f, 180f, 360f), (1680f, 2060f, 360f, 520f) })
            {
                b.Trim(V(x0, rail + low, ship - 30), V(x1, rail + high, ship - 1000), Surface.Cabin, Surface.Deck);
                b.Trim(V(x0 - 14, rail + high - 8, ship - 16), V(x1 + 14, rail + high, ship - 1000), Surface.Hull, Surface.Hull);
                for (var x = x0 + 60; x < x1; x += 120) b.Picture("WindowLit", V(x, rail + low + 96, ship - 30), Vector3.back, 44);
            }
            b.Model("Funnel", V(2300, rail + 360, ship - 300), 180);
            b.Model("Lifeboat", V(2320, rail + 360, ship - 60), 90);
            b.Solid(V(-edge - 200, 0, end - 6), V(edge + 200, 1800, end - 60));
            b.along = 0;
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
                if (k == 0) Wall(front, y, Storey - 14, (-440, -340), (-60, 60), (340, 440));
                else Wall(front, y, Storey - 14);
                Wall(middle, y, Storey - 14, (-340, -230), (230, 340));
                Wall(back + wall, y, Storey - 14);
                foreach (var s in new[] { -1, 1 })
                {
                    b.Box(V(s * wide, y, front), V(s * (wide - wall), y + Storey - 14, back), Surface.Cabin, Surface.Cabin, false);
                    b.Trim(V(s * (wide + 16), y + Storey - 20, front + 18), V(s * (wide + 20), y + Storey + 3, back - 18), Surface.Hull, Surface.Hull);
                    for (var z = front - 110; z > back; z -= 170) b.Picture((Mathf.RoundToInt(z) / 10 + k) % 3 == 0 ? "WindowDark" : "WindowLit", V(s * wide, y + 96, z), Vector3.right * s, 44);
                    for (var x = 130; x < wide; x += 100)
                        if (k == 1 || x is > 460 or < 300) b.Picture((x / 10 + k) % 4 == 0 ? "WindowDark" : "WindowLit", V(s * x, y + 96, front), Vector3.back, 44);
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
            b.Light(V(0, TowerHeight + 120, -6600));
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
            b.Light(V(-420, -190, -2200));
            b.Light(V(420, -190, -2200));
            b.Light(V(0, -190, -2660));
            b.Light(V(0, -190, -1760));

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
