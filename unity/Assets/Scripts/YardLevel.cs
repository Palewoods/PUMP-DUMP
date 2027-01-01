using System.Linq;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The company's freight yard, in three parts that lead round into one another: the stacks to the west, with a way along the
    /// top of them; over the lines by the footbridge, past the signal box; and down into the warehouse for what's been sent
    /// back, where your train is. It goes round the bend, through a shut door and a shed, and out on to the quay, and then
    /// there's the crane. What's moved over whole keeps the numbers it was drawn with; everything else is where it is: x
    /// across, z ahead. What happens is in Dispatch.
    public static class Freight
    {
        const float West = -4500, East = 1500, Behind = 3000, Line = 4100, Shed = 5600, Quay = 7600, Bank = -816, Far = -3816, Deck = 300, Top = 306;

        // ---- the line your train takes ----

        /// How far along it the middle of the engine is when it's waiting, when it's stopped under the crane, and where the door is.
        public const float Waits = 1400, Stops = 2100 + Bend * Mathf.PI / 2 + 4132, DoorAt = 2100 + Bend * Mathf.PI / 2 + Line - 3000;
        const float Bend = 1200, Row = 1800, Straight = 2100;

        /// Where the line is this far along, and which way it's going: west out of Returns, round to the right, and north.
        public static (Vector3 at, float yaw) Along(float far)
        {
            if (far < Straight) return (new(Straight + Bend - far, 0, Row), -90);
            var turn = (far - Straight) / Bend;
            if (turn < Mathf.PI / 2) return (new(Bend - Bend * Mathf.Sin(turn), 0, 3000 - Bend * Mathf.Cos(turn)), turn * Mathf.Rad2Deg - 90);
            return (new(0, 0, 3000 + far - Straight - Bend * Mathf.PI / 2), 0);
        }

        /// What goes across the line, until something heavier does; and it has to be this wide and high.
        public static readonly Vector3 Door = new(0, 0, Line), DoorSize = new(420, 292, 14);
        /// Where you stand to pull the red one, to send the train, and to work the crane.
        public static readonly Vector3 Points = new(-670, Deck, 2850), Throttle = new(2100, 0, Row - 95), Console = new(-420, 288, 6770);
        /// Under the crane: where the crate ends up, and where you'd get into it from. And where the crane keeps its hand.
        public static readonly Vector3 Crate = new(0, 56, 6600), Dock = new(-120, 56, 6600), Hatch = new(0, 470, 8230);

        public static readonly Lock[] Needs =
        {
            new()
            {
                piece = Piece.Eye, whose = "THE SIGNALMAN", hint = "HE TAKES HIS BREAKS ON TOP OF THE STACKS, WEST OF HERE. HE LEFT AN EYE ON THINGS",
                at = new(-3250, Top, 2600), gate = new(-670, Deck, 2677), wide = 96, high = 114,
                ambush = new[] { (21, new Vector3(-2000, Top, 2560)), (3, new(-3820, Top, 2600)), (2, new(-1650, Top, 2640)), (2, new(-2300, 0, 2400)), (3, new(-1250, Deck, 2600)), (21, new(-950, Deck, 2600)) },
            },
            new()
            {
                piece = Piece.Hand, whose = "THE CRANE DRIVER", hint = "HE'S GONE FISHING",
                at = new(-3400, 0, 4450), gate = Console,
                ambush = new[] { (2, new Vector3(-2960, 0, 4300)), (21, new(-2300, 0, 4500)), (3, new(-1500, 0, 4400)), (2, new(-3300, 0, 4950)), (3, new(-2500, 0, 4950)), (21, new(-1900, 0, 4700)) },
            },
        };

        /// On your crate: gone once it's gone.
        public static readonly Clue Yours = new() { at = new(2430, 150, Row - 50), title = "AN EMPTY CRATE", words = "L. DAY. RETURN TO SENDER. NOT COLLECTED. SOMEBODY'S ADDED: HE WALKED" };
        public static readonly Clue[] Clues =
        {
            new() { at = new(330, 76, 636), title = "HOW TO SEND A PARCEL", words = "1. FIND ITS CRATE. 2. SET THE POINTS. 3. SEND THE TRAIN. 4. THE CRANE DOES THE REST. PASSENGERS: SEE IF WE CARE" },
            new() { at = new(-3190, Top + 50, 2668), title = "THE SIGNALMAN'S LOG", words = "7:40 QUIET. 7:50 QUIET. 8:00 A DEAD MAN WALKED IN AT THE GATE. NOT MY DEPARTMENT. 8:10 QUIET" },
            new() { at = new(-670, Deck + 90, 2912), title = "OVER THE LEVERS", words = "RED: RETURNS TO THE QUAY. ONLY PULL IT FOR SOMEBODY WHO'S PAID" },
            new() { at = new(-3330, 46, 4480), title = "PINNED TO A CHAIR", words = "GONE FISHING. IF YOU NEED THE CRANE IT KNOWS MY HAND" },
            new() { at = new(-1500, 60, 7420), title = "GANGWAY", words = "PASSENGERS TONIGHT: MR. MORROW. GANGWAY CLOSED. EVERYBODY ELSE IS CARGO" },
            new() { at = new(-420, 288 + 62, 6800), title = "THE CRANE", words = "LIFTS FOUR TONS. DO NOT LIFT PEOPLE. (THIS HAS BEEN CROSSED OUT)" },
        };

        /// Once the crane's moving and it isn't him moving it.
        static readonly (int look, Vector3 at)[] Late =
        {
            (21, new(600, 0, 5760)), (2, new(-600, 0, 5760)), (3, new(900, 0, 7200)), (21, new(-900, 0, 7200)), (2, new(-700, 0, 6300)), (21, new(1200, 0, 6500)), (3, new(-1150, 0, 6800)), (2, new(420, 0, 7250)),
        };
        static readonly (int look, Vector3 at)[] People =
        {
            // Inside the gate.
            (2, new(-90, 0, 340)), (3, new(130, 0, 430)), (21, new(-700, 0, 720)), (2, new(640, 0, 900)),
            // The stacks, on the ground and up on top of it.
            (21, new(-2940, 0, 1150)), (2, new(-3700, 0, 1000)), (3, new(-1970, 204, 800)), (3, new(-4010, 204, 1560)), (21, new(-3200, 0, 2250)), (2, new(-1950, 0, 1850)), (3, new(-2250, Top, 2560)), (21, new(-3620, Top, 2640)), (2, new(-2600, 0, 2860)),
            // The lines, and over them.
            (2, new(-675, 0, 1500)), (21, new(-225, 0, 3500)), (3, new(675, 0, 3500)), (2, new(700, 0, 1400)), (21, new(-225, 0, 2350)), (3, new(560, Deck, 2600)), (2, new(-250, Deck, 2600)),
            // Returns, and up on its catwalks.
            (21, new(1900, 0, 2400)), (3, new(2100, 0, 1190)), (2, new(2620, 0, 1620)), (21, new(2850, 0, 2800)), (3, new(2900, 198, 3190)), (2, new(3100, 198, 410)), (3, new(2700, 198, 1800)), (21, new(3280, 0, 800)), (2, new(1580, Deck, 2950)),
            // The shed, both sides of the line.
            (2, new(-560, 64, 4600)), (3, new(400, 64, 4800)), (21, new(-400, 64, 5250)), (3, new(560, 64, 5300)),
            // The quay, and up where the crane's worked from.
            (21, new(-300, 0, 5900)), (2, new(560, 0, 6150)), (21, new(300, 0, 6900)), (3, new(-700, 0, 7000)), (2, new(900, 0, 6700)), (3, new(-420, 288, 6640)), (21, new(-1630, 0, 7160)), (3, new(-3000, 0, 7000)),
            // Round the basin, some of them fishing.
            (3, new(-2716, 0, 4600)), (2, new(-1616, 0, 4800)), (21, new(-2256, 0, 5350)), (2, new(-3116, 0, 5900)), (21, new(-1816, 0, 6160)), (3, new(-1216, 0, 5850)),
        };
        /// Which of them those are who come for the crane.
        public static (int from, int to) Last => (People.Length, People.Length + Late.Length);

        public static Level Level() => new()
        {
            name = "THE YARD", toll = "HANDLERS KILLED", errand = Dispatch.Begin, blurb = "Tom sails tonight. Nobody walks aboard. Everything else gets posted.",
            spawn = new(0, 1, -1000), exit = Dock, way = null, leave = "THERE'S YOUR CRATE. CLIMB IN", done = "YOU WERE POSTED",
            stops = new Vector3[]
            {
                new(0, 1, 620), new(-2900, 1, 1180), new(-3975, 1, 1880), new(-2000, Top + 1, 2560), new(-1150, Deck + 1, 2600), new(250, 1, 1400), new(1700, 1, 1480), new(3300, 1, 1500), new(260, 1, 3850),
                new(-420, 1, 5850), new(-1300, 1, 6560), new(-2500, 1, 4750), new(-330, 1, 6350),
            },
            hunters = People.Concat(Late).Select(p => p.at).ToArray(), looks = People.Concat(Late).Select(p => p.look).ToArray(),
            guns = new[] { (WeaponKind.Revolver, new Vector3(168, 0, -150)) },
            // Behind the tall stack, and in a drain in the basin.
            secrets = new[] { ("NailGun", new Vector3(-4425, 0, 2150)) },
            hearts = new Vector3[] { new(-3366, -140, 5750) },
            locks = Needs, calls = new[] { (200f, "THE GOOD MORROW SAILS TONIGHT. THE GANGWAY IS UP. FROM HERE ON WE ARE ONLY TAKING CARGO") },
            mood = new Mood
            {
                fog = new(0.38f, 0.38f, 0.36f), top = new(0.06f, 0.085f, 0.125f), cloud = new(0.8f, 0.62f, 0.42f), sun = new(1, 0.74f, 0.42f), sunPower = 2.7f, sunWay = V(0.8f, -0.5f, -0.3f),
                sky = new(0.36f, 0.42f, 0.52f), ground = new(0.2f, 0.19f, 0.17f), lamp = new(1, 0.8f, 0.5f), hands = new(1, 0.97f, 0.92f), wet = 1, near = 900, far = 9500,
            },
            build = Build,
        };

        static readonly Color Pale = new(0.85f, 0.78f, 0.6f);

        static void Build(LevelBuilder b)
        {
            var random = new System.Random(17);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            /// Today's delivery.
            void Cargo(float x, float z, float yaw = 180, float y = 0) => b.Thing("Cargo", V(x, y, z), new(50, 84, 48), yaw);
            void At(Vector3 shift, float yaw = 0) => (b.turned, b.shift) = (Quaternion.Euler(0, yaw, 0), shift);

            // What it all stands on.
            b.Box(new(West - 900, -16, 130), new(East, 0, 1150), Surface.Asphalt, Surface.Asphalt, false);
            b.Box(new(West - 900, -16, 1150), new(-East, 0, Line), Surface.Asphalt, Surface.Asphalt, false);
            b.Box(new(-East, -16, 1150), new(East, 0, Line), Surface.Ballast, Surface.Ballast, false);
            b.Box(new(East, -16, -400), new(East + 3100, 0, Line), Surface.Concrete, Surface.Concrete, false);
            b.Box(new(Bank + 30, -16, Line), new(East + 900, 0, Shed), Surface.Ballast, Surface.Ballast, false);
            b.Box(new(Bank + 30, -16, Shed), new(East + 900, 0, Quay), Surface.Concrete, Surface.Concrete, false);
            b.Box(new(Far - 900, -16, 6750), new(Bank + 30, 0, Quay), Surface.Concrete, Surface.Concrete, false);

            Road(b, Some);
            Edges(b, random);
            Court(b);
            At(new(-3000, 0, 0));
            Stacks(b, Cargo);
            At(Vector3.zero);
            Roofs(b);
            Lines(b, Cargo);
            Bridge(b);
            At(new(-3800, 0, Row), 90);
            Returns(b, random, Some, Cargo);
            At(Vector3.zero);
            Landing(b);
            At(new(Far + 1500, 0, -3400));
            Basin(b, Some, Cargo);
            At(new(0, 0, Line - 5200));
            Sorting(b, Cargo);
            At(Vector3.zero);
            Alongside(b, Cargo);
            At(new(0, 0, Quay - 7500));
            Ship(b, random);
            At(Vector3.zero);
        }

        /// The road in, out of the last of the woods, and the gate at the end of it.
        static void Road(LevelBuilder b, System.Func<float, float, float> Some)
        {
            const float gate = -150;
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
                b.Box(V(s * 282, 0, gate + 10), V(s * 1900, 190, gate - 10), Surface.Concrete);
                for (var x = 402; x < 1900; x += 240) b.Model("Wire", V(s * x, 190, gate));
                b.Solid(V(s * 282, 190, gate + 6), V(s * 1900, 1600, gate - 6));
            }
            b.Model("Arch", V(0, 246, gate), 180);
            b.Solid(V(-226, 252, gate + 14), V(226, 306, gate - 14), true);
            // A barrier, down, for all the good it did the last lorry.
            b.Box(V(-196, 0, gate + 60), V(-176, 44, gate + 40), Surface.Plates);
            b.Box(V(-186, 34, gate + 54), V(84, 42, gate + 46), Surface.Hazard, Surface.Hazard, false);
            b.Box(new(West - 100, 0, 140), new(-1900, 190, 160), Surface.Concrete);
            for (var x = -2020; x > West; x -= 240) b.Model("Wire", new(x, 190, 150));
            b.Solid(new(West - 100, 190, 144), new(-1900, 1600, 156));
        }

        /// What hems it all in: warehouses, and between them a wall with more of the same behind.
        static void Edges(LevelBuilder b, System.Random random)
        {
            // Runs ahead from `from`, the way `yaw` faces, with the front of it on the left.
            void Side(Vector3 at, float yaw, float length, float height)
            {
                (b.turned, b.shift) = (Quaternion.Euler(0, yaw, 0), at);
                var (to, seed) = (-length, Mathf.RoundToInt(at.z + length));
                if (height > 0)
                {
                    b.Box(V(0, 0, 0f), V(700, height, to), Surface.Corrugated, Surface.Roof);
                    b.Trim(V(-8, 0, 8), V(700, 44, to - 8), Surface.Concrete, Surface.Concrete, true);
                    b.Trim(V(-14, height - 12, 14), V(4, height + 8, to - 14), Surface.Plates, Surface.Plates);
                    for (var z = 0f - 60; z > to; z -= 270) b.Trim(V(-9, 44, z + 8), V(0, height - 12, z - 8), Surface.Plates, Surface.Plates);
                    for (var z = 0f - 195; z > to + 160; z -= 540) b.Picture("Shutter", V(-2, 122, z), Vector3.left, 200);
                    var (a, c) = (V(0, 0, -40), V(0, 0, to + 40));
                    b.Windows(c, a, Vector3.left, height - 90, height - 80, seed);
                }
                else
                {
                    b.Box(V(0, 0, 0f), V(16, 190, to), Surface.Concrete);
                    for (var z = 0f - 120; z > to; z -= 240) b.Model("Wire", V(8, 190, z), 90);
                    for (var z = 0f - 330; z > to + 200; z -= 520)
                        for (int k = 0, tall = 2 + random.Next(3); k < tall; k++) b.Model("Container" + new[] { "Red", "Blue", "Green", "Ochre" }[random.Next(4)], V(170, 102 * k, z), k % 2 * 180);
                }
                b.Solid(V(height > 0 ? 110 : 8, height, 160), V(160, 1600, to - 160)); // on past each end, or there's a way round where two meet
                (b.turned, b.shift) = (Quaternion.identity, Vector3.zero);
            }
            Side(new(West, 0, Behind), 180, 1300, 0);
            Side(new(West, 0, 1700), 180, 1550, 400);
            Side(new(-East, 0, Behind), -90, 3000, 360);
            Side(new(-East, 0, Line), 180, Line - Behind, 320);
            Side(new(East, 0, 3300), 0, Line - 3300, 420);
            // Returns' two long walls, from inside.
            Side(new(3700, 0, 3300), -90, 2200, 620);
            Side(new(East, 0, 300), 90, 2200, 620);
            Side(new(East, 0, Line), 0, 1700, 420);
            Side(new(East, 0, 5800), 0, 1800, 0);
            Side(new(Far, 0, Quay), 180, 1300, 380);
            Side(new(Far, 0, 6300), 180, 1300, 0);
            Side(new(Far, 0, 5000), 180, 1100, 460);
            Side(new(Far, 0, Line), 90, Bank - Far, 340);
            // Between the yard and the quay: nothing but the line goes through.
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(new(s * 816, 0, Line - 12), new(s * East, 420, Line + 12), Surface.Corrugated, Surface.Concrete);
                b.Trim(new(s * 816, 0, Line - 18), new(s * East, 40, Line + 18), Surface.Concrete, Surface.Concrete, true);
            }
            b.Solid(new(-East - 200, 420, Line - 12), new(East + 200, 2400, Line + 12));
            b.Solid(new(Far - 200, 0, Quay + 6), new(East + 200, 1800, Quay + 60));
            foreach (var (x, z) in new[] { (-1420f, 1060f), (-4400f, 1250f), (-1620f, 2860f), (1430f, 2300f), (-1420f, 3900f), (1420f, 3900f), (1420f, 5700f), (-740f, 6900f), (1420f, 7450f), (-3740f, 6700f), (-3740f, 4200f) })
            {
                b.Model("Mast", new(x, 0, z), x > 0 ? -90 : 90);
                b.Solid(new(x - 18, 0, z - 18), new(x + 18, 440, z + 18), true);
                b.Light(new(x + (x > 0 || x is -1620 ? -70 : 70), 400, z));
            }
        }

        /// Inside the gate: how it's done, and which way to everything.
        static void Court(LevelBuilder b)
        {
            b.Thing("SendBoard", new(330, 0, 640), new(140, 124, 12), 180);
            void Sign(float x, float z, string words)
            {
                b.Trim(new(x - 3, 0, z - 3), new(x + 3, 120, z + 3), Surface.Plates, Surface.Plates);
                b.Trim(new(x - 62, 92, z - 5), new(x + 62, 124, z - 2), Surface.Planks, Surface.Planks);
                b.Words(words, new(x, 108, z - 5), Vector3.back, 11, Pale);
            }
            Sign(-620, 560, "THE STACKS\nWEST");
            Sign(620, 560, "RETURNS\nEAST");
            Sign(0, 1080, "SIGNAL BOX\nOVER THE LINES");
            b.Containers(-1560, -1250, 3, 1);
            b.Containers(-1560, -1740, 3, 2);
            b.Containers(-1560, -520, 2, 0);
            b.Containers(820, -430, 1, 3);
            b.Containers(-900, -900, 1, 2, true);
            foreach (var (x, z, size) in new[] { (330, 480, 64), (394, 500, 48), (-330, 820, 64), (1180, 700, 80), (1100, 1040, 64), (-1230, 420, 64) }) b.Crate(x, 0, -z, size);
            b.Thing("Barrel", new(-240, 0, 330), new(30, 46, 30), 30);
            b.Thing("Barrel", new(-278, 0, 350), new(30, 46, 30), 200);
            b.Thing("Tyres", new(620, 0, 690), new(42, 43, 42));
            b.Car(-1050, -420, 1);
            b.Lamp(-400, -420, 260);
            b.Lamp(700, -1060, 260);
        }

        /// Two walls of containers, each with a gap, a way over and a way through, not in line.
        static void Stacks(LevelBuilder b, System.Action<float, float, float, float> Cargo)
        {
            foreach (var (x, z, count) in new[] { (-1260, -800, 2), (-770, -800, 3), (-280, -800, 3), (540, -800, 3), (1030, -800, 2), (-1010, -1560, 2), (-520, -1560, 3), (60, -1560, 3), (550, -1560, 2), (1040, -1560, 3) })
                b.Containers(x, z, count, Mathf.Abs(x / 10 + count), true);
            b.Carriage(250, -800);
            b.Carriage(-229, -1560);
            foreach (var (x, z, count) in new[] { (-900, -1180, 1), (-430, -1130, 2), (420, -1210, 1), (1180, -1190, 2), (-700, -480, 1), (-1300, -2150, 3), (1260, -2200, 2), (700, -1990, 1), (-420, -2060, 2) })
                b.Containers(x, z, count, Mathf.Abs((x + z) / 10));
            foreach (var (x, y, z, size) in new[]
            {
                (330, 0, -480, 64), (394, 0, -500, 48), (-90, 0, -640, 64), (880, 0, -690, 64), (820, 0, -1080, 48), (-1230, 0, -1010, 64), (-1230, 64, -1010, 48), (120, 0, -1760, 64), (-1456, 0, -2070, 48),
            }) b.Crate(x, y, z, size);
            b.Thing("Barrel", V(-660, 0, -1420), new(30, 46, 30), 110);
            // Where the lids get nailed down, and where the nail gun was left.
            Cargo(-1452, -2245, 172, 0);
            Cargo(-1400, -2325, 190, 0);
            foreach (var (x, z, yaw) in new[] { (20, -2010, 174), (100, -2020, 187), (182, -2004, 180), (24, -2110, 180), (-560, -1840, 200), (330, -1240, 165), (-1080, -1900, 150), (900, -1300, 190), (-1330, -420, 160) }) Cargo(x, z, yaw, 0);
            b.Lamp(-100, -1330, 260);
            b.Lamp(640, -1730, 260);
        }

        /// The far row of the stacks is three high and two deep, and makes a road along the top: up to it at the west end, and off it
        /// on to the footbridge. The signalman's made himself comfortable half way.
        static void Roofs(LevelBuilder b)
        {
            for (var k = 0; k < 5; k++)
                foreach (var z in new[] { 2552, 2650 }) b.Containers(-1740 - 480 * k, -z, 3, k + z / 50, true);
            b.Stairs(-3975, -1994, 18, 17, 150);
            b.Containers(-2700, -2650, 1, 3, true, Top);
            b.Crate(-1900, Top, -2670, 48);
            b.Crate(-2250, Top, -2676, 40);
            b.Model("Chair", new(-3330, Top, 2660), 200);
            b.Thing("Barrel", new(-3130, Top, 2674), new(30, 46, 30), 80);
            b.Crate(-3190, Top, -2680, 32);
            b.Model("Jars", new(-3290, Top, 2682), 40);
            b.Lamp(-3420, -2760, 400);
            b.Trim(new(-3910, Top, 2702), new(-1500, Top + 3, 2694), Surface.Hazard, Surface.Hazard);
            // The alley behind it.
            foreach (var (x, z, size) in new[] { (-2250, 2930, 64), (-3300, 2780, 64), (-3240, 2940, 80) }) b.Crate(x, 0, -z, size);
            b.Words("STAFF MAY SLEEP HERE\nIF THEY DON'T WAKE UP", new(-2900, 120, 2999), Vector3.back, 15, Pale);
        }

        /// The lines: what's waiting on them, and the one that matters going round through the middle of it.
        static void Lines(LevelBuilder b, System.Action<float, float, float, float> Cargo)
        {
            void Track(float x, float from, float to) { for (var z = from; z <= to; z += 240) b.Model("Track", new(x, 0, z), 90); }
            Track(-900, 1400, 3900);
            Track(-450, 1400, 3900);
            Track(450, 3160, 3900);
            Track(900, 3160, 3900);
            Track(0, 1400, 2400);
            for (var far = 120f; far < Stops + 340; far += 240)
            {
                var (at, yaw) = Along(far);
                if (yaw is -90 or 0) b.Model("Track", at, yaw + 90);
                else foreach (var half in new[] { -60, 60 })
                {
                    (at, yaw) = Along(far + half);
                    b.Model("Track", at + Vector3.up * (0.1f * (half / 60)), yaw + 90, new Vector3(0.52f, 1, 1));
                }
            }
            b.Wagon("Boxcar", -900, -1850, 150);
            b.Wagon("Boxcar", -900, -3450, 150, 80, true);
            b.Wagon("Flatcar", -450, -1900, 56, 59);
            b.Wagon("Boxcar", -450, -3450, 150);
            b.Wagon("Boxcar", 450, -3560, 150);
            b.Wagon("Flatcar", 900, -3560, 56, 59);
            b.Wagon("Boxcar", 0, -1700, 150);
            foreach (var (x, z, paint) in new[] { (-450, -2145, 1), (900, -3315, 2) }) b.Containers(x, z, 1, paint, false, 56);
            Cargo(-450, -1640, 180, 56);
            Cargo(-446, -1740, 172, 56);
            Cargo(900, -3700, 186, 56);
            foreach (var (x, z, size) in new[] { (-225, 3050, 64), (690, 3700, 64), (-690, 2350, 48), (-1330, 3500, 80), (-240, 3900, 64), (1000, 3050, 64), (1330, 2700, 80), (420, 1620, 64) }) b.Crate(x, 0, -z, size);
            b.Containers(-1290, -3650, 1, 2);
            b.Containers(1330, -3600, 2, 1);
            // Waiting for a train that's going the other way.
            foreach (var (x, z, yaw) in new[] { (560f, -1290f, 180f), (640, -1296, 172), (720, -1290, 186), (600, -1560, 180), (980, -1380, 200), (1060, -1390, 176) }) Cargo(x, z, yaw, 0);
            foreach (var x in new[] { -900, -450, 450, 900 })
            {
                b.Box(new(x - 70, 0, 4010), new(x + 70, 40, 4040), Surface.Plates, Surface.Hazard);
                if (x < 0) b.Box(new(x - 70, 0, 1262), new(x + 70, 40, 1290), Surface.Plates, Surface.Hazard);
            }
            b.Lamp(-225, -2800, 250);
            b.Lamp(675, -2950, 250);
            b.Lamp(1180, -1600, 250);
        }

        /// The footbridge, from the top of the stacks to a door high up in Returns, and the signal box hanging off the side of it.
        static void Bridge(LevelBuilder b)
        {
            const float near = 2530, far = 2670, wall = 2686, back = 2920, x0 = -800, x1 = -540, door = -670, high = 128;
            b.Box(new(-East, Deck - 14, near), new(East, Deck, far), Surface.Grating, Surface.Grating, false);
            void Rail(float from, float to, float z)
            {
                b.Trim(new(from, Deck + 38, z - 2), new(to, Deck + 42, z + 2), Surface.Plates, Surface.Plates);
                for (var x = from; x <= to; x += 145) b.Trim(new(x - 2, Deck, z - 2), new(x + 2, Deck + 40, z + 2), Surface.Plates, Surface.Plates);
            }
            Rail(-East, East, near + 3);
            Rail(-East, x0, far - 3);
            Rail(x1, East, far - 3);
            foreach (var z in new[] { near, far - 8 }) b.Trim(new(-East, Deck - 26, z), new(East, Deck, z + 8), Surface.Plates, Surface.Plates);
            foreach (var x in new[] { -1125, -225, 330, 1000 }) b.Pillar(x, 0, -2600, Deck - 14);

            // The box: a floor, a roof, windows on three sides.
            b.Box(new(x0, Deck - 14, far), new(x1, Deck, back), Surface.Planks, Surface.Planks, false);
            b.Box(new(x0 - 26, Deck + high, far - 20), new(x1 + 26, Deck + high + 12, back + 26), Surface.Planks, Surface.Roof, false);
            b.Box(new(x0, Deck, back - 10), new(x1, Deck + high, back), Surface.Planks, Surface.Planks, false);
            b.Box(new(x0, Deck, far + 2), new(door - 48, Deck + high, far + 12), Surface.Planks, Surface.Planks, false);
            b.Box(new(door + 48, Deck, far + 2), new(x1, Deck + high, far + 12), Surface.Planks, Surface.Planks, false);
            b.Box(new(door - 48, Deck + 114, far + 2), new(door + 48, Deck + high, far + 12), Surface.Planks, Surface.Planks, false);
            foreach (var x in new[] { x0, x1 - 10 })
            {
                b.Box(new(x, Deck, far + 12), new(x + 10, Deck + 42, back - 10), Surface.Planks, Surface.Planks, false);
                b.Box(new(x, Deck + 104, far + 12), new(x + 10, Deck + high, back - 10), Surface.Planks, Surface.Planks, false);
                foreach (var z in new[] { far + 12, (far + back) / 2, back - 20 }) b.Trim(new(x, Deck + 42, z), new(x + 10, Deck + 104, z + 8), Surface.Planks, Surface.Planks);
                b.Solid(new(x, Deck + 42, far + 12), new(x + 10, Deck + 104, back - 10)); // glass, once
            }
            b.Words("SIGNAL BOX", new(door, Deck + high + 30, far - 18), Vector3.back, 20, Pale);
            b.Words("SIGNAL BOX", new(door, Deck + high + 30, far - 14), Vector3.forward, 20, Pale);
            foreach (var x in new[] { -790, -560 }) b.Pillar(x, 0, -(back - 30), Deck - 14);
            b.Model("LeverFrame", new(door, Deck, back - 34), 180);
            b.Solid(new(door - 75, Deck, back - 52), new(door + 75, Deck + 50, back - 12), true);
            b.Model("Chair", new(x0 + 46, Deck, far + 60), 60);
            b.Hang(new(door, Deck + high - 8, (wall + back) / 2));
        }

        /// Returns: nobody was in, or they weren't what was ordered. Racks up to the roof, and a chain that never stops.
        static void Returns(LevelBuilder b, System.Random random, System.Func<float, float, float> Some, System.Action<float, float, float, float> Cargo_)
        {
            const float edge = 1500, returns = -5300, returned = -7500, lid = 540, walk = 198;
            void Cargo(float x, float z, float yaw = 180) => Cargo_(x, z, yaw, 0);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 210, 0, returns + 12), V(s * 520, lid, returns - 12), Surface.Corrugated, Surface.Concrete);
                b.Box(V(s * 520, 150, returns + 12), V(s * 660, lid, returns - 12), Surface.Corrugated, Surface.Concrete, false);
                b.Trim(V(s * 200, 0, returns + 18), V(s * 216, 300, returns - 18), Surface.Hazard, Surface.Hazard);
                foreach (var x in new[] { 514, 658 }) b.Trim(V(s * x, 0, returns + 16), V(s * (x + 8), 156, returns - 16), Surface.Plates, Surface.Plates);
                b.Trim(V(s * 514, 150, returns + 16), V(s * 666, 158, returns - 16), Surface.Plates, Surface.Plates);
            }
            b.Box(V(660, 0, returns + 12), V(edge, lid, returns - 12), Surface.Corrugated, Surface.Concrete);
            // And a door for the footbridge.
            b.Box(V(-660, 0, returns + 12), V(-730, lid, returns - 12), Surface.Corrugated, Surface.Concrete);
            b.Box(V(-870, 0, returns + 12), V(-edge, lid, returns - 12), Surface.Corrugated, Surface.Concrete);
            b.Box(V(-730, 0, returns + 12), V(-870, Deck, returns - 12), Surface.Corrugated, Surface.Grating);
            b.Box(V(-730, Deck + 124, returns + 12), V(-870, lid, returns - 12), Surface.Corrugated, Surface.Concrete, false);
            b.Box(V(-210, 292, returns + 12), V(210, lid, returns - 12), Surface.Corrugated, Surface.Concrete, false);
            b.Trim(V(-216, 286, returns + 18), V(216, 302, returns - 18), Surface.Hazard, Surface.Hazard);
            b.Box(V(-edge, 0, returned + 12), V(edge, lid, returned - 12), Surface.Corrugated, Surface.Concrete);
            foreach (var z in new[] { returns, returned }) b.Solid(V(-edge - 400, lid, z + 12), V(edge + 400, 2400, z - 12)); // and no going over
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
                if (s > 0) b.Stairs(s * 1390, -5560, walk / 11, 11, 180);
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
            Chain.Put(b.root, 22, b.Moved(V(-250, 396, -5440)), b.Moved(V(-250, 396, -7360)), b.Moved(V(250, 396, -7360)), b.Moved(V(250, 396, -5440)));
        }

        /// In from the footbridge, and down on to the catwalk.
        static void Landing(LevelBuilder b)
        {
            b.Box(new(1512, Deck - 14, 2530), new(1660, Deck, 3290), Surface.Grating, Surface.Grating, false);
            b.Trim(new(1656, Deck + 36, 2530), new(1660, Deck + 40, 3100), Surface.Plates, Surface.Plates);
            for (var z = 2530; z <= 3100; z += 114) b.Trim(new(1656, Deck, z - 2), new(1660, Deck + 38, z + 2), Surface.Plates, Surface.Plates);
            b.Slope(new(2280, 198, 3200), new(1660, Deck, 3200), 180, Surface.Grating);
            b.Pillar(1640, 0, -3120, Deck - 14);
            b.Pillar(1640, 0, -2560, Deck - 14);
            b.Words("MIND THE LIVING", new(1514, Deck + 90, 2850), Vector3.right, 16, Pale);
        }

        /// The basin. Everybody fishes here, though nothing they've caught yet has been a fish.
        static void Basin(LevelBuilder b, System.Func<float, float, float> Some, System.Action<float, float, float, float> Cargo_)
        {
            const float edge = 1500, returned = -7500, near = -8500, far = -9000, basin = -10150, bed = -140;
            void Cargo(float x, float z, float yaw = 180) => Cargo_(x, z, yaw, 0);
            b.Ground(V(-edge - 900, bed - 20, returned), V(edge + 30, 0, basin), Surface.Brick, Surface.Paving, (V(-edge, bed, near), V(edge, 0, far)), (V(-1110, bed, far), V(-990, -44, far - 210)));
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
            // Where he sits. Most of him's still there.
            b.Model("Chair", V(-1014, 0, -7880), 150);
        }

        /// The shed, where they're sorted into what's going and what's come back.
        static void Sorting(LevelBuilder b, System.Action<float, float, float, float> Cargo)
        {
            const float shed = -5200, back = -6700, wide = 800, roof = 420;
            void Wall(float z, float half, float top, bool shut = false)
            {
                foreach (var s in new[] { -1, 1 })
                {
                    b.Box(V(s * 210, 0, z + 12), V(s * 520, top, z - 12), Surface.Corrugated, Surface.Concrete);
                    b.Box(V(s * 660, 0, z + 12), V(s * half, top, z - 12), Surface.Corrugated, Surface.Concrete);
                    b.Box(V(s * 520, 150, z + 12), V(s * 660, top, z - 12), Surface.Corrugated, Surface.Concrete, false);
                    b.Trim(V(s * 200, 0, z + 18), V(s * 216, 300, z - 18), Surface.Hazard, Surface.Hazard);
                    if (shut) b.Box(V(s * 520, 0, z + 5), V(s * 660, 150, z - 5), Surface.Plates, Surface.Plates);
                    foreach (var x in new[] { 514, 658 }) b.Trim(V(s * x, 0, z + 16), V(s * (x + 8), 156, z - 16), Surface.Plates, Surface.Plates);
                    b.Trim(V(s * 514, 150, z + 16), V(s * 666, 158, z - 16), Surface.Plates, Surface.Plates);
                }
                b.Box(V(-210, 292, z + 12), V(210, top, z - 12), Surface.Corrugated, Surface.Concrete, false);
                b.Trim(V(-216, 286, z + 18), V(216, 302, z - 18), Surface.Hazard, Surface.Hazard);
            }
            Wall(shed, wide, roof, true);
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
        }

        /// The quay: the end of the line, the crane over it, and where you'd stand to be loaded.
        static void Alongside(LevelBuilder b, System.Action<float, float, float, float> Cargo)
        {
            b.Model("CraneDock", new(0, 0, 6700), -90);
            foreach (var z in new[] { -820, 820 })
                foreach (var s in new[] { -1, 1 }) b.Solid(new(s * 92, 0, 6700 + z - 34), new(s * 146, 900, 6700 + z + 34), true);
            // Up to where it's worked from.
            b.Stairs(-420, -6048, 18, 16, 150);
            b.Box(new(-495, 0, 6720), new(-345, 288, 6870), Surface.Concrete, Surface.Plates);
            b.Box(new(-495, 288, 6856), new(-345, 404, 6868), Surface.Corrugated, Surface.Corrugated, false);
            b.Box(new(-505, 404, 6700), new(-335, 412, 6880), Surface.Corrugated, Surface.Roof, false);
            foreach (var x in new[] { -490, -350 }) b.Trim(new(x - 4, 288, 6708), new(x + 4, 404, 6716), Surface.Plates, Surface.Plates);
            b.Words("CRANE", new(-420, 388, 6855), Vector3.back, 12, Pale);
            b.Thing("ReaderHand", new(-420, 288, 6820), new(30, 78, 18), 180);
            b.Hang(new(-420, 400, 6780));
            // The dock beside the line, as high as a wagon.
            b.Box(new(-270, 0, 6450), new(-74, 56, 6760), Surface.Concrete, Surface.Planks);
            b.StepsUp(-270, -74, -6450, 56, 1);
            b.Trim(new(-84, 52, 6450), new(-72, 58, 6760), Surface.Hazard, Surface.Hazard);
            b.Model("CrateLid", new(-236, 56, 6745), 180);
            b.Box(new(-70, 0, 7450), new(70, 40, 7480), Surface.Plates, Surface.Hazard);
            b.Trim(new(Far, 0, 7330), new(East, 1, Quay), Surface.Concrete, Surface.Concrete);
            b.Box(new(Far - 900, -300, Quay - 30), new(East + 900, 3, Quay + 6), Surface.Concrete, Surface.Hazard, false);
            foreach (var x in new[] { -3200, -2300, -1100, -600, 600, 1150 }) b.Thing("Bitts", new(x, 0, Quay - 60), new(84, 40, 38), 180);
            b.Trim(new(-1502, 0, 7420), new(-1498, 44, 7424), Surface.Plates, Surface.Plates);
            b.Trim(new(-1560, 40, 7418), new(-1440, 86, 7422), Surface.Planks, Surface.Planks);
            b.Words("GANGWAY CLOSED", new(-1500, 63, 7418), Vector3.back, 12, Pale);
            Cargo(-640, -6900, 180, 0);
            Cargo(-720, -6890, 170, 0);
            Cargo(420, -6560, 200, 0);
            Cargo(500, -6570, 184, 0);
            b.Containers(760, -7080, 2, 1);
            b.Containers(1180, -5900, 2, 0);
            b.Containers(1120, -4900, 2, 2);
            b.Containers(1060, -6980, 1, 3);
            b.Containers(-2000, -7100, 2, 3, true);
            b.Containers(-2900, -7200, 1, 1, true);
            b.Containers(-1040, -6960, 1, 2);
            foreach (var (x, z, size) in new[] { (300, 6060, 64), (364, 6080, 48), (-700, 5950, 64), (1000, 4400, 64), (1330, 6300, 80), (-3500, 7250, 80), (-1500, 6900, 64), (760, 6420, 64) }) b.Crate(x, 0, -z, size);
            b.Lamp(-560, -6180, 260);
            b.Lamp(640, -5900, 260);
            b.Lamp(1300, -5350, 260);
            b.Lamp(-2450, -7000, 260);
        }

        /// The Good Morrow, side on: what you can see of her.
        static void Ship(LevelBuilder b, System.Random random)
        {
            const float end = -7500, ship = end - 330, rail = 470;
            b.Sea(V(-6500, -120, end + 20), V(6500, -120, end - 4200), 0.12f, 0, Vector4.zero);
            foreach (var x in new[] { -1150, -480, 480, 1150 }) b.Thing("Bitts", V(x, 0, end + 60), new(84, 40, 38), 180);
            // The gangway's been pulled up, and sticks out of her side.
            var stairs = b.Model("Gangway", V(-1500, 0, end + 4), 180);
            stairs.transform.RotateAround(b.Moved(V(-1500, 190, ship)), Vector3.right, -48);
            b.Picture("Door", V(-1500, 246, ship), Vector3.back, 72);
            b.Light(V(-1500, 330, ship + 40));
            // The Good Morrow, side on: what you can see of her.
            b.Box(V(-3400, -300, ship), V(2700, rail, ship - 1500), Surface.Hull, Surface.Deck, false);
            b.Trim(V(-3400, rail - 30, ship + 7), V(2700, rail - 18, ship), Surface.Hull, Surface.Hull);
            b.Trim(V(-3400, rail, ship + 5), V(2700, rail + 6, ship - 20), Surface.Planks, Surface.Planks);
            for (var x = -3300; x < 2700; x += 220) if (Mathf.Abs(x + 1500) > 60) b.Picture(x / 20 % 3 == 0 ? "WindowDark" : "WindowLit", V(x, 330, ship), Vector3.back, 34);
            b.Model("Nameplate", V(-560, 230, ship + 4), 180, 1.3f);
            for (var x = -2900; x < 1500; x += 500)
                if (Mathf.Abs(x) > 450) // the crane puts things down there
                    for (int k = 0, tall = 1 + random.Next(4); k < tall; k++) b.Model("Container" + new[] { "Red", "Blue", "Green", "Ochre" }[random.Next(4)], V(x, rail + 102 * k, ship - 110), k % 2 * 180 + 90);
            foreach (var (x0, x1, low, high) in new[] { (1560f, 2560f, 0f, 180f), (1600f, 2520f, 180f, 360f), (1680f, 2060f, 360f, 520f) })
            {
                b.Trim(V(x0, rail + low, ship - 30), V(x1, rail + high, ship - 1000), Surface.Cabin, Surface.Deck);
                b.Trim(V(x0 - 14, rail + high - 8, ship - 16), V(x1 + 14, rail + high, ship - 1000), Surface.Hull, Surface.Hull);
                for (var x = x0 + 60; x < x1; x += 120) b.Picture("WindowLit", V(x, rail + low + 96, ship - 30), Vector3.back, 44);
            }
            b.Model("Funnel", V(2300, rail + 360, ship - 300), 180);
            b.Model("Lifeboat", V(2320, rail + 360, ship - 60), 90);
            // And the hatch they're still loading through.
            b.Trim(V(-150, rail, ship - 150), V(150, rail + 26, ship - 450), Surface.Hull, Surface.Hazard);
            b.Trim(V(-128, rail + 20, ship - 172), V(128, rail + 27, ship - 428), Surface.Hull, Surface.Hull);
        }
    }
}
